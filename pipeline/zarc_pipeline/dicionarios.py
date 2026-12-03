"""Gera os dicionários de `dados/curados/` (issue #13).

- `municipios.csv`  — lista oficial do IBGE + áreas não municipais que aparecem na tábua.
- `municipio_grafias.csv` — grafias da tábua diferentes do nome oficial do IBGE.
- `decendios.csv`   — os 36 decêndios do ano (fixo).
- `codigos_observados.csv` — todos os valores de código vistos nas tábuas (para conferir
  que `codigos.csv`, curado à mão, cobre tudo).
- `culturas_observadas.csv` — cada combinação safra + Cod_Cultura + Nome_cultura vista nas tábuas
  (para conferir que `cultura_safra.csv`, curado à mão, cobre tudo — issue #14).

Uso:
    python -m zarc_pipeline.dicionarios --saida ../dados/curados --tabuas DIR_COM_CSVS
"""

import argparse
import csv
import json
import sys
import unicodedata
import urllib.request
from collections import defaultdict
from pathlib import Path

from . import USER_AGENT

IBGE = "https://servicodados.ibge.gov.br/api/v1/localidades/municipios?view=nivelado"

# Geocódigos que aparecem na tábua mas não são municípios do IBGE.
# Nomes validados pelo especialista-agro (malha e Quadro Geográfico do IBGE) — docs/agro/revisao-dicionarios.md.
AREAS_NAO_MUNICIPAIS = {
    "4300001": ("RS", "Lagoa Mirim"),
    "4300002": ("RS", "Lagoa dos Patos"),
}

# Colunas de código cuja lista de valores precisa estar em codigos.csv.
DIMENSOES = {
    "solo": ("Cod_Solo", None),
    "ciclo": ("Cod_Ciclo", None),
    "clima": ("Cod_Clima", "Nome_Clima"),
    "manejo": ("Cod_Outros_Manejos", "Nome_Outros_Manejos"),
    "nm": ("Cod_NM", None),
}

DIAS_FIM_MES = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def normalizar(texto: str) -> str:
    """Minúsculas, sem acento, sem pontuação e espaços repetidos — para comparar grafias."""
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    t = "".join(c if c.isalnum() else " " for c in t)
    return " ".join(t.split())


def escrever_csv(caminho: Path, campos: list[str], linhas: list[dict]) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with caminho.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(linhas)


def decendios() -> list[dict]:
    linhas = []
    for mes in range(1, 13):
        for parte, (ini, fim) in enumerate([(1, 10), (11, 20), (21, DIAS_FIM_MES[mes - 1])], start=1):
            n = (mes - 1) * 3 + parte
            linhas.append(
                {
                    "n": n,
                    "coluna": f"dec{n}",
                    "mes": mes,
                    "dia_ini": ini,
                    "dia_fim": fim,
                    "rotulo": f"{ini:02d}–{fim:02d}/{MESES[mes - 1]}",
                }
            )
    return linhas


def municipios_ibge() -> list[dict]:
    req = urllib.request.Request(IBGE, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=120) as r:
        dados = json.load(r)
    linhas = [
        {
            "ibge": str(m["municipio-id"]),
            "nome": m["municipio-nome"],
            "uf": m["UF-sigla"],
            "tipo": "municipio",
            "meso_antiga": m["mesorregiao-id"],
            "micro_antiga": m["microrregiao-id"],
            "regiao_imediata": m["regiao-imediata-id"],
            "regiao_intermediaria": m["regiao-intermediaria-id"],
        }
        for m in dados
    ]
    for ibge, (uf, nome) in AREAS_NAO_MUNICIPAIS.items():
        linhas.append(
            {
                "ibge": ibge,
                "nome": nome,
                "uf": uf,
                "tipo": "area_nao_municipal",
                "meso_antiga": "",
                "micro_antiga": "",
                "regiao_imediata": "",
                "regiao_intermediaria": "",
            }
        )
    linhas.sort(key=lambda m: m["ibge"])
    return linhas


def safra_da_linha(linha: dict) -> str:
    """`2025-2026` nas tábuas anuais; `perene`, `olericola` ou `sem-safra` no arquivo de perenes."""
    ini, fim = (linha.get("SafraIni") or "").strip(), (linha.get("SafraFin") or "").strip()
    if ini:
        return f"{ini}-{fim}"
    return normalizar(fim).replace(" ", "-")


def ler_tabua(caminho: Path):
    with caminho.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter=";")


