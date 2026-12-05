"""Testes das diferenças entre versões e do histórico "válido de/até" (issue #17)."""

from pathlib import Path

import duckdb
import pytest

from zarc_pipeline import diferencas as df
from zarc_pipeline import normalizar as nz

from .test_normalizar import CURADOS, escrever, linha

V1, V2, V3 = "2025-2026@2026-11-27.aaaaaaaa", "2025-2026@2026-12-04.bbbbbbbb", "2025-2026@2026-12-11.cccccccc"


@pytest.fixture
def con():
    c = duckdb.connect()
    nz.carregar_curados(c, CURADOS)
    return c


def versao(con, tmp_path: Path, nome: str, linhas: list[dict], versao_id: str) -> Path:
    pasta = tmp_path / nome
    pasta.mkdir()
    arq = escrever(pasta, linhas)
    nz.normalizar_tabua(con, arq, pasta, {"versao_id": versao_id})
    return pasta / "zarc-2025-2026.parquet"


def ler(con, arq: Path) -> list[dict]:
    r = con.execute(f"select * from read_parquet('{arq.as_posix()}')")
    cols = [d[0] for d in r.description]
    return [dict(zip(cols, x, strict=True)) for x in r.fetchall()]


def test_novas_removidas_alteradas(con, tmp_path):
    antes = versao(
        con, tmp_path, "a",
        [linha(), linha(Cod_Ciclo="20"), linha(Cod_Ciclo="22"), linha(Cod_Solo="15")],
        V1,
    )  # fmt: skip
    depois = versao(
        con, tmp_path, "d",
        [
            linha(),  # igual: não aparece
            linha(Cod_Ciclo="20", dec11="30", dec12="0"),  # riscos mudaram
            linha(Cod_Solo="15", Portaria="Port.500_de_01-12-2025"),  # só a portaria mudou
            linha(Cod_Solo="14"),  # nova
        ],  # ciclo 22 removida
        V2,
    )  # fmt: skip
    destino = tmp_path / "diff.parquet"
    resumo = df.diferencas(con, antes, depois, V1, V2, destino)
    assert {k: resumo[k] for k in ("novas", "removidas", "alteradas")} == {"novas": 1, "removidas": 1, "alteradas": 2}

    por = {(r["cod_ciclo"], r["cod_solo"]): r for r in ler(con, destino)}
    assert set(por) == {(20, 16), (21, 15), (22, 16), (21, 14)}
    assert all(r["versao_id"] == V2 and r["versao_anterior_id"] == V1 for r in por.values())

    mud = por[(20, 16)]
    assert mud["tipo_mudanca"] == "alterada" and mud["campos_mudados"] == ["riscos"]
    assert mud["decendios_mudados"] == [{"n": 11, "antes": "2", "depois": "3"}, {"n": 12, "antes": "2", "depois": "0"}]

    port = por[(21, 15)]
    assert port["campos_mudados"] == ["portaria_original"] and port["decendios_mudados"] == []
    assert (port["portaria_antes"], port["portaria_depois"]) == ("Port.450_de_29-10-2025", "Port.500_de_01-12-2025")

    assert por[(22, 16)]["tipo_mudanca"] == "removida" and por[(22, 16)]["riscos_depois"] is None
    assert por[(21, 14)]["tipo_mudanca"] == "nova" and por[(21, 14)]["riscos_antes"] is None
    assert por[(21, 14)]["cultura_id"] == "trigo" and por[(21, 14)]["uf"] == "SP"

    assert resumo["por_cultura_uf_portaria"] == [
        {"cultura_id": "trigo", "uf": "SP", "portaria": "Port.450_de_29-10-2025", "novas": 1, "removidas": 1,
         "alteradas": 1},
        {"cultura_id": "trigo", "uf": "SP", "portaria": "Port.500_de_01-12-2025", "novas": 0, "removidas": 0,
         "alteradas": 1},
    ]  # fmt: skip


