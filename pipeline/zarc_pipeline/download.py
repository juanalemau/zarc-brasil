"""Download robusto dos CSVs do portal do MAPA.

O servidor ignora `Range` (não dá para retomar) e não manda `Content-Length`,
mas o ETag tem o formato "<mtime>-<bytes>": usamos o tamanho dele para conferir.
"""

import hashlib
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from . import USER_AGENT

BLOCO = 1024 * 1024
_ETAG = re.compile(r'^(?:W/)?"?[^"-]+-(\d+)"?$')


class FalhaDownload(Exception):
    pass


@dataclass(frozen=True)
class Cabecalho:
    etag: str | None
    last_modified: str | None

    @property
    def bytes_esperados(self) -> int | None:
        return bytes_do_etag(self.etag)


@dataclass(frozen=True)
class Baixado:
    caminho: Path
    bytes: int
    sha256: str
    etag: str | None
    tentativas: int


def bytes_do_etag(etag: str | None) -> int | None:
    if not etag:
        return None
    m = _ETAG.match(etag.strip())
    return int(m[1]) if m else None


def _abrir(url: str, metodo: str, timeout: int):
    req = urllib.request.Request(url, method=metodo, headers={"User-Agent": USER_AGENT})
    return urllib.request.urlopen(req, timeout=timeout)


def cabecalho(url: str, timeout: int = 60) -> Cabecalho:
    with _abrir(url, "HEAD", timeout) as r:
        return Cabecalho(r.headers.get("ETag"), r.headers.get("Last-Modified"))


def baixar(
    url: str,
    destino: Path,
    tentativas: int = 3,
    espera_inicial: float = 10.0,
    timeout: int = 600,
) -> Baixado:
    """Baixa para `destino` calculando o sha256; repete com espera crescente.

    Se o ETag informar o tamanho e o arquivo vier diferente, descarta e tenta de novo.
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    parcial = destino.with_suffix(destino.suffix + ".parcial")
    ultimo_erro: Exception | None = None

    for n in range(1, tentativas + 1):
        try:
            h = hashlib.sha256()
            total = 0
            with _abrir(url, "GET", timeout) as r, parcial.open("wb") as f:
                etag = r.headers.get("ETag")
                while bloco := r.read(BLOCO):
                    f.write(bloco)
                    h.update(bloco)
                    total += len(bloco)
            esperado = bytes_do_etag(etag)
            if esperado is not None and esperado != total:
                raise FalhaDownload(f"tamanho {total} difere do ETag ({esperado})")
            parcial.replace(destino)
            return Baixado(destino, total, h.hexdigest(), etag, n)
        except (urllib.error.URLError, OSError, TimeoutError, FalhaDownload) as e:
            ultimo_erro = e
            parcial.unlink(missing_ok=True)
            if n < tentativas:
                time.sleep(espera_inicial * 3 ** (n - 1))

    raise FalhaDownload(f"{tentativas} tentativas falharam: {type(ultimo_erro).__name__}: {ultimo_erro}")
