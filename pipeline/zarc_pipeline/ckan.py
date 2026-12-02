"""Descoberta dos arquivos da tábua de risco no CKAN do MAPA.

Os IDs dos recursos mudam a cada republicação, então os arquivos são achados
pelo NOME ("Tábua de risco - Safra AAAA/AAAA"), nunca pelo ID.
"""

import json
import re
import urllib.request
from dataclasses import dataclass

from . import USER_AGENT

PORTAL = "https://dados.agricultura.gov.br"
PACOTE = "tabua-de-risco-zoneamento-agricola-de-risco-climatico"

_SAFRA = re.compile(r"^Tábua de risco - Safra (\d{4})/(\d{4})$")
_PERENE = "Tábua de risco - Perene, Olerícola e Sem Safra"


@dataclass(frozen=True)
class Recurso:
    tabua_id: str  # "2026-2027" ou "perene-olericola-sem-safra"
    nome: str
    url: str
    recurso_id: str
    last_modified: str | None


def tabua_id_do_nome(nome: str) -> str | None:
    """Converte o nome do recurso no identificador estável da tábua."""
    nome = nome.strip()
    if m := _SAFRA.match(nome):
        return f"{m[1]}-{m[2]}"
    if nome == _PERENE:
        return "perene-olericola-sem-safra"
    return None


def descobrir(portal: str = PORTAL, timeout: int = 60) -> tuple[list[Recurso], list[str]]:
    """Devolve (recursos reconhecidos, nomes desconhecidos que parecem tábuas)."""
    url = f"{portal}/api/3/action/package_show?id={PACOTE}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        dados = json.load(r)
    if not dados.get("success"):
        raise RuntimeError(f"CKAN respondeu sem sucesso: {dados.get('error')}")

    recursos, desconhecidos = [], []
    for res in dados["result"]["resources"]:
        nome = res.get("name", "")
        tabua = tabua_id_do_nome(nome)
        if tabua:
            recursos.append(Recurso(tabua, nome.strip(), res["url"], res["id"], res.get("last_modified")))
        elif nome.lower().startswith("tábua de risco"):
            desconhecidos.append(nome)
    recursos.sort(key=lambda r: r.tabua_id)
    return recursos, desconhecidos
