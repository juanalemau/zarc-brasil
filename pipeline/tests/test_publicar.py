"""Testes das versões de publicação e dos arquivos do Release (issue #16)."""

import gzip
import hashlib
import json
from compression import zstd
from pathlib import Path

import duckdb
import pytest

from zarc_pipeline import normalizar, publicar
from zarc_pipeline.publicar import planejar

from .test_normalizar import CURADOS, escrever, linha

SHA_A, SHA_B = "a" * 64, "b" * 64


def est(sha=SHA_A, data="2026-11-27"):
    return {"sha256": sha, "versao_id": f"2025-2026@{data}.{sha[:8]}", "ckan_last_modified": f"{data}T07:00:00"}


def rel(sha=SHA_A, linhas=1000, status="ok"):
    return {"tabua": "2025-2026", "status": status, "sha256": sha, "linhas": linhas, "portarias": 3}


def catalogo(sha=SHA_A, linhas=1000):
    v = {"versao_id": f"2025-2026@2026-11-20.{sha[:8]}", "sha256": sha, "linhas": linhas}
    return {"tabuas": {"2025-2026": {"atual": v["versao_id"], "versoes": [v]}}}


def test_primeira_publicacao():
    novas, bloqueios = planejar({"2025-2026": est()}, {"2025-2026": rel()}, {})
    assert not bloqueios
    assert novas["2025-2026"]["versao_id"] == "2025-2026@2026-11-27.aaaaaaaa"
    assert novas["2025-2026"]["versao_anterior_id"] is None


def test_mesmo_hash_com_data_nova_nao_gera_versao():
    """O portal republica tudo toda semana: a data muda, o conteúdo não."""
    novas, bloqueios = planejar({"2025-2026": est(data="2026-12-04")}, {"2025-2026": rel()}, catalogo())
    assert novas == {} and bloqueios == {}


def test_hash_novo_gera_versao_ligada_a_anterior():
    novas, _ = planejar({"2025-2026": est(SHA_B)}, {"2025-2026": rel(SHA_B)}, catalogo())
    assert novas["2025-2026"]["versao_anterior_id"] == "2025-2026@2026-11-20.aaaaaaaa"


@pytest.mark.parametrize(
    "relatorio, trecho",
    [
        (None, "sem Parquet"),
        (rel(SHA_B, status="bloqueado") | {"motivos": ["decêndio 25"]}, "normalização bloqueou: decêndio 25"),
        (rel(SHA_A), "arquivo diferente"),
        (rel(SHA_B, linhas=940), "queda de 6.0%"),
    ],
)
def test_bloqueios(relatorio, trecho):
    rels = {"2025-2026": relatorio} if relatorio else {}
    novas, bloqueios = planejar({"2025-2026": est(SHA_B)}, rels, catalogo())
    assert not novas
    assert trecho in bloqueios["2025-2026"]


def test_queda_pequena_passa():
    novas, bloqueios = planejar({"2025-2026": est(SHA_B)}, {"2025-2026": rel(SHA_B, linhas=960)}, catalogo())
    assert "2025-2026" in novas and not bloqueios


# --- ciclo completo com uma tábua pequena ---------------------------------------------------------


def preparar(tmp_path: Path, linhas: list[dict]) -> dict[str, Path]:
    d = {k: tmp_path / k for k in ("dl", "estado", "parquet", "release")}
    for p in d.values():
        p.mkdir(exist_ok=True)
    csv = escrever(d["dl"], linhas)
    sha = hashlib.sha256(csv.read_bytes()).hexdigest()
    (d["estado"] / "estado.json").write_text(json.dumps({"2025-2026": est(sha)}), encoding="utf-8")
    args = ["--tabuas", str(d["dl"]), "--saida", str(d["parquet"]), "--estado", str(d["estado"])]
    assert normalizar.main([*args, "--curados", str(CURADOS)]) == 0
    return d


def rodar_publicar(d, tag, anterior=None, anteriores=None):
    args = ["--estado", str(d["estado"]), "--tabuas", str(d["dl"]), "--parquet", str(d["parquet"])]
    args += ["--saida", str(d["release"] / tag), "--release", tag, "--repo", "dono/zarc", "--curados", str(CURADOS)]
    if anterior:
        args += ["--versoes-anterior", str(anterior)]
    if anteriores:
        args += ["--anteriores", str(anteriores)]
    return publicar.main(args), d["release"] / tag


