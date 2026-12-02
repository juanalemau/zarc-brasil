"""Testes da coleta com um servidor HTTP local que imita o CKAN e os CSVs do MAPA."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from zarc_pipeline import ckan, coleta, download

CSV_A = "﻿Nome_cultura;SafraIni;dec1\nSoja;2025;20\n".encode()
CSV_B = "﻿Nome_cultura;SafraIni;dec1\nSoja;2025;30\n".encode()


class Portal:
    """Estado do portal falso, alterável pelos testes."""

    def __init__(self):
        self.arquivos = {"/f/2025.csv": CSV_A, "/f/perene.csv": CSV_A}
        self.mtime = "1795763443.48"
        self.last_modified = "2026-11-27T07:10:43"
        self.truncar_proximos = 0  # quantos GETs seguidos vêm cortados
        self.gets = 0
        self.agentes = set()


def _handler(portal: Portal, base: str):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _etag(self, corpo):
            return f'"{portal.mtime}-{len(corpo)}"'

        def do_HEAD(self):
            corpo = portal.arquivos.get(self.path)
            if corpo is None:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("ETag", self._etag(corpo))
            self.end_headers()

        def do_GET(self):
            portal.agentes.add(self.headers.get("User-Agent"))
            if self.path.startswith("/api/3/action/package_show"):
                recursos = [
                    {"name": "Tábua de risco - Safra 2025/2026", "id": "id1", "url": f"{base}/f/2025.csv"},
                    {
                        "name": "Tábua de risco - Perene, Olerícola e Sem Safra",
                        "id": "id2",
                        "url": f"{base}/f/perene.csv",
                    },
                    {"name": "Tábua de risco - Algo Novo", "id": "id3", "url": f"{base}/f/novo.csv"},
                    {"name": "Dicionário de dados", "id": "id4", "url": f"{base}/f/dic.pdf"},
                ]
                for r in recursos:
                    r["last_modified"] = portal.last_modified
                corpo = json.dumps({"success": True, "result": {"resources": recursos}}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(corpo)
                return
            corpo = portal.arquivos.get(self.path)
            if corpo is None:
                self.send_error(404)
                return
            portal.gets += 1
            enviado = corpo
            if portal.truncar_proximos > 0:
                portal.truncar_proximos -= 1
                enviado = corpo[:5]
            self.send_response(200)
            self.send_header("ETag", self._etag(corpo))
            self.end_headers()
            self.wfile.write(enviado)

    return H


@pytest.fixture
def portal():
    p = Portal()
    srv = ThreadingHTTPServer(("127.0.0.1", 0), None)
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    srv.RequestHandlerClass = _handler(p, base)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    p.base = base
    yield p
    srv.shutdown()


@pytest.fixture(autouse=True)
def sem_espera(monkeypatch):
    monkeypatch.setattr(download.time, "sleep", lambda s: None)


def test_tabua_id_do_nome():
    assert ckan.tabua_id_do_nome("Tábua de risco - Safra 2026/2027") == "2026-2027"
    assert ckan.tabua_id_do_nome(" Tábua de risco - Perene, Olerícola e Sem Safra ") == "perene-olericola-sem-safra"
    assert ckan.tabua_id_do_nome("Dicionário de dados") is None


def test_bytes_do_etag():
    assert download.bytes_do_etag('"1795763443.48-9946381"') == 9946381
    assert download.bytes_do_etag('W/"1-20"') == 20
    assert download.bytes_do_etag("sem-formato-x") is None
    assert download.bytes_do_etag(None) is None


def test_descobre_pelo_nome_e_avisa_desconhecidos(portal):
    recursos, desconhecidos = ckan.descobrir(portal.base)
    assert [r.tabua_id for r in recursos] == ["2025-2026", "perene-olericola-sem-safra"]
    assert desconhecidos == ["Tábua de risco - Algo Novo"]


def test_primeira_coleta_gera_versao_e_estado(portal, tmp_path):
    rc = coleta.executar(tmp_path / "estado", tmp_path / "dl", None, False, portal.base)
    assert rc == 0
    estado = json.loads((tmp_path / "estado" / "estado.json").read_text())
    assert estado["2025-2026"]["versao_id"].startswith("2025-2026@2026-11-27.")
    assert (tmp_path / "dl" / "tabua-2025-2026.csv").read_bytes() == CSV_A
    linhas = (tmp_path / "estado" / "coletas.jsonl").read_text().splitlines()
    assert [json.loads(linha)["resultado"] for linha in linhas] == ["nova_versao", "nova_versao"]
    assert portal.agentes == {coleta.USER_AGENT}


def test_etag_igual_nao_baixa_de_novo(portal, tmp_path):
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    gets = portal.gets
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    assert portal.gets == gets  # só HEAD, nenhum GET do CSV
    ultima = json.loads((tmp_path / "e" / "coletas.jsonl").read_text().splitlines()[-1])
    assert ultima["resultado"] == "sem_mudanca"


def test_republicacao_sem_mudanca_de_conteudo(portal, tmp_path):
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    v1 = json.loads((tmp_path / "e" / "estado.json").read_text())["2025-2026"]["versao_id"]
    portal.mtime, portal.last_modified = "1796000000.00", "2026-12-04T07:10:43"  # republicou igual
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    estado = json.loads((tmp_path / "e" / "estado.json").read_text())["2025-2026"]
    assert estado["versao_id"] == v1
    ultima = json.loads((tmp_path / "e" / "coletas.jsonl").read_text().splitlines()[-1])
    assert ultima["resultado"] == "sem_mudanca" and ultima["bytes_baixados"] == len(CSV_A)


def test_conteudo_novo_gera_nova_versao(portal, tmp_path):
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    portal.arquivos["/f/2025.csv"] = CSV_B
    portal.mtime, portal.last_modified = "1796000000.00", "2026-12-04T07:10:43"
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    estado = json.loads((tmp_path / "e" / "estado.json").read_text())["2025-2026"]
    assert estado["versao_id"].startswith("2025-2026@2026-12-04.")
    assert (tmp_path / "dl" / "tabua-2025-2026.csv").read_bytes() == CSV_B


def test_download_cortado_tenta_de_novo(portal, tmp_path):
    portal.truncar_proximos = 2
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    ultima = json.loads((tmp_path / "e" / "coletas.jsonl").read_text().splitlines()[-1])
    assert ultima["resultado"] == "nova_versao"
    assert "3 tentativa(s)" in ultima["detalhe"]


def test_falha_definitiva_nao_apaga_estado(portal, tmp_path):
    coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, False, portal.base)
    antes = json.loads((tmp_path / "e" / "estado.json").read_text())["2025-2026"]["versao_id"]
    portal.truncar_proximos = 99
    rc = coleta.executar(tmp_path / "e", tmp_path / "dl", {"2025-2026"}, True, portal.base)
    assert rc == 1
    estado = json.loads((tmp_path / "e" / "estado.json").read_text())["2025-2026"]
    assert estado["versao_id"] == antes and "ultima_falha" in estado
    assert not list((tmp_path / "dl").glob("*.parcial"))


def test_tabua_inexistente_falha(portal, tmp_path):
    assert coleta.executar(tmp_path / "e", tmp_path / "dl", {"2099-2100"}, False, portal.base) == 1
