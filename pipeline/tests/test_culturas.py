"""Testes da tabela de culturas e equivalências entre safras (issue #14)."""

import csv
import re
from pathlib import Path

import pytest

from zarc_pipeline import dicionarios

CURADOS = Path(__file__).resolve().parents[2] / "dados" / "curados"
TIPOS_SAFRA = {"1a_safra", "2a_safra", "inverno", "perene", "olericola", "sem_safra"}


def ler(nome: str) -> list[dict]:
    with (CURADOS / nome).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def chave(linha: dict) -> tuple[str, str, str]:
    return linha["safra"], linha["cod_cultura"], linha["nome_cultura_original"]


@pytest.fixture(scope="module")
def culturas() -> dict[str, dict]:
    linhas = ler("culturas.csv")
    ids = [c["cultura_id"] for c in linhas]
    assert len(ids) == len(set(ids)), "cultura_id duplicado"
    return {c["cultura_id"]: c for c in linhas}


@pytest.fixture(scope="module")
def equivalencias() -> list[dict]:
    return ler("cultura_safra.csv")


def test_toda_cultura_vista_nas_tabuas_tem_equivalencia(equivalencias):
    """Se o MAPA publicar uma cultura nova ou renomear uma, este teste falha até alguém mapear."""
    curadas = {chave(e) for e in equivalencias}
    faltando = sorted(chave(o) for o in ler("culturas_observadas.csv") if chave(o) not in curadas)
    assert not faltando, f"combinações safra + código + nome sem cultura_id em cultura_safra.csv: {faltando}"


def test_equivalencias_sem_sobra_nem_duplicata(equivalencias):
    chaves = [chave(e) for e in equivalencias]
    assert len(chaves) == len(set(chaves))
    observadas = {chave(o) for o in ler("culturas_observadas.csv")}
    assert set(chaves) <= observadas, f"linhas que não aparecem nas tábuas: {sorted(set(chaves) - observadas)}"


def test_equivalencias_validas(equivalencias, culturas):
    for e in equivalencias:
        assert e["cultura_id"] in culturas, e
        assert e["certeza"] in {"oficial", "inferido"}, e
        assert e["fonte"], e
        assert e["manejo_implicito"] in {"", "irrigado", "sequeiro"}, e
        assert e["clima_implicito"] in {"", "semiarido"}, e
        assert re.fullmatch(r"\d{4}-\d{4}|perene|olericola|sem-safra", e["safra"]), e


def test_toda_cultura_e_usada(equivalencias, culturas):
    assert set(culturas) == {e["cultura_id"] for e in equivalencias}


def test_campos_das_culturas(culturas):
    for cid, c in culturas.items():
        assert re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", cid), cid
        assert c["nome"] and c["grupo"], c
        assert c["tipo_safra"] in TIPOS_SAFRA, c
        assert c["na_api"] in {"true", "false"}, c


def test_escopo_da_api_e_soja_e_milho(culturas):
    """Decisão de 2026-12-02 (docs/decisoes.md): soja e milho na API, o resto só nos arquivos."""
    na_api = {cid for cid, c in culturas.items() if c["na_api"] == "true"}
    assert na_api == {
        "soja",
        "milho-1a-safra",
        "milho-2a-safra",
        "milho-1a-safra-consorciado-com-braquiaria",
        "milho-2a-safra-consorciado-com-braquiaria",
    }


@pytest.mark.parametrize(
    "safra, nome, cultura_id, manejo, clima",
    [
        ("2022-2023", "Milho", "milho-1a-safra", "", ""),
        ("2026-2027", "Milho 1ª Safra", "milho-1a-safra", "", ""),
        ("2022-2023", "Feijão 1ª Safra", "feijao", "", ""),
        ("2022-2023", "Trigo Irrigado", "trigo", "irrigado", ""),
        ("2022-2023", "Trigo Sequeiro", "trigo", "sequeiro", ""),
        ("2025-2026", "Trigo", "trigo", "", ""),
        ("2022-2023", "Arroz Irrigado", "arroz", "irrigado", ""),
        ("2022-2023", "Mamona Semi-árido Sequeiro", "mamona", "sequeiro", "semiarido"),
        ("2022-2023", "Cevada Grãos Irrigada", "cevada-graos", "irrigado", ""),
        ("2026-2027", "Soja", "soja", "", ""),
    ],
)
def test_renomeacoes_conhecidas(equivalencias, safra, nome, cultura_id, manejo, clima):
    achadas = [e for e in equivalencias if e["safra"] == safra and e["nome_cultura_original"] == nome]
    assert achadas, (safra, nome)
    for e in achadas:
        assert (e["cultura_id"], e["manejo_implicito"], e["clima_implicito"]) == (cultura_id, manejo, clima)


def test_renomeacao_e_inferida_e_nome_igual_e_oficial(equivalencias, culturas):
    for e in equivalencias:
        mesmo_nome = dicionarios.normalizar(e["nome_cultura_original"]) == dicionarios.normalizar(
            culturas[e["cultura_id"]]["nome"]
        )
        if e["certeza"] == "inferido":
            assert not mesmo_nome, e


def test_safra_da_linha():
    assert dicionarios.safra_da_linha({"SafraIni": "2025", "SafraFin": "2026"}) == "2025-2026"
    assert dicionarios.safra_da_linha({"SafraIni": "", "SafraFin": "OLERÍCOLA"}) == "olericola"
    assert dicionarios.safra_da_linha({"SafraIni": "", "SafraFin": "SEM SAFRA"}) == "sem-safra"
