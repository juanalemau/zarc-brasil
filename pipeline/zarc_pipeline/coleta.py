"""Coleta da tábua de risco: descobre, decide se baixa, baixa, compara o hash e registra.

Estado (`estado.json`): o que se sabe da última coleta de cada tábua.
Diário (`coletas.jsonl`): uma linha por verificação (tabela `fonte_coleta` do modelo de dados).

Uso:
    python -m zarc_pipeline.coleta --estado DIR --downloads DIR [--tabuas 2025-2026,2026-2027] [--forcar]
"""

import argparse
import json
import os
import sys
import urllib.error
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from . import USER_AGENT, ckan, download


@dataclass
class Resultado:
    coleta_id: str
    tabua_id: str
    recurso_nome: str
    recurso_id_ckan: str
    url: str
    ckan_last_modified: str | None
    http_etag: str | None
    bytes_esperados: int | None
    bytes_baixados: int | None
    sha256: str | None
    resultado: str  # sem_mudanca | nova_versao | falha_download
    versao_id: str | None
    arquivo: str | None
    detalhe: str | None
    coletado_em: str
    user_agent: str = USER_AGENT


def agora() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def versao_id(tabua_id: str, last_modified: str | None, sha256: str, coletado_em: str) -> str:
    data = (last_modified or coletado_em)[:10]
    return f"{tabua_id}@{data}.{sha256[:8]}"


def ler_estado(pasta: Path) -> dict:
    arq = pasta / "estado.json"
    return json.loads(arq.read_text(encoding="utf-8")) if arq.exists() else {}


