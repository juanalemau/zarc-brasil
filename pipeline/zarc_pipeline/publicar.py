"""Monta as versões de publicação e os arquivos de um Release `dados-AAAA-MM-DD` (issue #16).

Entrada: o estado da coleta (sha256 e `versao_id` de cada tábua), as tábuas baixadas, os Parquets e
relatórios da normalização e o `versoes.json` do último Release (se houver).

Regras (docs/arquitetura/modelo-de-dados.md §2.2 e plano §10):
- uma versão nova só nasce quando o **sha256** da tábua muda; o MAPA republica tudo toda semana e a data
  sozinha não conta. Com o mesmo sha256, a versão anterior continua valendo (mesmo `versao_id`);
- o Release leva só os arquivos das tábuas que mudaram (Parquet, NDJSON, CSV original em zstd), mais
  `versoes.json` (catálogo de **todas** as versões, com o link de cada arquivo), `dicionarios.zip`,
  `LICENSE-DADOS.md` e `SHA256SUMS`;
- tábua bloqueada pela normalização, ou com queda de mais de 5% no número de linhas, não entra
  (a versão anterior continua no ar) e o motivo fica em `versoes.json`;
- se nada mudou, não há Release: o arquivo `NADA_MUDOU` é criado e a saída é 0.

Uso:
    python -m zarc_pipeline.publicar --estado DIR --tabuas DIR --parquet DIR --saida DIR \\
        --release dados-2026-12-03 --repo dono/zarc-brasil [--versoes-anterior versoes.json] [--commit SHA]
"""

import argparse
import hashlib
import json
import os
import sys
import urllib.request
import zipfile
from compression import zstd
from datetime import UTC, datetime
from pathlib import Path

import duckdb

from . import USER_AGENT, diferencas

RAIZ = Path(__file__).resolve().parents[2]
QUEDA_MAXIMA = 0.05


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        while bloco := f.read(1 << 20):
            h.update(bloco)
    return h.hexdigest()


def comprimir_zstd(origem: Path, destino: Path, nivel: int = 15) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    opcoes = {zstd.CompressionParameter.compression_level: nivel, zstd.CompressionParameter.nb_workers: os.cpu_count()}
    with origem.open("rb") as f, zstd.open(destino, "wb", options=opcoes) as g:
        while bloco := f.read(1 << 22):
            g.write(bloco)


def exportar_ndjson(parquet: Path, destino: Path) -> None:
    """NDJSON gzip, com os decêndios também em lista de inteiros (`riscos_lista`, nulo = sem informação)."""
    duckdb.execute(
        f"""
        copy (
            select * exclude (riscos),
                [case c when '.' then null else cast(c as integer) * 10 end for c in split(riscos, '')]
                    as riscos_lista,
                riscos
            from read_parquet('{parquet.as_posix()}')
        ) to '{destino.as_posix()}' (format json, compression gzip)
        """
    )


def dicionarios_zip(curados: Path, destino: Path) -> None:
    with zipfile.ZipFile(destino, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for arq in sorted(curados.glob("*.csv")) + [curados / "README.md"]:
            # data fixa: o zip só muda quando o conteúdo muda
            info = zipfile.ZipInfo(f"dicionarios/{arq.name}", date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, arq.read_bytes())


def arquivo_anterior(url: str, anteriores: Path | None, cache: Path) -> Path:
    """Arquivo de um Release anterior: da pasta `--anteriores` (mesmo nome) ou baixado pelo link."""
    nome = url.rsplit("/", 1)[-1]
    if anteriores and (anteriores / nome).exists():
        return anteriores / nome
    destino = cache / nome
    if not destino.exists():
        cache.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=300) as r, destino.open("wb") as f:
            while bloco := r.read(1 << 20):
                f.write(bloco)
    return destino


def nome_diferencas(versao_id: str) -> str:
    return f"zarc-diferencas-{versao_id.replace('@', '_')}.parquet"


def ler_json(caminho: Path | None) -> dict:
    if caminho and caminho.exists():
        return json.loads(caminho.read_text(encoding="utf-8"))
    return {}


