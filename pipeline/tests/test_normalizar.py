"""Testes da normalização das tábuas para Parquet (issue #15), com CSVs pequenos montados no teste."""

from pathlib import Path

import duckdb
import pytest

from zarc_pipeline import normalizar as nz

CURADOS = Path(__file__).resolve().parents[2] / "dados" / "curados"
RISCOS_TRIGO = ["0"] * 10 + ["20"] * 6 + ["0"] * 20  # 36 decêndios


def linha(**kw) -> dict:
    """Linha real da tábua 2025/26 (Trigo irrigado em Caçapava/SP), com campos trocáveis."""
    base = dict(
        Nome_cultura="Trigo", SafraIni="2025", SafraFin="2026", Cod_Cultura="12017100000031", Cod_Ciclo="21",
        Cod_Solo="16", geocodigo="3508504", UF="SP", municipio="Caçapava", Cod_Clima="0",
        Nome_Clima="Não se aplica", Cod_Outros_Manejos="2", Nome_Outros_Manejos="Irrigado", Produtividade="",
        Cod_NM="", Cod_Munic="002242", Cod_Meso="13", Cod_Micro="050", Portaria="Port.450_de_29-10-2025",
    )  # fmt: skip
    base.update({f"dec{i + 1}": v for i, v in enumerate(RISCOS_TRIGO)})
    base.update(kw)
    return base


def escrever(tmp_path: Path, linhas: list[dict], nome="tabua-2025-2026.csv", cabecalho=None) -> Path:
    cab = cabecalho or nz.COLUNAS
    texto = ";".join(cab) + "\n" + "".join(";".join(r[c] for c in cab) + "\n" for r in linhas)
    arq = tmp_path / nome
    arq.write_bytes(b"\xef\xbb\xbf" + texto.encode("utf-8"))  # com BOM, como a fonte
    return arq


@pytest.fixture
def con():
    c = duckdb.connect()
    nz.carregar_curados(c, CURADOS)
    return c


def rodar(con, tmp_path, linhas, **kw):
    arq = escrever(tmp_path, linhas, **{k: v for k, v in kw.items() if k in ("nome", "cabecalho")})
    rel = nz.normalizar_tabua(con, arq, tmp_path / "out", kw.get("meta"), safra_esperada=kw.get("safra"))
    linhas_pq = con.execute(f"select * from read_parquet('{(tmp_path / 'out' / rel['parquet']).as_posix()}')")
    cols = [d[0] for d in linhas_pq.description]
    return rel, [dict(zip(cols, r, strict=True)) for r in linhas_pq.fetchall()]


def test_linha_normalizada(con, tmp_path):
    rel, [r] = rodar(con, tmp_path, [linha()], safra="2025-2026")
    assert rel["linhas"] == 1 and rel["safras"] == ["2025-2026"]
    assert r["cultura_id"] == "trigo"
    assert r["cod_cultura"] == "12017100000031" and r["geocodigo"] == 3508504
    assert (r["cod_solo"], r["solo_sistema"], r["solo_classe"]) == (16, "AD", 6)
    assert (r["manejo_efetivo"], r["manejo_origem"]) == ("irrigado", "coluna")
    assert r["riscos"] == "0" * 10 + "2" * 6 + "0" * 20
    assert (r["portaria_id"], r["portaria_numero"], str(r["portaria_data_tabua"])) == ("2025-450", 450, "2025-10-29")
    assert r["cod_munic_sicor"] == "002242"  # texto: zeros à esquerda preservados
    assert len(r["chave"]) == 16 and r["duplicata"] is None
    assert r["versao_id"].startswith("2025-2026@local.")


def test_metadados_do_parquet(con, tmp_path):
    arq = escrever(tmp_path, [linha()])
    sha = nz.sha256_arquivo(arq)
    meta = {"sha256": sha, "versao_id": "2025-2026@2026-11-27.abcd1234", "recurso_nome": "Tábua de risco - Safra"}
    rel = nz.normalizar_tabua(con, arq, tmp_path / "out", meta)
    kv = dict(
        con.execute(
            "select decode(key), decode(value) from parquet_kv_metadata(?)",
            [(tmp_path / "out" / rel["parquet"]).as_posix()],
        ).fetchall()
    )
    assert kv["versao_id"] == meta["versao_id"] and kv["sha256_fonte"] == sha and kv["licenca"] == "CC-BY-4.0"


def test_solo_tipo_e_manejo_tirado_do_nome(con, tmp_path):
    antiga = linha(
        Nome_cultura="Trigo Irrigado", SafraIni="2022", SafraFin="2023", Cod_Cultura="12017100000051",
        Cod_Solo="2", Cod_Clima="", Nome_Clima="", Cod_Outros_Manejos="", Nome_Outros_Manejos="",
        Portaria="port.231_09_12_2016",
    )  # fmt: skip
    _, [r] = rodar(con, tmp_path, [antiga], nome="tabua-2022-2023.csv")
    assert r["cultura_id"] == "trigo"
    assert (r["solo_sistema"], r["solo_classe"]) == ("TIPO", 2)  # nunca converte TIPO em AD
    assert (r["manejo_efetivo"], r["manejo_origem"]) == ("irrigado", "nome_cultura")
    assert r["cod_manejo"] is None and r["cod_clima"] is None
    assert r["portaria_id"] == "2016-231"


