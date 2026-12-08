"""Fatias da API por município no Cloudflare R2, com troca atômica de versão (issue #18).

Formato: docs/arquitetura/modelo-de-dados.md §7. Para cada tábua, a versão atual de `versoes.json` vira:

    zarc/{tabua}/{versao_id}/{ibge}.json     soja + milho do município (chaves curtas)
    zarc/{tabua}/{versao_id}/_indice.json    culturas e municípios presentes; gravado por último

Ordem da publicação (plano §3, passos 11 e 12), para a API nunca ler dado pela metade:
1. fatias de cada versão nova num prefixo novo (que nunca muda depois de pronto); o `_indice.json`
   sobe por último e marca o prefixo como completo. Prefixo que já tem `_indice.json` não é refeito;
2. `versoes.json` e `status.json`;
3. **por último**, `atual.json` (o ponteiro que o Worker lê). Se algo falhar antes, o ponteiro não muda;
4. limpeza: em cada tábua ficam só as `--manter` versões mais recentes (a atual nunca sai).

O destino é o R2 (API compatível com S3, credenciais em variáveis de ambiente) ou uma pasta local
(`--local`), usada nos testes e para conferir as fatias sem conta na Cloudflare.

Uso:
    python -m zarc_pipeline.fatias --versoes versoes.json --parquet DIR [--anteriores DIR] (--local DIR | --r2)
    variáveis do --r2: R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET
"""

import argparse
import csv
import json
import os
import re
import sys
import tempfile
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import duckdb

from .publicar import RAIZ, arquivo_anterior

FORMATO = 1
MANTER = 3
CACHE_FATIA = "public, max-age=31536000, immutable"  # o nome tem a versão: o conteúdo nunca muda
CACHE_PONTEIRO = "public, max-age=60"


# --- destinos -------------------------------------------------------------------------------------


class PastaLocal:
    """Destino numa pasta: mesmo comportamento do R2, para testes e conferência."""

    def __init__(self, raiz: Path):
        self.raiz = raiz

    def existe(self, chave: str) -> bool:
        return (self.raiz / chave).is_file()

    def ler(self, chave: str) -> bytes | None:
        arq = self.raiz / chave
        return arq.read_bytes() if arq.is_file() else None

    def gravar(self, chave: str, dados: bytes, cache: str) -> None:
        arq = self.raiz / chave
        arq.parent.mkdir(parents=True, exist_ok=True)
        tmp = arq.with_name(arq.name + ".tmp")
        tmp.write_bytes(dados)
        tmp.replace(arq)

    def subpastas(self, prefixo: str) -> list[str]:
        pasta = self.raiz / prefixo
        return sorted(p.name for p in pasta.iterdir() if p.is_dir()) if pasta.is_dir() else []

    def apagar_prefixo(self, prefixo: str) -> int:
        pasta = self.raiz / prefixo
        arqs = [p for p in pasta.rglob("*") if p.is_file()]
        for p in arqs:
            p.unlink()
        for p in sorted(pasta.rglob("*"), reverse=True):
            p.rmdir()
        pasta.rmdir()
        return len(arqs)


def conta_r2(texto: str) -> str:
    """Account ID do R2. Aceita também o endpoint inteiro (`https://<id>.r2.cloudflarestorage.com`), que é o que
    a tela do token mostra; com jurisdição (`<id>.eu`) também vale. Erro claro em vez do "handshake failure" do
    TLS que a Cloudflare devolve para um ID que não existe. Nunca mostra o valor (é segredo)."""
    t = texto.strip().lower().removeprefix("https://").removeprefix("http://").split("/", 1)[0]
    t = t.removesuffix(".r2.cloudflarestorage.com")
    if not re.fullmatch(r"[0-9a-f]{32}(\.(eu|fedramp))?", t):
        raise SystemExit(
            f"R2_ACCOUNT_ID inválido ({len(texto.strip())} caracteres): deve ser o Account ID da Cloudflare, "
            "32 caracteres 0-9/a-f (aparece no endpoint https://<ACCOUNT_ID>.r2.cloudflarestorage.com)"
        )
    return t


