"""Testes dos dicionários curados em dados/curados (issue #13)."""

import csv
from datetime import date, timedelta
from pathlib import Path

import pytest

from zarc_pipeline import dicionarios

CURADOS = Path(__file__).resolve().parents[2] / "dados" / "curados"


def ler(nome: str) -> list[dict]:
    with (CURADOS / nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def decendio_de(d: date) -> int:
    return (d.month - 1) * 3 + (1 if d.day <= 10 else 2 if d.day <= 20 else 3)


def test_decendios_cobrem_o_ano_sem_buracos():
    linhas = dicionarios.decendios()
    assert [d["n"] for d in linhas] == list(range(1, 37))
    # Todo dia de um ano comum cai em exatamente um decêndio, igual à fórmula.
    dia = date(2026, 1, 1)
    while dia.year == 2026:
        n = decendio_de(dia)
        d = linhas[n - 1]
        assert d["mes"] == dia.month and d["dia_ini"] <= dia.day <= d["dia_fim"]
        dia += timedelta(days=1)


def test_decendios_csv_igual_ao_gerado():
    gerado = [{k: str(v) for k, v in d.items()} for d in dicionarios.decendios()]
    assert ler("decendios.csv") == gerado


def test_normalizar():
    assert dicionarios.normalizar("Anhangüera") == dicionarios.normalizar("Anhanguera")
    assert dicionarios.normalizar("Pau D'Arco") == "pau d arco"


def test_codigos_sem_duplicata_e_com_certeza_valida():
    linhas = ler("codigos.csv")
    chaves = [(c["dimensao"], c["codigo"]) for c in linhas]
    assert len(chaves) == len(set(chaves))
    for c in linhas:
        assert c["certeza"] in {"oficial", "inferido"}, c
        assert c["rotulo"] and c["fonte"], c


def test_codigos_curados_cobrem_tudo_que_aparece_nas_tabuas():
    curados = {(c["dimensao"], c["codigo"]) for c in ler("codigos.csv")}
    faltando = [
        (o["dimensao"], o["codigo"])
        for o in ler("codigos_observados.csv")
        if (o["dimensao"], o["codigo"]) not in curados
    ]
    assert not faltando, f"códigos sem rótulo em codigos.csv: {faltando}"


def test_rotulos_de_clima_e_manejo_batem_com_a_fonte():
    curados = {(c["dimensao"], c["codigo"]): c["rotulo"] for c in ler("codigos.csv")}
    for o in ler("codigos_observados.csv"):
        if o["nomes_na_fonte"]:
            assert curados[(o["dimensao"], o["codigo"])] == o["nomes_na_fonte"], o


def test_municipios():
    muns = ler("municipios.csv")
    ibges = [m["ibge"] for m in muns]
    assert len(ibges) == len(set(ibges))
    assert sum(m["tipo"] == "municipio" for m in muns) == 5571
    nao_mun = {m["ibge"] for m in muns if m["tipo"] == "area_nao_municipal"}
    assert nao_mun == {"4300001", "4300002"}


@pytest.mark.parametrize("campo", ["ibge", "grafia", "nome_oficial"])
def test_grafias_apontam_para_municipios_existentes(campo):
    muns = {m["ibge"]: m["nome"] for m in ler("municipios.csv")}
    for g in ler("municipio_grafias.csv"):
        assert g[campo]
        assert muns[g["ibge"]] == g["nome_oficial"]
        assert g["grafia"] != g["nome_oficial"]
