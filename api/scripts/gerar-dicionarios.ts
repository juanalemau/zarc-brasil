// Converte os CSVs curados (dados/curados/) no JSON que vai embutido no Worker.
// Roda com `npm run gerar` (Node >= 24, que executa TypeScript direto). O arquivo gerado é versionado
// e o CI confere se está em dia com os CSVs.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const raiz = join(dirname(fileURLToPath(import.meta.url)), "..", "..");
const curados = join(raiz, "dados", "curados");
const saida = join(raiz, "api", "src", "gerado", "dicionarios.json");

/** CSV com aspas (RFC 4180), primeira linha = cabeçalho. */
export function lerCsv(texto: string): Record<string, string>[] {
  const linhas: string[][] = [];
  let campo = "";
  let linha: string[] = [];
  let aspas = false;
  for (let i = 0; i < texto.length; i++) {
    const c = texto[i];
    if (aspas) {
      if (c === '"' && texto[i + 1] === '"') {
        campo += '"';
        i++;
      } else if (c === '"') aspas = false;
      else campo += c;
    } else if (c === '"') aspas = true;
    else if (c === ",") {
      linha.push(campo);
      campo = "";
    } else if (c === "\n" || c === "\r") {
      if (c === "\r" && texto[i + 1] === "\n") i++;
      linha.push(campo);
      linhas.push(linha);
      linha = [];
      campo = "";
    } else campo += c;
  }
  if (campo || linha.length) {
    linha.push(campo);
    linhas.push(linha);
  }
  const [cab, ...resto] = linhas.filter((l) => l.length > 1 || l[0] !== "");
  return resto.map((l) => Object.fromEntries(cab.map((k, i) => [k, l[i] ?? ""])));
}

const csv = (nome: string) => lerCsv(readFileSync(join(curados, nome), "utf-8").replace(/^﻿/, ""));
const nulo = (s: string) => (s === "" ? null : s);

const DIMENSOES: Record<string, string> = {
  solo: "solos",
  ciclo: "ciclos",
  clima: "climas",
  manejo: "manejos",
  nm: "niveis-manejo",
  risco: "riscos",
};

const dicionarios: Record<string, unknown[]> = {};
for (const r of csv("codigos.csv")) {
  const nome = DIMENSOES[r.dimensao];
  if (!nome) throw new Error(`dimensão desconhecida em codigos.csv: ${r.dimensao}`);
  (dicionarios[nome] ??= []).push({
    codigo: r.codigo === "" ? null : Number(r.codigo),
    rotulo: r.rotulo,
    certeza: r.certeza,
    fonte: r.fonte,
    observacao: nulo(r.observacao),
  });
}
dicionarios.decendios = csv("decendios.csv").map((r) => ({
  n: Number(r.n),
  mes: Number(r.mes),
  dia_inicio: Number(r.dia_ini),
  dia_fim: Number(r.dia_fim),
  rotulo: r.rotulo,
}));

const culturas = csv("culturas.csv").map((r) => ({
  id: r.cultura_id,
  nome: r.nome,
  grupo: r.grupo,
  tipo_safra: r.tipo_safra,
  na_api: r.na_api === "true",
}));

const culturaSafra: Record<string, unknown[]> = {};
for (const r of csv("cultura_safra.csv")) {
  (culturaSafra[r.safra] ??= []).push({
    cultura_id: r.cultura_id,
    cod_cultura: r.cod_cultura,
    nome_original: r.nome_cultura_original,
    manejo_implicito: nulo(r.manejo_implicito),
    clima_implicito: nulo(r.clima_implicito),
    certeza: r.certeza,
  });
}

const grafias: Record<string, string[]> = {};
for (const r of csv("municipio_grafias.csv")) (grafias[r.ibge] ??= []).push(r.grafia);

// municípios em lista compacta: [ibge, nome, uf, tipo]
const municipios = csv("municipios.csv").map((r) => [Number(r.ibge), r.nome, r.uf, r.tipo]);

mkdirSync(dirname(saida), { recursive: true });
writeFileSync(
  saida,
  JSON.stringify({ culturas, cultura_safra: culturaSafra, dicionarios, municipios, grafias }) + "\n",
);
console.log(`gerado ${saida}: ${municipios.length} municípios, ${culturas.length} culturas`);
