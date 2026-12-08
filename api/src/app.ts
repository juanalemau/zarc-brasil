// API v1 do zarc-brasil (plano §8). O contrato OpenAPI é gerado destas rotas (`/openapi.json`).
import { OpenAPIHono, createRoute, z } from "@hono/zod-openapi";
import { Scalar } from "@scalar/hono-api-reference";
import { cors } from "hono/cors";
import { config as configurarZod } from "zod";
import ptBR from "zod/v4/locales/pt-BR.js";
import {
  catalogo,
  culturaSafra,
  culturas,
  dicionarios,
  municipioPorIbge,
  municipios,
  normalizar,
  versaoAtual,
} from "./dados";
import { ErroApi, problema } from "./erros";

configurarZod(ptBR()); // mensagens de validação em português

export type Env = { Bindings: { DADOS: R2Bucket } };

export const AVISO =
  "Informação pública com a fonte indicada. A base legal é a portaria publicada no DOU. " +
  "Não substitui o responsável técnico.";
export const PACOTE_MAPA =
  "https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico";
const DADOS_MAPA = "MAPA – Tábua de Risco do ZARC (dados.agricultura.gov.br), CC-BY";

const CACHE_CURTO = "public, max-age=60";
const CACHE_LONGO = "public, max-age=3600, stale-while-revalidate=86400";

// --- esquemas --------------------------------------------------------------------------------------

const Problema = z
  .object({
    type: z.string(),
    title: z.string(),
    status: z.number().int(),
    detail: z.string(),
    parametro: z.string().optional(),
  })
  .openapi("Problema");

const erro = (descricao: string) => ({
  content: { "application/problem+json": { schema: Problema } },
  description: descricao,
});

const Safra = z.string().regex(/^(\d{4}-\d{4}|perene-olericola-sem-safra)$/).openapi({ example: "2025-2026" });

const Fonte = z
  .object({
    dados: z.string(),
    versao: z.string().openapi({ example: "2025-2026@2026-12-07.2dbde4c3" }),
    recurso: z.string().openapi({ example: "Tábua de risco - Safra 2025/2026" }),
    publicado_fonte_em: z.string().nullable(),
    coletado_em: z.string().nullable(),
    url_pacote: z.string(),
  })
  .openapi("Fonte");

const SafraInfo = z
  .object({
    safra: Safra,
    versao: z.string(),
    linhas_na_api: z.number().int().openapi({ description: "Linhas das culturas da API (soja e milho)" }),
    linhas_na_tabua: z.number().int().nullable().openapi({ description: "Linhas da tábua inteira (todas as culturas)" }),
    municipios: z.number().int(),
    culturas: z.record(z.string(), z.number().int()).openapi({ description: "cultura_id → linhas" }),
    arquivos: z.record(z.string(), z.string()).openapi({ description: "Parquet, NDJSON, CSV original e histórico" }),
    fonte: Fonte,
  })
  .openapi("SafraInfo");

const CulturaSchema = z
  .object({
    id: z.string().openapi({ example: "soja" }),
    nome: z.string(),
    grupo: z.string(),
    tipo_safra: z.string(),
    na_api: z.boolean().openapi({ description: "true = consultável em /v1/zarc; as outras estão nos arquivos" }),
  })
  .openapi("Cultura");

const NomeOriginal = z.object({
  cod_cultura: z.string().openapi({ description: "Código do empreendimento no SICOR/Bacen" }),
  nome_original: z.string(),
  manejo_implicito: z.string().nullable(),
  clima_implicito: z.string().nullable(),
  certeza: z.string(),
});

const Codigo = z.object({
  codigo: z.number().int().nullable(),
  rotulo: z.string(),
  certeza: z.enum(["oficial", "inferido"]),
  fonte: z.string(),
  observacao: z.string().nullable(),
});
const Decendio = z.object({
  n: z.number().int(),
  mes: z.number().int(),
  dia_inicio: z.number().int(),
  dia_fim: z.number().int(),
  rotulo: z.string(),
});