def gravar_estado(pasta: Path, estado: dict) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    tmp = pasta / "estado.json.tmp"
    tmp.write_text(json.dumps(estado, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    tmp.replace(pasta / "estado.json")


def registrar(pasta: Path, res: Resultado) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    with (pasta / "coletas.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(res), ensure_ascii=False) + "\n")


def coletar_recurso(
    rec: ckan.Recurso,
    anterior: dict,
    pasta_downloads: Path,
    forcar: bool = False,
    **opcoes_download,
) -> Resultado:
    momento = agora()
    base = dict(
        coleta_id=f"{momento}/{rec.tabua_id}",
        tabua_id=rec.tabua_id,
        recurso_nome=rec.nome,
        recurso_id_ckan=rec.recurso_id,
        url=rec.url,
        ckan_last_modified=rec.last_modified,
        coletado_em=momento,
    )

    try:
        cab = download.cabecalho(rec.url)
    except (urllib.error.URLError, OSError, TimeoutError) as e:
        cab = download.Cabecalho(None, None)
        aviso_head = f"HEAD falhou ({type(e).__name__}); baixando mesmo assim"
    else:
        aviso_head = None

    # Atalho: mesmo ETag e mesma data no CKAN que da última vez → nada a baixar.
    if (
        not forcar
        and cab.etag
        and cab.etag == anterior.get("http_etag")
        and rec.last_modified == anterior.get("ckan_last_modified")
    ):
        return Resultado(
            **base,
            http_etag=cab.etag,
            bytes_esperados=cab.bytes_esperados,
            bytes_baixados=None,
            sha256=anterior.get("sha256"),
            resultado="sem_mudanca",
            versao_id=anterior.get("versao_id"),
            arquivo=None,
            detalhe="ETag e last_modified iguais; não baixado",
        )

    destino = pasta_downloads / f"tabua-{rec.tabua_id}.csv"
    try:
        b = download.baixar(rec.url, destino, **opcoes_download)
    except download.FalhaDownload as e:
        return Resultado(
            **base,
            http_etag=cab.etag,
            bytes_esperados=cab.bytes_esperados,
            bytes_baixados=None,
            sha256=None,
            resultado="falha_download",
            versao_id=None,
            arquivo=None,
            detalhe=str(e),
        )

    comum = dict(
        **base,
        http_etag=b.etag,
        bytes_esperados=download.bytes_do_etag(b.etag),
        bytes_baixados=b.bytes,
        sha256=b.sha256,
    )
    notas = [n for n in (aviso_head, f"{b.tentativas} tentativa(s)") if n]

    if b.sha256 == anterior.get("sha256"):
        # O portal republica tudo toda semana: a data muda, o conteúdo não.
        destino.unlink(missing_ok=True)
        return Resultado(
            **comum,
            resultado="sem_mudanca",
            versao_id=anterior.get("versao_id"),
            arquivo=None,
            detalhe="; ".join(["conteúdo idêntico (mesmo sha256)", *notas]),
        )

    return Resultado(
        **comum,
        resultado="nova_versao",
        versao_id=versao_id(rec.tabua_id, rec.last_modified, b.sha256, momento),
        arquivo=str(destino),
        detalhe="; ".join(notas) or None,
    )


def atualizar_estado(estado: dict, res: Resultado) -> None:
    if res.resultado == "falha_download":
        estado.setdefault(res.tabua_id, {})["ultima_falha"] = res.coletado_em
        return
    item = estado.setdefault(res.tabua_id, {})
    item.update(
        recurso_nome=res.recurso_nome,
        ckan_last_modified=res.ckan_last_modified,
        http_etag=res.http_etag,
        sha256=res.sha256,
        versao_id=res.versao_id,
        verificado_em=res.coletado_em,
    )
    if res.resultado == "nova_versao":
        item["versao_desde"] = res.coletado_em


def executar(pasta_estado: Path, pasta_downloads: Path, tabuas: set[str] | None, forcar: bool, portal: str) -> int:
    recursos, desconhecidos = ckan.descobrir(portal)
    for nome in desconhecidos:
        print(f"::warning::Recurso com nome desconhecido no CKAN: {nome!r}", flush=True)
    if tabuas:
        faltando = tabuas - {r.tabua_id for r in recursos}
        for t in sorted(faltando):
            print(f"::error::Tábua {t} não encontrada no CKAN", flush=True)
        recursos = [r for r in recursos if r.tabua_id in tabuas]

    estado = ler_estado(pasta_estado)
    resultados = []
    for rec in recursos:
        print(f"→ {rec.tabua_id}", flush=True)
        res = coletar_recurso(rec, estado.get(rec.tabua_id, {}), pasta_downloads, forcar)
        registrar(pasta_estado, res)
        atualizar_estado(estado, res)
        gravar_estado(pasta_estado, estado)
        resultados.append(res)
        print(f"  {res.resultado} {res.versao_id or ''} {res.detalhe or ''}", flush=True)

    linhas = [
        "## Coleta da tábua ZARC",
        "",
        "| Tábua | Resultado | Versão | MB |",
        "|---|---|---|---|",
    ]
    for r in resultados:
        mb = f"{r.bytes_baixados / 1e6:.1f}" if r.bytes_baixados else "-"
        linhas.append(f"| {r.tabua_id} | {r.resultado} | {r.versao_id or '-'} | {mb} |")
    resumo = "\n".join(linhas)
    print(resumo)
    if destino := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(destino, "a", encoding="utf-8") as f:
            f.write(resumo + "\n")

    falhou = any(r.resultado == "falha_download" for r in resultados) or (tabuas and faltando)
    return 1 if falhou else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--estado", type=Path, required=True, help="pasta do estado.json e coletas.jsonl")
    p.add_argument("--downloads", type=Path, required=True, help="pasta onde ficam os CSVs novos")
    p.add_argument("--tabuas", help="lista separada por vírgula (ex.: 2025-2026,perene-olericola-sem-safra)")
    p.add_argument("--forcar", action="store_true", help="baixa mesmo com ETag igual")
    p.add_argument("--portal", default=ckan.PORTAL)
    a = p.parse_args(argv)
    tabuas = {t.strip() for t in a.tabuas.split(",")} if a.tabuas else None
    return executar(a.estado, a.downloads, tabuas, a.forcar, a.portal)


if __name__ == "__main__":
    sys.exit(main())