class R2:
    """Bucket do Cloudflare R2 pela API S3. O token deve ter escrita só neste bucket."""

    def __init__(self, conta: str, chave: str, segredo: str, bucket: str):
        import boto3
        from botocore.config import Config

        self.bucket = bucket
        self.s3 = boto3.client(
            "s3",
            endpoint_url=f"https://{conta}.r2.cloudflarestorage.com",
            aws_access_key_id=chave,
            aws_secret_access_key=segredo,
            region_name="auto",
            config=Config(
                retries={"max_attempts": 10, "mode": "adaptive"},
                max_pool_connections=64,
                # o R2 não aceita todos os checksums novos do boto3
                request_checksum_calculation="when_required",
                response_checksum_validation="when_required",
            ),
        )

    @classmethod
    def do_ambiente(cls) -> R2:
        nomes = ("R2_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY", "R2_BUCKET")
        faltando = [v for v in nomes if not os.environ.get(v, "").strip()]
        if faltando:
            raise SystemExit(f"faltam variáveis de ambiente: {', '.join(faltando)}")
        e = {v: os.environ[v].strip() for v in nomes}
        conta = conta_r2(e["R2_ACCOUNT_ID"])
        return cls(conta, e["R2_ACCESS_KEY_ID"], e["R2_SECRET_ACCESS_KEY"], e["R2_BUCKET"])

    def existe(self, chave: str) -> bool:
        return self.ler(chave) is not None

    def ler(self, chave: str) -> bytes | None:
        try:
            return self.s3.get_object(Bucket=self.bucket, Key=chave)["Body"].read()
        except self.s3.exceptions.NoSuchKey:
            return None

    def gravar(self, chave: str, dados: bytes, cache: str) -> None:
        self.s3.put_object(
            Bucket=self.bucket, Key=chave, Body=dados, ContentType="application/json; charset=utf-8", CacheControl=cache
        )

    def subpastas(self, prefixo: str) -> list[str]:
        nomes = []
        for pag in self.s3.get_paginator("list_objects_v2").paginate(
            Bucket=self.bucket, Prefix=prefixo.rstrip("/") + "/", Delimiter="/"
        ):
            nomes += [p["Prefix"].rstrip("/").rsplit("/", 1)[-1] for p in pag.get("CommonPrefixes", [])]
        return sorted(nomes)

    def apagar_prefixo(self, prefixo: str) -> int:
        n = 0
        for pag in self.s3.get_paginator("list_objects_v2").paginate(
            Bucket=self.bucket, Prefix=prefixo.rstrip("/") + "/"
        ):
            objs = [{"Key": o["Key"]} for o in pag.get("Contents", [])]
            if objs:
                self.s3.delete_objects(Bucket=self.bucket, Delete={"Objects": objs, "Quiet": True})
                n += len(objs)
        return n


# --- geração --------------------------------------------------------------------------------------


def _json(obj) -> bytes:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def culturas_da_api(curados: Path) -> list[str]:
    with (curados / "culturas.csv").open(encoding="utf-8") as f:
        return sorted(r["cultura_id"] for r in csv.DictReader(f) if r["na_api"] == "true")


def municipios(curados: Path) -> dict[int, dict]:
    with (curados / "municipios.csv").open(encoding="utf-8") as f:
        return {int(r["ibge"]): {"nome": r["nome"], "uf": r["uf"]} for r in csv.DictReader(f)}