const MunicipioSchema = z
  .object({
    ibge: z.number().int().openapi({ example: 4113700 }),
    nome: z.string().openapi({ example: "Londrina" }),
    uf: z.string().openapi({ example: "PR" }),
    tipo: z.enum(["municipio", "area_nao_municipal"]),
    grafias_zarc: z.array(z.string()).openapi({ description: "Outras grafias usadas na tábua do ZARC" }),
  })
  .openapi("Municipio");

const NOMES_DICIONARIOS = ["solos", "ciclos", "climas", "manejos", "niveis-manejo", "decendios", "riscos"] as const;

// --- rotas -----------------------------------------------------------------------------------------

const rotaStatus = createRoute({
  method: "get",
  path: "/v1/status",
  tags: ["Status"],
  summary: "Saúde da API e versões no ar",
  responses: {
    200: {
      description: "Situação dos dados",
      content: {
        "application/json": {
          schema: z.object({
            status: z.literal("ok"),
            publicado_em: z.string().nullable(),
            release: z.string().nullable(),
            catalogo_gerado_em: z.string().nullable(),
            versoes: z.record(z.string(), z.string()),
            bloqueios: z.record(z.string(), z.string()),
          }),
        },
      },
    },
    503: erro("Catálogo ainda não publicado"),
  },
});

const rotaSafras = createRoute({
  method: "get",
  path: "/v1/safras",
  tags: ["Safras e culturas"],
  summary: "Safras (tábuas) disponíveis e a versão atual de cada uma",
  responses: {
    200: {
      description: "Safras",
      content: { "application/json": { schema: z.object({ safras: z.array(SafraInfo), aviso: z.string() }) } },
    },
    503: erro("Catálogo ainda não publicado"),
  },
});

const rotaCulturas = createRoute({
  method: "get",
  path: "/v1/culturas",
  tags: ["Safras e culturas"],
  summary: "Culturas com ID estável do projeto; com `safra`, os nomes e códigos originais daquela tábua",
  request: { query: z.object({ safra: Safra.optional() }) },
  responses: {
    200: {
      description: "Culturas",
      content: {
        "application/json": {
          schema: z.object({
            safra: Safra.nullable(),
            culturas: z.array(
              CulturaSchema.extend({
                safras: z.array(Safra).optional(),
                nomes_originais: z.array(NomeOriginal).optional(),
              }),
            ),
            aviso: z.string(),
          }),
        },
      },
    },
    400: erro("Parâmetro inválido"),
    404: erro("Safra sem dados"),
  },
});

const rotaDicionarios = createRoute({
  method: "get",
  path: "/v1/dicionarios",
  tags: ["Dicionários"],
  summary: "Lista dos dicionários de códigos da tábua",
  responses: {
    200: {
      description: "Nomes e links",
      content: {
        "application/json": {
          schema: z.object({ dicionarios: z.array(z.object({ nome: z.string(), url: z.string(), itens: z.number() })) }),
        },
      },
    },
  },
});

const rotaDicionario = createRoute({
  method: "get",
  path: "/v1/dicionarios/{nome}",
  tags: ["Dicionários"],
  summary: "Códigos de um dicionário, com rótulo, grau de certeza (`oficial`/`inferido`) e fonte",
  request: { params: z.object({ nome: z.enum(NOMES_DICIONARIOS) }) },
  responses: {
    200: {
      description: "Itens do dicionário",
      content: {
        "application/json": {
          schema: z.object({ nome: z.string(), itens: z.array(z.union([Codigo, Decendio])), aviso: z.string() }),
        },
      },
    },
    400: erro("Dicionário inexistente"),
  },
});

const rotaMunicipios = createRoute({
  method: "get",
  path: "/v1/municipios",
  tags: ["Municípios"],
  summary: "Busca de municípios pelo nome IBGE ou por grafias usadas no ZARC (sem acento, sem maiúsculas)",
  request: {
    query: z.object({
      q: z.string().min(2).optional().openapi({ example: "londrina" }),
      uf: z
        .string()
        .length(2)
        .transform((s) => s.toUpperCase())
        .optional()
        .openapi({ example: "PR" }),
      limite: z.coerce.number().int().min(1).max(100).default(20),
    }),
  },
  responses: {
    200: {
      description: "Municípios encontrados (os mais parecidos primeiro)",
      content: {
        "application/json": {
          schema: z.object({ total: z.number().int(), municipios: z.array(MunicipioSchema), aviso: z.string() }),
        },
      },
    },
    400: erro("Parâmetro inválido"),
  },
});

