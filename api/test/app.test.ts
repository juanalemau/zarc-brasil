import { beforeEach, describe, expect, it } from "vitest";
import { AVISO, criarApp } from "../src/app";
import { catalogo, limparMemoria, normalizar } from "../src/dados";

const V = "2025-2026@2026-12-07.2dbde4c3";

const ATUAL = {
  formato: 1,
  gerado_em: "2026-12-08T03:43:35Z",
  tabuas: {
    "2025-2026": { versao: V, linhas: 215709, municipios: 5570, culturas: { soja: 94605, "milho-1a-safra": 43214 } },
    "perene-olericola-sem-safra": {
      versao: "perene-olericola-sem-safra@2026-12-07.ac654989",
      linhas: 0,
      municipios: 0,
      culturas: {},
    },
  },
};
const VERSOES = {
  formato: 1,
  gerado_em: "2026-12-08T03:35:12Z",
  release: "dados-2026-12-08",
  licenca: "CC-BY-4.0",
  tabuas: {
    "2025-2026": {
      atual: V,
      bloqueio: null,
      versoes: [
        {
          versao_id: V,
          tabua: "2025-2026",
          sha256: "2dbde4c3",
          linhas: 1026973,
          coletado_em: "2026-12-08T03:24:35Z",
          publicado_fonte_em: "2026-12-07T07:11:23.885195",
          recurso_nome: "Tábua de risco - Safra 2025/2026",
          release: "dados-2026-12-08",
          status: "publicada",
          arquivos: { parquet: "https://github.com/x/releases/download/dados-2026-12-08/zarc-2025-2026.parquet" },
        },
      ],
    },
    "perene-olericola-sem-safra": { atual: "perene-olericola-sem-safra@2026-12-07.ac654989", versoes: [] },
  },
};

/** R2 de mentira: só o `get` que o Worker usa. */
function bucket(arquivos: Record<string, unknown>) {
  const leituras: string[] = [];
  const b = {
    leituras,
    async get(chave: string) {
      leituras.push(chave);
      if (!(chave in arquivos)) return null;
      return { json: async () => structuredClone(arquivos[chave]) };
    },
  };
  return b as unknown as R2Bucket & { leituras: string[] };
}

const app = criarApp();
let env: { DADOS: ReturnType<typeof bucket> };

async function get(caminho: string) {
  const r = await app.request(caminho, {}, env);
  const tipo = r.headers.get("Content-Type") ?? "";
  return { r, corpo: tipo.includes("json") ? await r.json() : await r.text() } as { r: Response; corpo: any };
}

beforeEach(() => {
  limparMemoria();
  env = { DADOS: bucket({ "atual.json": ATUAL, "versoes.json": VERSOES, "status.json": { publicado_em: "2026-12-08T03:43:35Z", release: "dados-2026-12-08" } }) };
});

describe("status e safras", () => {
  it("status lista as versões no ar", async () => {
    const { r, corpo } = await get("/v1/status");
    expect(r.status).toBe(200);
    expect(corpo.versoes["2025-2026"]).toBe(V);
    expect(corpo.release).toBe("dados-2026-12-08");
    expect(r.headers.get("Cache-Control")).toBe("public, max-age=60");
  });

  it("safras: mais recente primeiro, com fonte e arquivos", async () => {
    const { corpo } = await get("/v1/safras");
    const s = corpo.safras.find((x: any) => x.safra === "2025-2026");
    expect(corpo.safras.map((x: any) => x.safra)).toEqual(["2025-2026", "perene-olericola-sem-safra"]);
    expect(s.linhas_na_tabua).toBe(1026973);
    expect(s.linhas_na_api).toBe(215709);
    expect(s.fonte).toMatchObject({ versao: V, recurso: "Tábua de risco - Safra 2025/2026", coletado_em: "2026-12-08T03:24:35Z" });
    expect(s.arquivos.parquet).toMatch(/zarc-2025-2026\.parquet$/);
    expect(corpo.aviso).toBe(AVISO);
  });

  it("sem catálogo no R2: 503 em problem+json", async () => {
    env = { DADOS: bucket({}) };
    const { r, corpo } = await get("/v1/safras");
    expect(r.status).toBe(503);
    expect(r.headers.get("Content-Type")).toContain("application/problem+json");
    expect(corpo).toMatchObject({ status: 503, title: "Dados indisponíveis" });
  });

  it("guarda o catálogo por 60 s", async () => {
    await catalogo(env.DADOS, 1_000);
    await catalogo(env.DADOS, 30_000);
    expect(env.DADOS.leituras.filter((k) => k === "atual.json")).toHaveLength(1);
    await catalogo(env.DADOS, 62_000);
    expect(env.DADOS.leituras.filter((k) => k === "atual.json")).toHaveLength(2);
  });
});