def gerar(parquet: Path, culturas: list[str], munis: dict[int, dict]) -> tuple[dict[int, bytes], dict]:
    """Fatias de uma versão: {ibge: json} e o índice. Linhas em ordem fixa (mesma entrada, mesmos bytes)."""
    con = duckdb.connect()
    con.execute(
        "create temp table t as select * from read_parquet(?) where cultura_id in (select unnest(?))",
        [parquet.as_posix(), culturas],
    )
    versoes = [r[0] for r in con.execute("select distinct versao_id from t").fetchall()]
    if len(versoes) > 1:
        raise ValueError(f"{parquet.name}: mais de uma versao_id ({versoes})")
    linhas = con.execute(
        """
        select geocodigo, cultura_id, nome_cultura_original, cod_cultura, cod_ciclo, cod_solo, cod_manejo, cod_nm,
            cod_clima, produtividade_texto, coalesce(portaria_id, portaria_original), portaria_original,
            portaria_numero, portaria_data_tabua, riscos, duplicata
        from t
        order by geocodigo, cultura_id, cod_ciclo, cod_solo, cod_manejo nulls first, cod_nm nulls first,
            cod_clima nulls first, produtividade_texto nulls first, portaria_original, riscos
        """
    ).fetchall()
    versao = versoes[0] if versoes else None
    fatias: dict[int, dict] = {}
    for geo, cid, nome, cod, c, s, m, nm, cl, pt, p, p_orig, p_num, p_data, r, dup in linhas:
        f = fatias.get(geo)
        if f is None:
            info = munis.get(geo, {})
            f = fatias[geo] = {
                "v": FORMATO, "versao": versao, "ibge": geo, "uf": info.get("uf"), "municipio": info.get("nome"),
                "culturas": {}, "portarias": {},
            }  # fmt: skip
        cult = f["culturas"].setdefault(cid, {"nome_original": nome, "cod_cultura": cod, "linhas": []})
        linha = {"c": c, "s": s, "m": m, "nm": nm, "cl": cl, "p": p, "r": r}
        if pt is not None:
            linha["pt"] = pt
        if dup is not None:
            linha["d"] = dup
        cult["linhas"].append(linha)
        f["portarias"].setdefault(
            p, {"original": p_orig, "numero": p_num, "data_tabua": p_data.isoformat() if p_data else None}
        )
    indice = {
        "v": FORMATO,
        "versao": versao,
        "culturas": {
            cid: n for cid, n in con.execute("select cultura_id, count(*) from t group by 1 order by 1").fetchall()
        },
        "municipios": sorted(fatias),
        "linhas": len(linhas),
    }
    return {geo: _json(f) for geo, f in fatias.items()}, indice


# --- publicação -----------------------------------------------------------------------------------


def _enviar(destino, itens: Iterable[tuple[str, bytes]], cache: str, paralelo: int) -> int:
    itens = list(itens)
    with ThreadPoolExecutor(paralelo) as ex:
        list(ex.map(lambda kv: destino.gravar(kv[0], kv[1], cache), itens))
    return len(itens)


def versoes_para_manter(tabua: dict, manter: int) -> list[str]:
    """As `manter` versões mais recentes da tábua (ordem do catálogo), sempre com a atual."""
    ids = [v["versao_id"] for v in tabua.get("versoes", [])][-manter:]
    if tabua.get("atual") and tabua["atual"] not in ids:
        ids.append(tabua["atual"])
    return ids


def parquet_da_versao(versao: dict, pasta: Path | None, anteriores: Path | None, cache: Path) -> Path:
    """Parquet da versão: o da normalização desta rodada (se for a mesma versão) ou o do Release."""
    if pasta:
        local = pasta / f"zarc-{versao['versao_id'].split('@')[0]}.parquet"
        if local.exists():
            kv = dict(
                duckdb.execute(
                    "select decode(key), decode(value) from parquet_kv_metadata(?)", [local.as_posix()]
                ).fetchall()
            )
            if kv.get("versao_id") == versao["versao_id"]:
                return local
    return arquivo_anterior(versao["arquivos"]["parquet"], anteriores, cache)