def test_ciclo_de_publicacao(tmp_path):
    d = preparar(tmp_path, [linha(), linha(Cod_Ciclo="20", dec1="", dec2="50")])
    codigo, rel1 = rodar_publicar(d, "dados-2026-12-03")
    assert codigo == 0
    nomes = {f.name for f in rel1.iterdir()}
    assert nomes == {
        "zarc-2025-2026.parquet", "zarc-2025-2026.ndjson.gz", "fonte-original-2025-2026.csv.zst",
        "zarc-historico-2025-2026.parquet", "versoes.json", "dicionarios.zip", "LICENSE-DADOS.md", "SHA256SUMS",
    }  # fmt: skip

    # SHA256SUMS confere com cada arquivo
    for linha_sum in (rel1 / "SHA256SUMS").read_text().splitlines():
        h, nome = linha_sum.split("  ")
        assert hashlib.sha256((rel1 / nome).read_bytes()).hexdigest() == h

    # o CSV original volta byte a byte
    assert (
        zstd.decompress((rel1 / "fonte-original-2025-2026.csv.zst").read_bytes())
        == (d["dl"] / "tabua-2025-2026.csv").read_bytes()
    )

    # NDJSON com os decêndios em lista (nulo = vazio, 50 como veio)
    registros = [json.loads(x) for x in gzip.decompress((rel1 / "zarc-2025-2026.ndjson.gz").read_bytes()).splitlines()]
    lista = {r["cod_ciclo"]: r["riscos_lista"] for r in registros}
    assert lista[20][:3] == [None, 50, 0] and lista[21][10] == 20 and len(lista[21]) == 36

    # Parquet do Release é o mesmo da normalização
    n = duckdb.execute(f"select count(*) from read_parquet('{(rel1 / 'zarc-2025-2026.parquet').as_posix()}')")
    assert n.fetchone()[0] == 2

    cat = json.loads((rel1 / "versoes.json").read_text(encoding="utf-8"))
    t = cat["tabuas"]["2025-2026"]
    assert t["atual"] == t["versoes"][0]["versao_id"] and t["versoes"][0]["status"] == "publicada"
    assert t["versoes"][0]["arquivos"]["parquet"] == (
        "https://github.com/dono/zarc/releases/download/dados-2026-12-03/zarc-2025-2026.parquet"
    )

    # segunda rodada sem mudança: nada de Release
    codigo, rel2 = rodar_publicar(d, "dados-2026-12-10", rel1 / "versoes.json")
    assert codigo == 0 and (rel2 / "NADA_MUDOU").exists() and not (rel2 / "versoes.json").exists()

    # tábua mudou: versão nova, a anterior vira `substituida` e continua no catálogo
    d = preparar(tmp_path, [linha(), linha(Cod_Ciclo="20", dec1="30")])
    codigo, rel3 = rodar_publicar(d, "dados-2026-12-17", rel1 / "versoes.json", anteriores=rel1)
    assert codigo == 0
    t = json.loads((rel3 / "versoes.json").read_text(encoding="utf-8"))["tabuas"]["2025-2026"]
    nova = t["versoes"][1]
    assert {k: nova["resumo_diff"][k] for k in ("novas", "removidas", "alteradas")} == {
        "novas": 0, "removidas": 0, "alteradas": 1,
    }  # fmt: skip
    assert nova["historico"] == {"linhas_validas": 2, "linhas_encerradas": 1}
    assert (rel3 / publicar.nome_diferencas(nova["versao_id"])).exists()
    assert nova["arquivos"]["diferencas"].endswith(publicar.nome_diferencas(nova["versao_id"]))
    assert "@" not in publicar.nome_diferencas(nova["versao_id"])
    assert [v["status"] for v in t["versoes"]] == ["substituida", "publicada"]
    assert t["versoes"][1]["versao_anterior_id"] == t["versoes"][0]["versao_id"]
    assert t["versoes"][0]["arquivos"]["parquet"].endswith("dados-2026-12-03/zarc-2025-2026.parquet")