describe("culturas", () => {
  it("sem safra: todas, com as safras em que aparecem", async () => {
    const { corpo } = await get("/v1/culturas");
    const soja = corpo.culturas.find((k: any) => k.id === "soja");
    expect(soja).toMatchObject({ na_api: true, grupo: "soja" });
    expect(soja.safras).toContain("2025-2026");
    expect(corpo.culturas.filter((k: any) => k.na_api).map((k: any) => k.id).sort()).toEqual([
      "milho-1a-safra",
      "milho-1a-safra-consorciado-com-braquiaria",
      "milho-2a-safra",
      "milho-2a-safra-consorciado-com-braquiaria",
      "soja",
    ]);
  });

  it("com safra: nomes e códigos originais da tábua", async () => {
    const { corpo } = await get("/v1/culturas?safra=2022-2023");
    const trigo = corpo.culturas.find((k: any) => k.id === "trigo");
    expect(trigo.nomes_originais.map((n: any) => n.nome_original).sort()).toEqual(["Trigo Irrigado", "Trigo Sequeiro"]);
    expect(trigo.nomes_originais[0]).not.toHaveProperty("cultura_id");
  });

  it("safra inexistente: 404; formato errado: 400", async () => {
    expect((await get("/v1/culturas?safra=2030-2031")).r.status).toBe(404);
    const { r, corpo } = await get("/v1/culturas?safra=25-26");
    expect(r.status).toBe(400);
    expect(corpo.parametro).toBe("safra");
  });
});

describe("dicionários", () => {
  it("lista os 7 dicionários", async () => {
    const { corpo } = await get("/v1/dicionarios");
    expect(corpo.dicionarios.map((d: any) => d.nome)).toEqual([
      "solos", "ciclos", "climas", "manejos", "niveis-manejo", "decendios", "riscos",
    ]);
    expect(corpo.dicionarios.every((d: any) => d.itens > 0)).toBe(true);
  });

  it("solos com certeza e fonte; decêndios com datas", async () => {
    const solos = (await get("/v1/dicionarios/solos")).corpo.itens;
    expect(solos.find((s: any) => s.codigo === 13)).toMatchObject({ rotulo: "AD3", certeza: "inferido" });
    const dec = (await get("/v1/dicionarios/decendios")).corpo.itens;
    expect(dec).toHaveLength(36);
    expect(dec[0]).toMatchObject({ n: 1, mes: 1, dia_inicio: 1, dia_fim: 10 });
  });

  it("dicionário inexistente: 400", async () => {
    expect((await get("/v1/dicionarios/pragas")).r.status).toBe(400);
  });
});

describe("municípios", () => {
  it("busca sem acento, exato primeiro", async () => {
    const { corpo } = await get("/v1/municipios?q=londrina");
    expect(corpo.municipios[0]).toMatchObject({ ibge: 4113700, nome: "Londrina", uf: "PR" });
  });

  it("acha pela grafia antiga do ZARC e filtra por UF", async () => {
    const { corpo } = await get("/v1/municipios?q=sao%20luiz&uf=rr");
    expect(corpo.municipios.map((m: any) => m.nome)).toContain("São Luiz do Anauá");
    expect(corpo.municipios.every((m: any) => m.uf === "RR")).toBe(true);
  });

  it("limite e total", async () => {
    const { corpo } = await get("/v1/municipios?uf=PR&limite=5");
    expect(corpo.municipios).toHaveLength(5);
    expect(corpo.total).toBe(399);
  });

  it("por código IBGE", async () => {
    expect((await get("/v1/municipios/4113700")).corpo.nome).toBe("Londrina");
    expect((await get("/v1/municipios/9999999")).r.status).toBe(404);
    expect((await get("/v1/municipios/411370")).r.status).toBe(400);
  });

  it("normalizar", () => {
    expect(normalizar("  Pedra Branca do Amaparí ")).toBe("pedra branca do amapari");
    expect(normalizar("D'Oeste")).toBe("d oeste");
  });
});

describe("contrato e docs", () => {
  it("/openapi.json gerado das rotas", async () => {
    const { r, corpo } = await get("/openapi.json");
    expect(r.status).toBe(200);
    expect(corpo.openapi).toBe("3.1.0");
    expect(Object.keys(corpo.paths)).toEqual(
      expect.arrayContaining(["/v1/status", "/v1/safras", "/v1/culturas", "/v1/dicionarios/{nome}", "/v1/municipios/{ibge}"]),
    );
  });

  it("/docs serve a página interativa e / redireciona", async () => {
    const { r, corpo } = await get("/docs");
    expect(r.status).toBe(200);
    expect(corpo).toContain("/openapi.json");
    const raiz = await app.request("/", {}, env);
    expect(raiz.status).toBe(302);
    expect(raiz.headers.get("Location")).toBe("/docs");
  });

  it("rota inexistente: 404 em problem+json; CORS aberto", async () => {
    const { r, corpo } = await get("/v1/nada");
    expect(r.status).toBe(404);
    expect(corpo.title).toBe("Não encontrado");
    const pre = await app.request("/v1/status", { headers: { Origin: "https://exemplo.com" } }, env);
    expect(pre.headers.get("Access-Control-Allow-Origin")).toBe("*");
  });
});

describe("mensagens", () => {
  it("erros de validação em português", async () => {
    const { corpo } = await get("/v1/municipios?limite=500");
    expect(corpo.detail).toMatch(/^limite: .*(grande|maior|100)/i);
  });
});