def publicar(
    destino,
    catalogo: dict,
    *,
    parquet: Path | None = None,
    anteriores: Path | None = None,
    curados: Path = RAIZ / "dados" / "curados",
    manter: int = MANTER,
    paralelo: int = 32,
    agora: str | None = None,
) -> dict:
    """Publica as fatias das versões atuais e troca o ponteiro. Devolve o resumo do que foi feito."""
    culturas, munis = culturas_da_api(curados), municipios(curados)
    resumo: dict = {"enviadas": {}, "ja_existiam": [], "apagadas": {}}
    atual = {"formato": FORMATO, "gerado_em": agora, "tabuas": {}}
    with tempfile.TemporaryDirectory() as tmp:
        for tabua, t in sorted(catalogo.get("tabuas", {}).items()):
            if not t.get("atual"):
                continue
            versao = next(v for v in t["versoes"] if v["versao_id"] == t["atual"])
            prefixo = f"zarc/{tabua}/{versao['versao_id']}"
            bruto = destino.ler(f"{prefixo}/_indice.json")
            if bruto is None:
                arq = parquet_da_versao(versao, parquet, anteriores, Path(tmp))
                fatias, indice = gerar(arq, culturas, munis)
                if indice["versao"] not in (None, versao["versao_id"]):
                    raise ValueError(f"{arq.name}: versao_id {indice['versao']} ≠ {versao['versao_id']}")
                indice["versao"] = versao["versao_id"]
                n = _enviar(destino, ((f"{prefixo}/{geo}.json", b) for geo, b in fatias.items()), CACHE_FATIA, paralelo)
                destino.gravar(f"{prefixo}/_indice.json", _json(indice), CACHE_FATIA)  # marca: prefixo completo
                resumo["enviadas"][tabua] = n
            else:
                indice = json.loads(bruto)
                resumo["ja_existiam"].append(tabua)
            atual["tabuas"][tabua] = {
                "versao": versao["versao_id"],
                "linhas": indice["linhas"],
                "municipios": len(indice["municipios"]),
                "culturas": indice["culturas"],
            }
        destino.gravar("versoes.json", _json(catalogo), CACHE_PONTEIRO)
        destino.gravar(
            "status.json",
            _json({"formato": FORMATO, "publicado_em": agora, "release": catalogo.get("release")}),
            CACHE_PONTEIRO,
        )
        destino.gravar("atual.json", _json(atual), CACHE_PONTEIRO)  # por último: a troca de versão

    # limpeza depois da troca: nada que o ponteiro aponta é apagado
    for tabua, t in catalogo.get("tabuas", {}).items():
        fica = set(versoes_para_manter(t, manter))
        for nome in destino.subpastas(f"zarc/{tabua}"):
            if nome not in fica:
                resumo["apagadas"][f"zarc/{tabua}/{nome}"] = destino.apagar_prefixo(f"zarc/{tabua}/{nome}")
    return resumo


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--versoes", type=Path, required=True, help="versoes.json do Release de dados mais recente")
    ap.add_argument("--parquet", type=Path, help="Parquets da normalização desta rodada (evita baixar)")
    ap.add_argument("--anteriores", type=Path, help="pasta com arquivos de Releases já baixados")
    ap.add_argument("--curados", type=Path, default=RAIZ / "dados" / "curados")
    ap.add_argument("--manter", type=int, default=MANTER)
    alvo = ap.add_mutually_exclusive_group(required=True)
    alvo.add_argument("--local", type=Path, help="grava numa pasta em vez do R2")
    alvo.add_argument("--r2", action="store_true", help="grava no R2 (credenciais no ambiente)")
    a = ap.parse_args(argv)

    destino = R2.do_ambiente() if a.r2 else PastaLocal(a.local)
    catalogo = json.loads(a.versoes.read_text(encoding="utf-8"))
    agora = datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    resumo = publicar(
        destino, catalogo, parquet=a.parquet, anteriores=a.anteriores, curados=a.curados, manter=a.manter, agora=agora
    )
    for tabua, n in resumo["enviadas"].items():
        print(f"{tabua}: {n} fatias enviadas")
    if resumo["ja_existiam"]:
        print(f"já publicadas: {', '.join(resumo['ja_existiam'])}")
    for prefixo, n in resumo["apagadas"].items():
        print(f"apagado {prefixo} ({n} arquivos)")
    print("atual.json atualizado")
    return 0


if __name__ == "__main__":
    sys.exit(main())