def test_versoes_iguais_nao_tem_diferenca(con, tmp_path):
    a = versao(con, tmp_path, "a", [linha(), linha(Cod_Ciclo="20")], V1)
    d = versao(con, tmp_path, "d", [linha(Cod_Ciclo="20"), linha()], V2)  # ordem diferente, mesmo conteúdo
    resumo = df.diferencas(con, a, d, V1, V2, tmp_path / "diff.parquet")
    assert (resumo["novas"], resumo["removidas"], resumo["alteradas"]) == (0, 0, 0)


def test_chave_repetida_comparada_como_conjunto(con, tmp_path):
    a = versao(con, tmp_path, "a", [linha(), linha()], V1)  # repetida idêntica
    d = versao(con, tmp_path, "d", [linha()], V2)  # a repetição sumiu
    resumo = df.diferencas(con, a, d, V1, V2, tmp_path / "diff.parquet")
    [r] = ler(con, tmp_path / "diff.parquet")
    assert resumo["alteradas"] == 1 and r["campos_mudados"] == ["linhas_repetidas"]

    a = versao(con, tmp_path, "a2", [linha(), linha(dec1="40")], V1)  # riscos diferentes na mesma chave
    d = versao(con, tmp_path, "d2", [linha(), linha(dec1="30")], V2)
    df.diferencas(con, a, d, V1, V2, tmp_path / "diff2.parquet")
    [r] = ler(con, tmp_path / "diff2.parquet")
    assert r["campos_mudados"] == ["riscos"] and r["decendios_mudados"] is None  # várias linhas: sem detalhe
    assert " | " in r["riscos_antes"]


def test_historico_valido_de_ate(con, tmp_path):
    v1 = versao(con, tmp_path, "v1", [linha(), linha(Cod_Ciclo="20"), linha(Cod_Ciclo="22")], V1)
    v2 = versao(con, tmp_path, "v2", [linha(), linha(Cod_Ciclo="20", dec1="40"), linha(Cod_Solo="15")], V2)
    v3 = versao(con, tmp_path, "v3", [linha(), linha(Cod_Ciclo="20"), linha(Cod_Solo="15")], V3)

    h1, h2, h3 = (tmp_path / f"h{i}.parquet" for i in (1, 2, 3))
    assert df.historico(con, None, v1, V1, h1) == {"linhas_validas": 3, "linhas_encerradas": 0}
    assert df.historico(con, h1, v2, V2, h2) == {"linhas_validas": 3, "linhas_encerradas": 2}
    assert df.historico(con, h2, v3, V3, h3) == {"linhas_validas": 3, "linhas_encerradas": 3}

    hist = ler(con, h3)
    vida = sorted(
        ((r["cod_ciclo"], r["cod_solo"], r["riscos"][0]), r["valido_desde_versao"], r["valido_ate_versao"])
        for r in hist
    )
    assert vida == sorted(
        [
            ((21, 16, "0"), V1, None),  # nunca mudou
            ((20, 16, "0"), V1, V1),  # valeu em V1, mudou em V2...
            ((20, 16, "4"), V2, V2),  # ...valeu só em V2...
            ((20, 16, "0"), V3, None),  # ...e voltou em V3 (registro novo)
            ((22, 16, "0"), V1, V1),  # removida em V2
            ((21, 15, "0"), V2, None),  # nova em V2
        ]
    )
    assert not {"versao_id", "duplicata"} & hist[0].keys() and {"linha_hash", "ocorrencia"} <= hist[0].keys()

    # "como estava em V2": linhas com desde <= V2 e (ate nulo ou ate >= V2)
    em_v2 = [r for r in hist if r["valido_desde_versao"] <= V2 and (r["valido_ate_versao"] or "~") >= V2]
    assert sorted((r["cod_ciclo"], r["cod_solo"], r["riscos"][0]) for r in em_v2) == sorted(
        [(21, 16, "0"), (20, 16, "4"), (21, 15, "0")]
    )


def test_historico_conta_repetidas_identicas(con, tmp_path):
    v1 = versao(con, tmp_path, "v1", [linha(), linha()], V1)
    v2 = versao(con, tmp_path, "v2", [linha()], V2)
    df.historico(con, None, v1, V1, tmp_path / "h1.parquet")
    assert df.historico(con, tmp_path / "h1.parquet", v2, V2, tmp_path / "h2.parquet") == {
        "linhas_validas": 1,
        "linhas_encerradas": 1,
    }