def planejar(estado: dict, relatorios: dict, anterior: dict) -> tuple[dict, dict]:
    """Decide, por tábua, o que acontece. Devolve ({tabua: versão nova}, {tabua: motivo do bloqueio}).

    Função pura (sem arquivos) para facilitar os testes.
    """
    novas, bloqueios = {}, {}
    tabuas_ant = anterior.get("tabuas", {})
    for tabua, est in sorted(estado.items()):
        atual = tabuas_ant.get(tabua, {}).get("atual")
        v_ant = next((v for v in tabuas_ant.get(tabua, {}).get("versoes", []) if v["versao_id"] == atual), None)
        if v_ant and v_ant["sha256"] == est.get("sha256"):
            continue  # nada mudou (mesmo que a data no portal tenha mudado)
        rel = relatorios.get(tabua)
        if not rel:
            bloqueios[tabua] = "sem Parquet (normalização não rodou para esta tábua)"
            continue
        if rel.get("status") != "ok":
            bloqueios[tabua] = "normalização bloqueou: " + "; ".join(rel.get("motivos", []))
            continue
        if rel.get("sha256") != est.get("sha256"):
            bloqueios[tabua] = "Parquet gerado de um arquivo diferente do registrado pela coleta"
            continue
        if v_ant and rel["linhas"] < v_ant["linhas"] * (1 - QUEDA_MAXIMA):
            bloqueios[tabua] = (
                f"queda de {1 - rel['linhas'] / v_ant['linhas']:.1%} no número de linhas "
                f"({v_ant['linhas']} → {rel['linhas']}); pode ser arquivo truncado — revisar à mão"
            )
            continue
        novas[tabua] = {
            "versao_id": est["versao_id"],
            "tabua": tabua,
            "sha256": est["sha256"],
            "versao_anterior_id": atual,
            "publicado_fonte_em": est.get("ckan_last_modified"),
            "coletado_em": est.get("versao_desde") or est.get("verificado_em"),
            "recurso_nome": est.get("recurso_nome"),
            "linhas": rel["linhas"],
            "portarias_distintas": rel.get("portarias"),
            "duplicatas": rel.get("duplicatas", {}),
            "resumo_diff": None,  # issue #17
        }
    return novas, bloqueios


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--estado", type=Path, required=True)
    p.add_argument("--tabuas", type=Path, required=True)
    p.add_argument("--parquet", type=Path, required=True)
    p.add_argument("--saida", type=Path, required=True)
    p.add_argument("--release", required=True, help="tag do Release, ex.: dados-2026-12-03")
    p.add_argument("--repo", required=True, help="dono/repositório no GitHub")
    p.add_argument("--versoes-anterior", type=Path)
    p.add_argument("--commit", default="", help="commit do código que gerou")
    p.add_argument("--curados", type=Path, default=RAIZ / "dados" / "curados")
    p.add_argument("--anteriores", type=Path, help="pasta com arquivos de Releases anteriores (senão, baixa)")
    a = p.parse_args(argv)

    estado = ler_json(a.estado / "estado.json")
    anterior = ler_json(a.versoes_anterior)
    relatorios = {
        r["tabua"]: r
        for f in sorted(a.parquet.glob("relatorio-*.json"))
        if (r := json.loads(f.read_text(encoding="utf-8")))
    }
    novas, bloqueios = planejar(estado, relatorios, anterior)

    a.saida.mkdir(parents=True, exist_ok=True)
    for tabua, motivo in bloqueios.items():
        print(f"::error::{tabua}: {motivo}")
    if not novas:
        (a.saida / "NADA_MUDOU").write_text("nenhuma tábua com sha256 novo\n", encoding="utf-8")
        print("nada mudou: sem Release")
        return 1 if bloqueios else 0

    base = f"https://github.com/{a.repo}/releases/download/{a.release}"
    agora = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    con = duckdb.connect()
    cache = a.saida.parent / f".anteriores-{a.release}"
    for tabua, v in novas.items():
        print(f"{tabua}: nova versão {v['versao_id']} (antes: {v['versao_anterior_id']})", flush=True)
        pq = a.saida / f"zarc-{tabua}.parquet"
        pq.write_bytes((a.parquet / f"zarc-{tabua}.parquet").read_bytes())
        exportar_ndjson(pq, a.saida / f"zarc-{tabua}.ndjson.gz")
        comprimir_zstd(a.tabuas / f"tabua-{tabua}.csv", a.saida / f"fonte-original-{tabua}.csv.zst")
        nomes = [
            ("parquet", f"zarc-{tabua}.parquet"),
            ("ndjson", f"zarc-{tabua}.ndjson.gz"),
            ("original", f"fonte-original-{tabua}.csv.zst"),
            ("historico", f"zarc-historico-{tabua}.parquet"),
        ]
        # Diferenças e histórico (issue #17): precisam do Parquet e do histórico da versão anterior.
        v_ant = next(
            (x for x in anterior.get("tabuas", {}).get(tabua, {}).get("versoes", [])
             if x["versao_id"] == v["versao_anterior_id"]),
            None,
        )  # fmt: skip
        hist_ant = None
        if v_ant:
            pq_ant = arquivo_anterior(v_ant["arquivos"]["parquet"], a.anteriores, cache)
            v["resumo_diff"] = diferencas.diferencas(
                con, pq_ant, pq, v_ant["versao_id"], v["versao_id"], a.saida / nome_diferencas(v["versao_id"])
            )
            nomes.append(("diferencas", nome_diferencas(v["versao_id"])))
            print(f"  diferenças: { ({k: v['resumo_diff'][k] for k in ('novas', 'removidas', 'alteradas')}) }")
            if url := v_ant["arquivos"].get("historico"):
                hist_ant = arquivo_anterior(url, a.anteriores, cache)
            else:  # versão publicada antes do histórico existir: começa por ela
                hist_ant = cache / f"semente-historico-{tabua}.parquet"
                diferencas.historico(con, None, pq_ant, v_ant["versao_id"], hist_ant)
        v["historico"] = diferencas.historico(
            con, hist_ant, pq, v["versao_id"], a.saida / f"zarc-historico-{tabua}.parquet"
        )
        v |= {
            "release": a.release,
            "publicado_em": agora,
            "pipeline_commit": a.commit or None,
            "status": "publicada",
            "arquivos": {k: f"{base}/{nome}" for k, nome in nomes},
        }

    # Catálogo: tudo o que havia + as versões novas; a anterior de cada tábua vira `substituida`.
    tabuas = anterior.get("tabuas", {})
    for tabua, v in novas.items():
        t = tabuas.setdefault(tabua, {"atual": None, "versoes": []})
        for velha in t["versoes"]:
            if velha["versao_id"] == t["atual"]:
                velha["status"] = "substituida"
        t["versoes"].append(v)
        t["atual"] = v["versao_id"]
    for tabua, motivo in bloqueios.items():
        tabuas.setdefault(tabua, {"atual": None, "versoes": []})["bloqueio"] = {"em": agora, "motivo": motivo}
    for tabua in novas:
        tabuas[tabua].pop("bloqueio", None)
    catalogo = {
        "formato": 1,
        "gerado_em": agora,
        "release": a.release,
        "licenca": "CC-BY-4.0 — fonte: MAPA (Tábua de risco do ZARC); normalizado pelo zarc-brasil",
        "dicionarios": f"{base}/dicionarios.zip",
        "tabuas": dict(sorted(tabuas.items())),
    }
    (a.saida / "versoes.json").write_text(json.dumps(catalogo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    dicionarios_zip(a.curados, a.saida / "dicionarios.zip")
    (a.saida / "LICENSE-DADOS.md").write_bytes((RAIZ / "LICENSE-DADOS.md").read_bytes())

    arquivos = sorted(f for f in a.saida.iterdir() if f.is_file() and f.name != "SHA256SUMS")
    (a.saida / "SHA256SUMS").write_text("".join(f"{sha256_arquivo(f)}  {f.name}\n" for f in arquivos), encoding="utf-8")
    print(f"Release {a.release}: {len(novas)} tábuas novas, {len(arquivos) + 1} arquivos")
    return 1 if bloqueios else 0


if __name__ == "__main__":
    sys.exit(main())
