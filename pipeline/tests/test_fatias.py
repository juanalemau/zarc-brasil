"""Testes das fatias por município e da troca atômica de versão (issue #18)."""

import json
from pathlib import Path

import pytest

from zarc_pipeline import fatias
from zarc_pipeline.fatias import PastaLocal

from .test_normalizar import CURADOS, linha
from .test_publicar import preparar, rodar_publicar

SOJA = dict(Nome_cultura="Soja", Cod_Cultura="12016720000011", Cod_Outros_Manejos="1", Nome_Outros_Manejos="Sequeiro")
PR = dict(geocodigo="4113700", UF="PR", municipio="Londrina")


def release(tmp_path: Path, linhas: list[dict], tag: str, anterior: Path | None = None) -> Path:
    """Roda normalizar + publicar e devolve a pasta do Release."""
    d = preparar(tmp_path, linhas)
    codigo, rel = rodar_publicar(d, tag, anterior / "versoes.json" if anterior else None, anteriores=anterior)
    assert codigo == 0
    return rel


def ler(destino: Path, chave: str) -> dict:
    return json.loads((destino / chave).read_text(encoding="utf-8"))


def test_fatias_so_com_culturas_da_api(tmp_path):
    rel = release(
        tmp_path,
        [linha(), linha(**SOJA, **PR), linha(**SOJA, **PR, Cod_Ciclo="22", Produtividade="0", dec3="40"),
         linha(**SOJA, Cod_Solo="15")],
        "dados-2026-12-03",
    )  # fmt: skip
    r2 = tmp_path / "r2"
    resumo = fatias.publicar(
        PastaLocal(r2), json.loads((rel / "versoes.json").read_text()), curados=CURADOS, anteriores=rel
    )
    v = json.loads((rel / "versoes.json").read_text())["tabuas"]["2025-2026"]["atual"]
    assert resumo["enviadas"] == {"2025-2026": 2}  # trigo fica de fora; Caçapava só entra pela soja

    f = ler(r2, f"zarc/2025-2026/{v}/4113700.json")
    assert (f["versao"], f["uf"], f["municipio"]) == (v, "PR", "Londrina")
    assert list(f["culturas"]) == ["soja"] and f["culturas"]["soja"]["cod_cultura"] == "12016720000011"
    l21, l22 = f["culturas"]["soja"]["linhas"]
    assert l21 == {"c": 21, "s": 16, "m": 1, "nm": None, "cl": 0, "p": "2025-450",
                   "r": "0" * 10 + "2" * 6 + "0" * 20}  # fmt: skip
    assert l22["pt"] == "0" and l22["r"][2] == "4" and "pt" not in l21
    assert f["portarias"] == {"2025-450": {"original": "Port.450_de_29-10-2025", "numero": 450,
                                           "data_tabua": "2025-10-29"}}  # fmt: skip

    indice = ler(r2, f"zarc/2025-2026/{v}/_indice.json")
    assert indice == {"v": 1, "versao": v, "culturas": {"soja": 3}, "municipios": [3508504, 4113700], "linhas": 3}
    atual = ler(r2, "atual.json")
    assert atual["tabuas"]["2025-2026"] == {"versao": v, "linhas": 3, "municipios": 2, "culturas": {"soja": 3}}
    assert ler(r2, "versoes.json")["tabuas"]["2025-2026"]["atual"] == v


def test_mesma_entrada_mesmos_bytes(tmp_path):
    rel = release(tmp_path, [linha(**SOJA, Cod_Ciclo="22"), linha(**SOJA)], "dados-2026-12-03")
    pq = rel / "zarc-2025-2026.parquet"
    a, _ = fatias.gerar(pq, ["soja"], fatias.municipios(CURADOS))
    b, _ = fatias.gerar(pq, ["soja"], fatias.municipios(CURADOS))
    assert a == b
    assert [x["c"] for x in json.loads(a[3508504])["culturas"]["soja"]["linhas"]] == [21, 22]


def test_versao_ja_publicada_nao_e_refeita(tmp_path):
    rel = release(tmp_path, [linha(**SOJA)], "dados-2026-12-03")
    catalogo = json.loads((rel / "versoes.json").read_text())
    r2 = PastaLocal(tmp_path / "r2")
    fatias.publicar(r2, catalogo, curados=CURADOS, anteriores=rel)
    assert fatias.publicar(r2, catalogo, curados=CURADOS, anteriores=rel)["ja_existiam"] == ["2025-2026"]