def varrer_tabuas(arquivos: list[Path], nomes_ibge: dict[str, str]):
    """Devolve (grafias divergentes, códigos observados, geocódigos desconhecidos, culturas observadas)."""
    grafias: dict[tuple[str, str], set[str]] = defaultdict(set)
    codigos: dict[tuple[str, str], dict] = {}
    desconhecidos: dict[str, set[str]] = defaultdict(set)
    culturas: dict[tuple[str, str, str], dict] = {}

    for arq in arquivos:
        tabua = arq.stem.removeprefix("tabua-")
        print(f"varrendo {arq.name}...", flush=True)
        vistos_mun: set[tuple[str, str]] = set()
        for linha in ler_tabua(arq):
            geo = (linha.get("geocodigo") or "").strip()
            nome = (linha.get("municipio") or "").strip()
            if (geo, nome) not in vistos_mun:
                vistos_mun.add((geo, nome))
                oficial = nomes_ibge.get(geo)
                if oficial is None:
                    desconhecidos[geo].add(tabua)
                elif nome and nome != oficial:
                    grafias[(geo, nome)].add(tabua)
            chave_c = (safra_da_linha(linha), (linha.get("Cod_Cultura") or "").strip(), linha.get("Nome_cultura") or "")
            cult = culturas.setdefault(chave_c, {"linhas": 0, "manejos": set(), "climas": set()})
            cult["linhas"] += 1
            if m := (linha.get("Nome_Outros_Manejos") or "").strip():
                cult["manejos"].add(m)
            if c := (linha.get("Nome_Clima") or "").strip():
                cult["climas"].add(c)
            for dim, (col_cod, col_nome) in DIMENSOES.items():
                cod = (linha.get(col_cod) or "").strip()
                chave = (dim, cod)
                item = codigos.setdefault(chave, {"nomes": set(), "tabuas": set(), "linhas": 0})
                item["linhas"] += 1
                item["tabuas"].add(tabua)
                if col_nome and (n := (linha.get(col_nome) or "").strip()):
                    item["nomes"].add(n)
    return grafias, codigos, desconhecidos, culturas


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--saida", type=Path, required=True)
    p.add_argument("--tabuas", type=Path, help="pasta com tabua-*.csv baixadas pela coleta")
    a = p.parse_args(argv)

    escrever_csv(a.saida / "decendios.csv", ["n", "coluna", "mes", "dia_ini", "dia_fim", "rotulo"], decendios())

    muns = municipios_ibge()
    escrever_csv(a.saida / "municipios.csv", list(muns[0].keys()), muns)
    print(f"municípios: {len(muns)}")

    if not a.tabuas:
        return 0
    arquivos = sorted(a.tabuas.glob("tabua-*.csv"))
    if not arquivos:
        print(f"nenhuma tabua-*.csv em {a.tabuas}", file=sys.stderr)
        return 1

    nomes = {m["ibge"]: m["nome"] for m in muns if m["tipo"] == "municipio"}
    grafias, codigos, desconhecidos, culturas = varrer_tabuas(arquivos, nomes)

    linhas_g = [
        {
            "ibge": geo,
            "grafia": nome,
            "nome_oficial": nomes[geo],
            "mesma_forma_normalizada": normalizar(nome) == normalizar(nomes[geo]),
            "origem": "tabua_zarc",
            "tabuas": " ".join(sorted(tabuas)),
        }
        for (geo, nome), tabuas in sorted(grafias.items())
    ]
    escrever_csv(
        a.saida / "municipio_grafias.csv",
        ["ibge", "grafia", "nome_oficial", "mesma_forma_normalizada", "origem", "tabuas"],
        linhas_g,
    )
    print(f"grafias divergentes: {len(linhas_g)} ({len({g['ibge'] for g in linhas_g})} municípios)")

    linhas_c = [
        {
            "dimensao": dim,
            "codigo": cod,
            "nomes_na_fonte": " | ".join(sorted(item["nomes"])),
            "linhas": item["linhas"],
            "tabuas": " ".join(sorted(item["tabuas"])),
        }
        for (dim, cod), item in sorted(codigos.items(), key=lambda kv: (kv[0][0], kv[0][1].zfill(4)))
    ]
    escrever_csv(
        a.saida / "codigos_observados.csv", ["dimensao", "codigo", "nomes_na_fonte", "linhas", "tabuas"], linhas_c
    )

    linhas_cult = [
        {
            "safra": safra,
            "cod_cultura": cod,
            "nome_cultura_original": nome,
            "linhas": item["linhas"],
            "manejos_na_fonte": " | ".join(sorted(item["manejos"])),
            "climas_na_fonte": " | ".join(sorted(item["climas"])),
        }
        for (safra, cod, nome), item in sorted(culturas.items())
    ]
    escrever_csv(a.saida / "culturas_observadas.csv", list(linhas_cult[0].keys()), linhas_cult)
    print(f"culturas observadas: {len(linhas_cult)} combinações safra + código + nome")

    nao_mapeados = {g: t for g, t in desconhecidos.items() if g not in AREAS_NAO_MUNICIPAIS}
    for geo, tabuas in sorted(nao_mapeados.items()):
        print(f"::warning::geocódigo fora do IBGE: {geo!r} em {sorted(tabuas)}")
    return 1 if nao_mapeados else 0


if __name__ == "__main__":
    sys.exit(main())