@pytest.mark.parametrize(
    "texto, esperado",
    [
        ("Port.160_de_29-05-2020", "2020-160"),
        ("Port. 416_de_28-12-2023", "2023-416"),
        ("port.195-28-08-2019", "2019-195"),
        ("port.209_23-10_2017", "2017-209"),
        ("port213_23-10-2017", "2017-213"),
        ("Port.1_de_07-02-2024", "2024-1"),
        ("Portaria esquisita", None),
    ],
)
def test_portarias(con, tmp_path, texto, esperado):
    rel, [r] = rodar(con, tmp_path, [linha(Portaria=texto)])
    assert r["portaria_id"] == esperado
    assert r["portaria_original"] == texto
    assert bool(rel["portarias_sem_padrao"]) == (esperado is None)


def test_riscos_vazio_e_50(con, tmp_path):
    _, [r] = rodar(con, tmp_path, [linha(dec1="", dec2="50", dec3="30", dec4="40")])
    assert r["riscos"][:4] == ".534"


def test_tipos_de_duplicata(con, tmp_path):
    outra_portaria = linha(Cod_Ciclo="20", Portaria="Port.451_de_29-10-2025")
    linhas = [
        linha(),
        linha(),  # idêntica
        linha(Cod_Ciclo="20"),
        outra_portaria,  # mesmos riscos, portaria diferente
        linha(Cod_Ciclo="22"),
        linha(Cod_Ciclo="22", dec1="40"),  # riscos diferentes
        linha(Cod_Solo="15"),  # única
    ]
    rel, rows = rodar(con, tmp_path, linhas)
    por_ciclo_solo = {(r["cod_ciclo"], r["cod_solo"]): r["duplicata"] for r in rows}
    assert por_ciclo_solo == {
        (21, 16): "identica",
        (20, 16): "portarias_diferentes",
        (22, 16): "riscos_diferentes",
        (21, 15): None,
    }
    assert rel["duplicatas"]["riscos_diferentes"] == {"linhas": 2, "chaves": 1}
    assert len(rel["conflitos"]) == 2


@pytest.mark.parametrize(
    "mudanca, trecho",
    [
        ({"dec5": "25"}, "valores de decêndio"),
        ({"Cod_Solo": "17"}, "códigos de solo"),
        ({"Cod_Outros_Manejos": "9"}, "códigos de manejo"),
        ({"geocodigo": "9999999"}, "geocódigos fora"),
        ({"Nome_cultura": "Soja Nova", "Cod_Cultura": "12016720000099"}, "escopo da API"),
        ({"SafraIni": "2024", "SafraFin": "2025"}, "dentro do arquivo da safra"),
    ],
)
def test_bloqueios(con, tmp_path, mudanca, trecho):
    with pytest.raises(nz.Bloqueio, match=trecho):
        rodar(con, tmp_path, [linha(), linha(Cod_Ciclo="20", **mudanca)], safra="2025-2026")
    assert not (tmp_path / "out" / "zarc-2025-2026.parquet").exists()


def test_cultura_fora_do_escopo_sem_id_so_avisa(con, tmp_path):
    rel, rows = rodar(con, tmp_path, [linha(Nome_cultura="Quinoa", Cod_Cultura="12019999999911")])
    assert rows[0]["cultura_id"] is None
    assert rel["culturas_sem_id"][0]["nome"] == "Quinoa" and rel["avisos"]


def test_bloqueia_cabecalho_diferente(con, tmp_path):
    cab = [c if c != "Portaria" else "Portaria_Nova" for c in nz.COLUNAS]
    r = linha()
    r["Portaria_Nova"] = r.pop("Portaria")
    with pytest.raises(nz.Bloqueio, match="cabeçalho"):
        rodar(con, tmp_path, [r], cabecalho=cab)


def test_bloqueia_arquivo_diferente_do_coletado(con, tmp_path):
    arq = escrever(tmp_path, [linha()])
    with pytest.raises(nz.Bloqueio, match="sha256"):
        nz.normalizar_tabua(con, arq, tmp_path / "out", {"sha256": "0" * 64})


def test_main_grava_relatorio_e_falha_quando_bloqueia(tmp_path):
    escrever(tmp_path, [linha()], nome="tabua-2025-2026.csv")
    escrever(tmp_path, [linha(dec1="99")], nome="tabua-2026-2027.csv")
    saida = tmp_path / "pq"
    assert nz.main(["--tabuas", str(tmp_path), "--saida", str(saida), "--curados", str(CURADOS)]) == 1
    assert (saida / "zarc-2025-2026.parquet").exists()
    assert not (saida / "zarc-2026-2027.parquet").exists()
    assert '"status": "bloqueado"' in (saida / "relatorio-2026-2027.json").read_text(encoding="utf-8")
