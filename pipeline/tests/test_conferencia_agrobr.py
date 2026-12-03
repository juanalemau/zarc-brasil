"""Teste cruzado com a agrobr (MIT): os nossos Parquets têm de bater 100% com a leitura dela (issue #15).

Precisa das tábuas baixadas e dos Parquets gerados, por isso não roda no CI. Para rodar:

    uv run --group dev --group conferencia pytest tests/test_conferencia_agrobr.py \\
        # com ZARC_TABUAS=pasta das tabua-*.csv e ZARC_PARQUET=pasta dos zarc-*.parquet
"""

import os
from collections import Counter
from pathlib import Path

import duckdb
import pytest

from zarc_pipeline.normalizar import COLUNAS

parser = pytest.importorskip("agrobr.zarc.parser", reason="instale o grupo 'conferencia'")
TABUAS = Path(os.environ.get("ZARC_TABUAS", "/nao-existe"))
PARQUET = Path(os.environ.get("ZARC_PARQUET", "/nao-existe"))
pytestmark = pytest.mark.skipif(not (TABUAS.is_dir() and PARQUET.is_dir()), reason="defina ZARC_TABUAS e ZARC_PARQUET")
I_NOME, I_UF = COLUNAS.index("Nome_cultura"), COLUNAS.index("UF")
CHAR = {None: ".", 0: "0", 20: "2", 30: "3", 40: "4", 50: "5"}

AMOSTRAS = [
    ("2025-2026", "Soja", "PR"),  # com nível de manejo (NM1–NM4)
    ("2026-2027", "Milho 2ª Safra", "MT"),
    ("2022-2023", "Trigo Irrigado", "MG"),  # nome antigo, sem colunas de manejo
    ("2017-2018", "Milho 2ª Safra", "MS"),  # tem chave com riscos diferentes
    ("2020-2021", "Milho 1ª Safra consorciado com Braquiária", "GO"),  # portarias diferentes
    ("perene-olericola-sem-safra", "Café Arábica Produção", "MG"),
    ("perene-olericola-sem-safra", "Mamão", "BA"),  # janelas partidas em duas linhas
]


def amostra_csv(tabua: str, nome: str, uf: str) -> bytes:
    with (TABUAS / f"tabua-{tabua}.csv").open("rb") as f:
        partes = [next(f)]
        alvo = nome.encode()
        for linha in f:
            if linha.startswith(alvo + b";"):
                campos = linha.split(b";")
                if campos[I_NOME] == alvo and campos[I_UF] == uf.encode():
                    partes.append(linha)
    return b"".join(partes)


@pytest.mark.parametrize("tabua, nome, uf", AMOSTRAS)
def test_decendios_batem_com_a_agrobr(tabua, nome, uf):
    df = parser.parse_tabua_risco(amostra_csv(tabua, nome, uf))
    deles = Counter(
        (
            str(r["geocodigo"]), int(r["ciclo_codigo"]), int(r["solo_codigo"]), r["manejo_codigo"] or "",
            r["clima_codigo"] or "", r["nm_codigo"] or "", r["portaria"],
            "".join(CHAR[None if r[f"dec{i}"] is None or r[f"dec{i}"] != r[f"dec{i}"] else int(r[f"dec{i}"])]
                    for i in range(1, 37)),
        )
        for r in df.astype(object).where(df.notna(), None).to_dict("records")
    )  # fmt: skip
    nossos = Counter(
        tuple(r)
        for r in duckdb.execute(
            """
            select cast(geocodigo as varchar), cod_ciclo, cod_solo, coalesce(cast(cod_manejo as varchar), ''),
                   coalesce(cast(cod_clima as varchar), ''), coalesce(cast(cod_nm as varchar), ''),
                   portaria_original, riscos
            from read_parquet(?) where nome_cultura_original = ? and uf = ?
            """,
            [(PARQUET / f"zarc-{tabua}.parquet").as_posix(), nome, uf],
        ).fetchall()
    )
    assert sum(deles.values()) > 0
    assert nossos == deles, f"{tabua} {nome} {uf}: só nossos {nossos - deles}; só agrobr {deles - nossos}"
