"""Teste de download da tábua de risco do ZARC (issue #11).

Descobre os arquivos pelo nome via CKAN (sem fixar IDs), baixa as safras pedidas
em streaming e mede: tempo, tamanho, sha256, User-Agent aceito e primeira linha.
Não guarda o CSV: só calcula o hash enquanto baixa.

Uso: python pipeline/teste_download.py "2016/2017,2025/2026" [saida.json]
Só biblioteca padrão do Python.
"""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.request

PACOTE = (
    "https://dados.agricultura.gov.br/api/3/action/package_show"
    "?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico"
)
UAS = {
    "identificavel": "zarc-brasil/0.1 (+https://github.com/juanalemau/zarc-brasil)",
    "navegador": ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
}
TIMEOUT = 600
BLOCO = 1024 * 1024


def abrir(url: str, ua: str):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    return urllib.request.urlopen(req, timeout=TIMEOUT)


def recursos(ua: str) -> dict[str, dict]:
    with abrir(PACOTE, ua) as r:
        dados = json.load(r)
    return {res["name"]: res for res in dados["result"]["resources"]}


def baixar(url: str, ua: str) -> dict:
    inicio = time.monotonic()
    h = hashlib.sha256()
    total = 0
    primeira = b""
    with abrir(url, ua) as r:
        status = r.status
        etag = r.headers.get("ETag")
        tipo = r.headers.get("Content-Type")
        while bloco := r.read(BLOCO):
            if not primeira:
                primeira = bloco.split(b"\n", 1)[0]
            h.update(bloco)
            total += len(bloco)
    segundos = time.monotonic() - inicio
    return {
        "ok": True,
        "status": status,
        "bytes": total,
        "mb": round(total / 1e6, 1),
        "segundos": round(segundos, 1),
        "mb_por_s": round(total / 1e6 / segundos, 2) if segundos else None,
        "sha256": h.hexdigest(),
        "etag": etag,
        "content_type": tipo,
        "colunas": primeira.decode("utf-8-sig", "replace").count(";") + 1,
    }


def tentar(url: str) -> dict:
    """Tenta primeiro o UA identificável; se falhar, o de navegador."""
    tentativas = []
    for nome, ua in UAS.items():
        try:
            res = baixar(url, ua)
            res["user_agent"] = nome
            res["tentativas"] = tentativas
            return res
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            tentativas.append({"user_agent": nome, "erro": f"{type(e).__name__}: {e}"})
    return {"ok": False, "tentativas": tentativas}


def main() -> int:
    safras = [s.strip() for s in (sys.argv[1] if len(sys.argv) > 1 else "2016/2017,2025/2026").split(",")]
    saida = sys.argv[2] if len(sys.argv) > 2 else "resultado-download.json"

    resultado = {
        "executado_em": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "ambiente": os.environ.get("RUNNER_NAME", "local"),
    }
    try:
        lista = recursos(UAS["identificavel"])
        resultado["ckan"] = {"ok": True, "recursos": len(lista)}
    except Exception as e:  # noqa: BLE001 — queremos registrar qualquer falha
        resultado["ckan"] = {"ok": False, "erro": f"{type(e).__name__}: {e}"}
        lista = {}

    resultado["safras"] = {}
    for safra in safras:
        nome = f"Tábua de risco - Safra {safra}"
        if nome not in lista:
            resultado["safras"][safra] = {"ok": False, "erro": "recurso não encontrado no CKAN"}
            continue
        print(f"Baixando {nome}...", flush=True)
        res = tentar(lista[nome]["url"])
        res["last_modified"] = lista[nome].get("last_modified")
        resultado["safras"][safra] = res
        print(json.dumps(res, ensure_ascii=False), flush=True)

    with open(saida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)

    linhas = [
        "## Teste de download da tábua ZARC",
        "",
        f"CKAN: {'✅' if resultado['ckan']['ok'] else '❌'}",
        "",
        "| Safra | OK | MB | Segundos | MB/s | User-Agent | Colunas |",
        "|---|---|---|---|---|---|---|",
    ]
    for safra, r in resultado["safras"].items():
        linhas.append(
            f"| {safra} | {'✅' if r.get('ok') else '❌'} | {r.get('mb', '-')} | {r.get('segundos', '-')} | "
            f"{r.get('mb_por_s', '-')} | {r.get('user_agent', '-')} | {r.get('colunas', '-')} |"
        )
    resumo = "\n".join(linhas)
    print(resumo)
    if destino := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(destino, "a", encoding="utf-8") as f:
            f.write(resumo + "\n")

    return 0 if resultado["ckan"]["ok"] and all(r.get("ok") for r in resultado["safras"].values()) else 1


if __name__ == "__main__":
    sys.exit(main())