class Falha(PastaLocal):
    """Destino que cai depois de N gravações."""

    def __init__(self, raiz, limite):
        super().__init__(raiz)
        self.limite = limite

    def gravar(self, chave, dados, cache):
        self.limite -= 1
        if self.limite < 0:
            raise ConnectionError("caiu")
        super().gravar(chave, dados, cache)


def test_troca_de_versao_atomica_e_limpeza(tmp_path):
    r2 = tmp_path / "r2"
    rel1 = release(tmp_path, [linha(**SOJA), linha(**SOJA, **PR)], "dados-2026-12-03")
    cat1 = json.loads((rel1 / "versoes.json").read_text())
    fatias.publicar(PastaLocal(r2), cat1, curados=CURADOS, anteriores=rel1)
    v1 = cat1["tabuas"]["2025-2026"]["atual"]

    # versão nova (risco mudou em Londrina); o envio cai no meio: o ponteiro continua na v1
    rel2 = release(tmp_path, [linha(**SOJA), linha(**SOJA, **PR, dec1="30")], "dados-2026-12-10", rel1)
    cat2 = json.loads((rel2 / "versoes.json").read_text())
    v2 = cat2["tabuas"]["2025-2026"]["atual"]
    assert v2 != v1
    with pytest.raises(ConnectionError):
        fatias.publicar(Falha(r2, 1), cat2, curados=CURADOS, anteriores=rel2, paralelo=1)
    assert ler(r2, "atual.json")["tabuas"]["2025-2026"]["versao"] == v1
    assert not (r2 / f"zarc/2025-2026/{v2}/_indice.json").exists()  # prefixo incompleto não vale
    assert ler(r2, f"zarc/2025-2026/{v1}/4113700.json")["culturas"]["soja"]["linhas"][0]["r"][0] == "0"

    # nova tentativa completa o prefixo e só então troca o ponteiro
    resumo = fatias.publicar(PastaLocal(r2), cat2, curados=CURADOS, anteriores=rel2)
    assert resumo["enviadas"] == {"2025-2026": 2}
    assert ler(r2, "atual.json")["tabuas"]["2025-2026"]["versao"] == v2
    assert ler(r2, f"zarc/2025-2026/{v2}/4113700.json")["culturas"]["soja"]["linhas"][0]["r"][0] == "3"
    assert (r2 / f"zarc/2025-2026/{v1}/_indice.json").exists()  # cabe nas 3 guardadas

    # com manter=1 a versão antiga sai; a atual nunca
    resumo = fatias.publicar(PastaLocal(r2), cat2, curados=CURADOS, manter=1)
    assert resumo["apagadas"] == {f"zarc/2025-2026/{v1}": 3}
    assert PastaLocal(r2).subpastas("zarc/2025-2026") == [v2]


def test_versoes_para_manter():
    t = {"atual": "x@2", "versoes": [{"versao_id": f"x@{i}"} for i in range(1, 6)]}
    assert fatias.versoes_para_manter(t, 3) == ["x@3", "x@4", "x@5", "x@2"]


def test_main_local(tmp_path):
    rel = release(tmp_path, [linha(**SOJA)], "dados-2026-12-03")
    r2 = tmp_path / "r2"
    args = ["--versoes", str(rel / "versoes.json"), "--anteriores", str(rel), "--curados", str(CURADOS)]
    assert fatias.main([*args, "--local", str(r2)]) == 0
    assert ler(r2, "atual.json")["gerado_em"].endswith("Z")


ID = "0123456789abcdef0123456789abcdef"


@pytest.mark.parametrize(
    "texto, esperado",
    [
        (ID, ID),
        (f" {ID.upper()}\n", ID),
        (f"https://{ID}.r2.cloudflarestorage.com", ID),
        (f"https://{ID}.r2.cloudflarestorage.com/zarc-brasil", ID),
        (f"https://{ID}.eu.r2.cloudflarestorage.com", f"{ID}.eu"),
    ],
)
def test_conta_r2_aceita_id_ou_endpoint(texto, esperado):
    assert fatias.conta_r2(texto) == esperado


@pytest.mark.parametrize("texto", ["", "abc", "x" * 32, ID + "00"])
def test_conta_r2_invalida_nao_mostra_o_valor(texto):
    with pytest.raises(SystemExit) as e:
        fatias.conta_r2(texto)
    assert "R2_ACCOUNT_ID inválido" in str(e.value) and (not texto or texto not in str(e.value))
