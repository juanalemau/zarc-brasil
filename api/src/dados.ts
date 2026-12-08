// Acesso aos dados: dicionários embutidos (gerados de dados/curados/) e catálogo no R2.
import gerado from "./gerado/dicionarios.json";
import { ErroApi } from "./erros";

export type Cultura = { id: string; nome: string; grupo: string; tipo_safra: string; na_api: boolean };
export type CulturaSafra = {
  cultura_id: string;
  cod_cultura: string;
  nome_original: string;
  manejo_implicito: string | null;
  clima_implicito: string | null;
  certeza: string;
};
export type Codigo = { codigo: number | null; rotulo: string; certeza: string; fonte: string; observacao: string | null };
export type Decendio = { n: number; mes: number; dia_inicio: number; dia_fim: number; rotulo: string };
export type Municipio = { ibge: number; nome: string; uf: string; tipo: string; grafias_zarc: string[] };

export const culturas = gerado.culturas as Cultura[];
export const culturaSafra = gerado.cultura_safra as Record<string, CulturaSafra[]>;
export const dicionarios = gerado.dicionarios as Record<string, (Codigo | Decendio)[]>;
export const municipios: Municipio[] = (gerado.municipios as [number, string, string, string][]).map(
  ([ibge, nome, uf, tipo]) => ({ ibge, nome, uf, tipo, grafias_zarc: (gerado.grafias as Record<string, string[]>)[ibge] ?? [] }),
);
export const municipioPorIbge = new Map(municipios.map((m) => [m.ibge, m]));

// --- catálogo no R2 (escrito pelo pipeline, issue #18) ---------------------------------------------

export type TabuaAtual = { versao: string; linhas: number; municipios: number; culturas: Record<string, number> };
export type Atual = { formato: number; gerado_em: string | null; tabuas: Record<string, TabuaAtual> };
export type Versao = {
  versao_id: string;
  tabua: string;
  sha256: string;
  linhas: number;
  coletado_em: string;
  publicado_fonte_em: string | null;
  recurso_nome: string;
  release: string;
  status: string;
  arquivos: Record<string, string>;
};
export type Versoes = {
  formato: number;
  gerado_em: string;
  release: string;
  licenca: string;
  tabuas: Record<string, { atual: string | null; versoes: Versao[]; bloqueio?: string | null }>;
};
export type Catalogo = { atual: Atual; versoes: Versoes; status: { publicado_em: string | null; release: string | null } };

const VALIDADE_MS = 60_000; // o ponteiro pode mudar a qualquer momento; 60 s de memória por isolate
let memoria: { em: number; catalogo: Catalogo } | undefined;

async function lerJson<T>(bucket: R2Bucket, chave: string): Promise<T | null> {
  const obj = await bucket.get(chave);
  return obj ? ((await obj.json()) as T) : null;
}

export async function catalogo(bucket: R2Bucket, agora = Date.now()): Promise<Catalogo> {
  if (memoria && agora - memoria.em < VALIDADE_MS) return memoria.catalogo;
  const [atual, versoes, status] = await Promise.all([
    lerJson<Atual>(bucket, "atual.json"),
    lerJson<Versoes>(bucket, "versoes.json"),
    lerJson<Catalogo["status"]>(bucket, "status.json"),
  ]);
  if (!atual || !versoes) {
    throw new ErroApi(503, "Dados indisponíveis", "O catálogo de versões ainda não foi publicado.");
  }
  const c = { atual, versoes, status: status ?? { publicado_em: null, release: null } };
  memoria = { em: agora, catalogo: c };
  return c;
}

/** Só para testes: esquece o catálogo guardado na memória. */
export function limparMemoria() {
  memoria = undefined;
}

export function versaoAtual(c: Catalogo, tabua: string): Versao | undefined {
  const id = c.atual.tabuas[tabua]?.versao;
  return c.versoes.tabuas[tabua]?.versoes.find((v) => v.versao_id === id);
}

/** Minúsculas, sem acento e sem pontuação: "São Luiz" e "sao luiz" batem. */
export function normalizar(s: string): string {
  return s
    .normalize("NFD")
    .replace(/\p{Diacritic}/gu, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim();
}