const rotaMunicipio = createRoute({
  method: "get",
  path: "/v1/municipios/{ibge}",
  tags: ["Municípios"],
  summary: "Um município pelo código IBGE (7 dígitos)",
  request: {
    params: z.object({ ibge: z.string().regex(/^\d{7}$/).openapi({ example: "4113700" }) }),
  },
  responses: {
    200: { description: "Município", content: { "application/json": { schema: MunicipioSchema } } },
    400: erro("Código inválido"),
    404: erro("Município não encontrado"),
  },
});

/** Ano inicial da safra; o arquivo de perenes/olerícolas/sem safra vai para o fim. */
const ordemSafra = (s: string) => Number(s.slice(0, 4)) || 0;

// --- aplicação -------------------------------------------------------------------------------------

function fonte(c: Awaited<ReturnType<typeof catalogo>>, tabua: string) {
  const v = versaoAtual(c, tabua);
  return {
    dados: DADOS_MAPA,
    versao: c.atual.tabuas[tabua].versao,
    recurso: v?.recurso_nome ?? tabua,
    publicado_fonte_em: v?.publicado_fonte_em ?? null,
    coletado_em: v?.coletado_em ?? null,
    url_pacote: PACOTE_MAPA,
  };
}

export function criarApp() {
  const app = new OpenAPIHono<Env>({
    defaultHook: (resultado, c) => {
      if (!resultado.success) {
        const q = resultado.error.issues[0];
        const parametro = String(q?.path?.[0] ?? "");
        return problema(c, new ErroApi(400, "Parâmetro inválido", `${parametro}: ${q?.message}`, { parametro }));
      }
    },
  });

  app.use("*", cors({ origin: "*", allowMethods: ["GET", "HEAD", "OPTIONS"] }));
  app.onError((e, c) => {
    if (e instanceof ErroApi) return problema(c, e);
    console.error(e);
    return problema(c, new ErroApi(500, "Erro interno", "Erro inesperado; tente de novo mais tarde."));
  });
  app.notFound((c) => problema(c, new ErroApi(404, "Não encontrado", `Rota ${c.req.path} não existe; veja /docs.`)));

  app.openapi(rotaStatus, async (c) => {
    const cat = await catalogo(c.env.DADOS);
    const versoes = Object.fromEntries(Object.entries(cat.atual.tabuas).map(([t, v]) => [t, v.versao]));
    const bloqueios = Object.fromEntries(
      Object.entries(cat.versoes.tabuas)
        .filter(([, t]) => t.bloqueio)
        .map(([n, t]) => [n, t.bloqueio as string]),
    );
    c.header("Cache-Control", CACHE_CURTO);
    return c.json(
      {
        status: "ok" as const,
        publicado_em: cat.status.publicado_em,
        release: cat.status.release ?? cat.versoes.release,
        catalogo_gerado_em: cat.versoes.gerado_em,
        versoes,
        bloqueios,
      },
      200,
    );
  });

  app.openapi(rotaSafras, async (c) => {
    const cat = await catalogo(c.env.DADOS);
    const safras = Object.entries(cat.atual.tabuas)
      .sort(([a], [b]) => ordemSafra(b) - ordemSafra(a) || (a < b ? 1 : -1)) // mais recente primeiro; perenes no fim
      .map(([safra, t]) => {
        const v = versaoAtual(cat, safra);
        return {
          safra,
          versao: t.versao,
          linhas_na_api: t.linhas,
          linhas_na_tabua: v?.linhas ?? null,
          municipios: t.municipios,
          culturas: t.culturas,
          arquivos: v?.arquivos ?? {},
          fonte: fonte(cat, safra),
        };
      });
    c.header("Cache-Control", CACHE_CURTO);
    return c.json({ safras, aviso: AVISO }, 200);
  });

  app.openapi(rotaCulturas, (c) => {
    const { safra } = c.req.valid("query");
    c.header("Cache-Control", CACHE_LONGO);
    if (!safra) {
      const safrasDe = new Map<string, string[]>();
      for (const [s, lista] of Object.entries(culturaSafra))
        for (const r of lista) {
          const l = safrasDe.get(r.cultura_id) ?? [];
          if (!l.includes(s)) l.push(s);
          safrasDe.set(r.cultura_id, l);
        }
      return c.json(
        { safra: null, culturas: culturas.map((k) => ({ ...k, safras: (safrasDe.get(k.id) ?? []).sort() })), aviso: AVISO },
        200,
      );
    }
    const lista = culturaSafra[safra];
    if (!lista) throw new ErroApi(404, "Safra sem dados", `Não há tábua para a safra ${safra}.`, { parametro: "safra" });
    const resultado = culturas
      .filter((k) => lista.some((r) => r.cultura_id === k.id))
      .map((k) => ({
        ...k,
        nomes_originais: lista
          .filter((r) => r.cultura_id === k.id)
          .map(({ cultura_id: _, ...resto }) => resto),
      }));
    return c.json({ safra, culturas: resultado, aviso: AVISO }, 200);
  });

  app.openapi(rotaDicionarios, (c) => {
    const origem = new URL(c.req.url).origin;
    c.header("Cache-Control", CACHE_LONGO);
    return c.json(
      {
        dicionarios: NOMES_DICIONARIOS.map((nome) => ({
          nome,
          url: `${origem}/v1/dicionarios/${nome}`,
          itens: dicionarios[nome]?.length ?? 0,
        })),
      },
      200,
    );
  });

  app.openapi(rotaDicionario, (c) => {
    const { nome } = c.req.valid("param");
    c.header("Cache-Control", CACHE_LONGO);
    return c.json({ nome, itens: dicionarios[nome] as z.infer<typeof Codigo>[], aviso: AVISO }, 200);
  });

  app.openapi(rotaMunicipios, (c) => {
    const { q, uf, limite } = c.req.valid("query");
    const termo = q ? normalizar(q) : "";
    const pontos = (nome: string) => {
      const n = normalizar(nome);
      if (!termo) return 1;
      if (n === termo) return 4;
      if (n.startsWith(termo)) return 3;
      if (n.split(" ").some((p) => p.startsWith(termo))) return 2;
      return n.includes(termo) ? 1 : 0;
    };
    const achados = municipios
      .filter((m) => !uf || m.uf === uf)
      .map((m) => ({ m, p: Math.max(pontos(m.nome), ...m.grafias_zarc.map(pontos)) }))
      .filter((x) => x.p > 0)
      .sort((a, b) => b.p - a.p || a.m.nome.localeCompare(b.m.nome, "pt-BR"));
    c.header("Cache-Control", CACHE_LONGO);
    return c.json(
      {
        total: achados.length,
        municipios: achados.slice(0, limite).map((x) => x.m as z.infer<typeof MunicipioSchema>),
        aviso: AVISO,
      },
      200,
    );
  });

  app.openapi(rotaMunicipio, (c) => {
    const ibge = Number(c.req.valid("param").ibge);
    const m = municipioPorIbge.get(ibge);
    if (!m) throw new ErroApi(404, "Município não encontrado", `Não há município IBGE ${ibge}.`, { parametro: "ibge" });
    c.header("Cache-Control", CACHE_LONGO);
    return c.json(m as z.infer<typeof MunicipioSchema>, 200);
  });

  app.doc31("/openapi.json", (c) => ({
    openapi: "3.1.0",
    info: {
      title: "zarc-brasil",
      version: "0.1.0",
      description:
        "API pública e gratuita da tábua de risco do ZARC (MAPA). Dados: CC BY 4.0, fonte MAPA. Código: MIT.\n\n" +
        "Erros seguem RFC 9457 (`application/problem+json`). " +
        "Volume grande: baixe os arquivos Parquet/NDJSON listados em `/v1/safras`.",
      license: { name: "MIT (código) · CC BY 4.0 (dados)" },
    },
    servers: [{ url: new URL(c.req.url).origin }],
  }));
  app.get("/docs", Scalar({ url: "/openapi.json", pageTitle: "zarc-brasil — API" }));
  app.get("/", (c) => c.redirect("/docs"));

  return app;
}
