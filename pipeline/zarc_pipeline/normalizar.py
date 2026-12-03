"""Normaliza as tábuas de risco do ZARC para Parquet, com checagens de qualidade (issue #15).

Para cada `tabua-*.csv` baixada pela coleta, gera:
- `zarc-{tabua}.parquet` — uma linha por linha da tábua, no formato de docs/arquitetura/modelo-de-dados.md §3.1;
- `relatorio-{tabua}.json` — contagens, avisos e bloqueios.

Qualquer surpresa que mude o significado do dado **bloqueia** (código de saída 1, sem Parquet):
cabeçalho diferente, valor de decêndio fora de {vazio, 0, 20, 30, 40, 50}, código sem rótulo em
`codigos.csv`, geocódigo fora do IBGE, cultura de soja/milho sem `cultura_id` ou arquivo diferente do
registrado pela coleta. Duplicatas da chave natural não bloqueiam: ficam marcadas e contadas.

Uso:
    python -m zarc_pipeline.normalizar --tabuas DIR --saida DIR [--estado DIR] [--curados ../dados/curados]
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import duckdb

COLUNAS = [
    "Nome_cultura", "SafraIni", "SafraFin", "Cod_Cultura", "Cod_Ciclo", "Cod_Solo", "geocodigo", "UF",
    "municipio", "Cod_Clima", "Nome_Clima", "Cod_Outros_Manejos", "Nome_Outros_Manejos", "Produtividade",
    "Cod_NM", "Cod_Munic", "Cod_Meso", "Cod_Micro", "Portaria",
    *[f"dec{i}" for i in range(1, 37)],
]  # fmt: skip
DECENDIOS = [f"dec{i}" for i in range(1, 37)]
# Valor na fonte → caractere no texto `riscos` (modelo de dados §3.2). Vazio vira ".".
RISCO_CHAR = {"0": "0", "20": "2", "30": "3", "40": "4", "50": "5"}
# Colunas cujo valor precisa ter rótulo em codigos.csv.
DIMENSOES = {
    "solo": "Cod_Solo",
    "ciclo": "Cod_Ciclo",
    "clima": "Cod_Clima",
    "manejo": "Cod_Outros_Manejos",
    "nm": "Cod_NM",
}
# Culturas do escopo da API: sem mapeamento, bloqueia (as demais ficam com cultura_id nulo e aviso).
ESCOPO_API = ("soja", "milho")
# `Port.160_de_29-05-2020`, `port.231_09_12_2016`, `port213_23-10-2017`, `Port. 416_de_28-12-2023`…
RE_PORTARIA = r"(?i)^port\.?\s*(\d+)[_-](?:de_)?(\d{2})[-_](\d{2})[-_](\d{4})$"

PARQUET = "(FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 9, ROW_GROUP_SIZE 200000"


class Bloqueio(Exception):
    """Problema que impede publicar a tábua."""

    def __init__(self, motivos: list[str]):
        super().__init__("; ".join(motivos))
        self.motivos = motivos


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        while bloco := f.read(1 << 20):
            h.update(bloco)
    return h.hexdigest()


def _lista_sql(valores) -> str:
    return ", ".join("'" + v.replace("'", "''") + "'" for v in valores)


def carregar_curados(con: duckdb.DuckDBPyConnection, curados: Path) -> None:
    for nome in ("cultura_safra", "codigos", "municipios", "culturas"):
        arq = (curados / f"{nome}.csv").as_posix()
        con.execute(
            f"create or replace temp table {nome} as "
            f"select * from read_csv('{arq}', header=true, all_varchar=true, delim=',', quote='\"')"
        )


def normalizar_tabua(
    con: duckdb.DuckDBPyConnection, csv: Path, saida: Path, meta: dict | None = None, *, safra_esperada=None
) -> dict:
    """Valida e normaliza uma tábua; devolve o relatório. Levanta `Bloqueio` se não puder publicar."""
    tabua = csv.stem.removeprefix("tabua-")
    sha = sha256_arquivo(csv)
    meta = meta or {}
    if meta.get("sha256") and meta["sha256"] != sha:
        raise Bloqueio([f"sha256 {sha[:12]}… diferente do registrado pela coleta ({meta['sha256'][:12]}…)"])
    versao_id = meta.get("versao_id") or f"{tabua}@local.{sha[:8]}"
    rel: dict = {"tabua": tabua, "versao_id": versao_id, "sha256": sha, "avisos": []}

    con.execute(
        "create or replace temp table bruto as select * from read_csv(?, delim=';', header=true, "
        "all_varchar=true, quote='\"', strict_mode=true, null_padding=false)",
        [csv.as_posix()],
    )
    colunas = [r[0] for r in con.execute("describe bruto").fetchall()]
    if colunas != COLUNAS:
        raise Bloqueio([f"cabeçalho diferente do esperado: {colunas}"])
    rel["linhas"] = con.execute("select count(*) from bruto").fetchone()[0]
    if rel["linhas"] == 0:
        raise Bloqueio(["tábua sem linhas"])

    motivos: list[str] = []

    # 1. Decêndios só com valores conhecidos.
    valores = con.execute(
        "select v, count(*) from (unpivot bruto on " + ", ".join(DECENDIOS) + " into name d value v) group by v"
    ).fetchall()
    contagem_risco = {v: n for v, n in valores}
    estranhos = {v: n for v, n in contagem_risco.items() if v not in RISCO_CHAR}
    if estranhos:
        motivos.append(f"valores de decêndio fora de {{vazio, 0, 20, 30, 40, 50}}: {estranhos}")
    # unpivot descarta nulos; conta à parte.
    rel["celulas_vazias"] = con.execute(
        "select " + " + ".join(f"count(*) filter ({d} is null)" for d in DECENDIOS) + " from bruto"
    ).fetchone()[0]
    rel["celulas_por_valor"] = {k: contagem_risco[k] for k in sorted(contagem_risco)}

    # 2. Códigos com rótulo em codigos.csv (vazio = código '').
    for dim, col in DIMENSOES.items():
        faltando = con.execute(
            f"select distinct coalesce(trim({col}), '') c from bruto "
            f"where c not in (select coalesce(codigo, '') from codigos where dimensao = ?) order by 1",
            [dim],
        ).fetchall()
        if faltando:
            motivos.append(f"códigos de {dim} sem rótulo em codigos.csv: {[r[0] for r in faltando]}")

    # 3. Geocódigos do IBGE (ou áreas não municipais conhecidas).
    geos = con.execute(
        "select distinct geocodigo from bruto where geocodigo not in (select ibge from municipios) order by 1"
    ).fetchall()
    if geos:
        motivos.append(f"geocódigos fora de municipios.csv: {[r[0] for r in geos][:20]}")

    if motivos:
        raise Bloqueio(motivos)

    # 4. Normalização.
    riscos_sql = " || ".join(
        f"coalesce(case {d} " + " ".join(f"when '{k}' then '{v}'" for k, v in RISCO_CHAR.items()) + " end, '.')"
        for d in DECENDIOS
    )
    con.execute(
        f"""
        create or replace temp table norm as
        with b as (
            select *,
                case when coalesce(trim(SafraIni), '') <> '' then trim(SafraIni) || '-' || trim(SafraFin)
                     else replace(lower(strip_accents(trim(SafraFin))), ' ', '-') end as safra,
                regexp_extract(trim(Portaria), '{RE_PORTARIA}', ['num', 'd', 'm', 'a']) as p
            from bruto
        )
        select
            ? as versao_id,
            b.safra,
            trim(b.Cod_Cultura) as cod_cultura,
            b.Nome_cultura as nome_cultura_original,
            cs.cultura_id,
            cast(b.geocodigo as integer) as geocodigo,
            trim(b.UF) as uf,
            b.municipio as municipio_original,
            trim(b.Cod_Munic) as cod_munic_sicor,
            trim(b.Cod_Meso) as cod_meso,
            trim(b.Cod_Micro) as cod_micro,
            cast(b.Cod_Ciclo as smallint) as cod_ciclo,
            cast(b.Cod_Solo as smallint) as cod_solo,
            case when cast(b.Cod_Solo as smallint) between 11 and 16 then 'AD' else 'TIPO' end as solo_sistema,
            cast(b.Cod_Solo as smallint) - case when cast(b.Cod_Solo as smallint) >= 11 then 10 else 0 end
                as solo_classe,
            cast(b.Cod_Clima as smallint) as cod_clima,
            nullif(trim(b.Nome_Clima), '') as nome_clima,
            nullif(cs.clima_implicito, '') as clima_implicito,
            cast(b.Cod_Outros_Manejos as smallint) as cod_manejo,
            nullif(trim(b.Nome_Outros_Manejos), '') as nome_manejo,
            coalesce(
                replace(lower(strip_accents(cm.rotulo)), ' ', '-'), nullif(cs.manejo_implicito, '')
            ) as manejo_efetivo,
            case when cm.rotulo is not null then 'coluna'
                 when nullif(cs.manejo_implicito, '') is not null then 'nome_cultura' end as manejo_origem,
            cast(b.Cod_NM as smallint) as cod_nm,
            nullif(trim(b.Produtividade), '') as produtividade_texto,
            b.Portaria as portaria_original,
            case when b.p.num <> '' then b.p.a || '-' || cast(cast(b.p.num as integer) as varchar) end
                as portaria_id,
            case when b.p.num <> '' then cast(b.p.num as integer) end as portaria_numero,
            case when b.p.num <> '' then try_cast(b.p.a || '-' || b.p.m || '-' || b.p.d as date) end
                as portaria_data_tabua,
            {riscos_sql} as riscos
        from b
        left join cultura_safra cs
            on cs.safra = b.safra and cs.cod_cultura = trim(b.Cod_Cultura)
            and cs.nome_cultura_original = b.Nome_cultura
        left join codigos cm on cm.dimensao = 'manejo' and cm.codigo = trim(b.Cod_Outros_Manejos)
            and trim(b.Cod_Outros_Manejos) <> ''
        """,
        [versao_id],
    )

    if safra_esperada:
        outras = con.execute("select distinct safra from norm where safra <> ?", [safra_esperada]).fetchall()
        if outras:
            raise Bloqueio([f"safras {[r[0] for r in outras]} dentro do arquivo da safra {safra_esperada}"])
    rel["safras"] = [r[0] for r in con.execute("select distinct safra from norm order by 1").fetchall()]

    # 5. Culturas sem cultura_id.
    sem_id = con.execute(
        "select safra, cod_cultura, nome_cultura_original, count(*) from norm where cultura_id is null "
        "group by all order by all"
    ).fetchall()
    rel["culturas_sem_id"] = [{"safra": s, "cod_cultura": c, "nome": n, "linhas": k} for s, c, n, k in sem_id]
    no_escopo = [r for r in sem_id if any(e in r[2].lower() for e in ESCOPO_API)]
    if no_escopo:
        raise Bloqueio([f"culturas do escopo da API sem cultura_id em cultura_safra.csv: {no_escopo}"])
    if sem_id:
        rel["avisos"].append(f"{len(sem_id)} culturas sem cultura_id (fora do escopo da API)")

    # 6. Portarias que não seguem nenhum padrão conhecido: ficam só com o texto original.
    rel["portarias_sem_padrao"] = [
        r[0]
        for r in con.execute(
            "select distinct portaria_original from norm where portaria_id is null order by 1"
        ).fetchall()
    ]
    rel["portarias"] = con.execute("select count(distinct portaria_id) from norm").fetchone()[0]
    if rel["portarias_sem_padrao"]:
        rel["avisos"].append(f"{len(rel['portarias_sem_padrao'])} grafias de portaria fora do padrão")

    # 7. Chave natural (modelo de dados §3.1) e duplicatas.
    chave_sql = " || '|' || ".join(
        f"coalesce(cast({c} as varchar), '')"
        for c in (
            "safra", "cod_cultura", "geocodigo", "cod_ciclo", "cod_solo", "cod_manejo", "cod_clima", "cod_nm",
            "produtividade_texto",
        )
    )  # fmt: skip
    con.execute(
        f"""
        create or replace temp table final as
        select left(sha256({chave_sql}), 16) as chave, *
        from norm
        """
    )
    # duplicata: null = chave única; 'identica' = mesma linha repetida; 'portarias_diferentes' = mesmos
    # riscos publicados por mais de uma portaria; 'riscos_diferentes' = a fonte diz coisas diferentes
    # para a mesma combinação (não escolhemos uma: as duas ficam, e a API precisa tratar).
    con.execute(
        """
        create or replace temp table final as
        select *,
            case when count(*) over w = 1 then null
                 when count(distinct riscos) over w > 1 then 'riscos_diferentes'
                 when count(distinct portaria_original) over w > 1 then 'portarias_diferentes'
                 else 'identica' end as duplicata
        from final
        window w as (partition by chave)
        """
    )
    tipos = con.execute(
        "select duplicata, count(*), count(distinct chave) from final where duplicata is not null group by 1"
    ).fetchall()
    rel["duplicatas"] = {t: {"linhas": n, "chaves": k} for t, n, k in sorted(tipos)}
    if tipos:
        total = sum(n for _, n, _ in tipos)
        rel["avisos"].append(f"{total} linhas com chave natural repetida: {rel['duplicatas']}")
        rel["conflitos"] = [
            dict(zip(("chave", "cultura", "uf", "geocodigo", "ciclo", "solo", "portaria", "riscos"), r, strict=True))
            for r in con.execute(
                "select chave, nome_cultura_original, uf, geocodigo, cod_ciclo, cod_solo, portaria_original, riscos "
                "from final where duplicata = 'riscos_diferentes' order by all limit 200"
            ).fetchall()
        ]

    rel["linhas_por_cultura"] = {
        (c or f"(sem id) {n}"): k
        for c, n, k in con.execute(
            "select cultura_id, any_value(nome_cultura_original), count(*) from final group by 1 order by 1"
        ).fetchall()
    }

    # 8. Grava (ordenado para comprimir bem e para leitura por cultura/município).
    saida.mkdir(parents=True, exist_ok=True)
    destino = saida / f"zarc-{tabua}.parquet"
    kv = {"versao_id": versao_id, "sha256_fonte": sha, "tabua": tabua, "licenca": "CC-BY-4.0"}
    for k in ("recurso_nome", "url", "ckan_last_modified"):
        if meta.get(k):
            kv[k] = meta[k]
    kv_sql = ", ".join(f"{k}: '{str(v).replace(chr(39), chr(39) * 2)}'" for k, v in kv.items())
    tmp = destino.with_suffix(".parquet.tmp")
    con.execute(
        f"copy (select * from final order by cultura_id nulls last, safra, uf, geocodigo, cod_ciclo, cod_solo, "
        f"cod_manejo, cod_clima, cod_nm, chave) to '{tmp.as_posix()}' {PARQUET}, KV_METADATA {{{kv_sql}}})"
    )
    tmp.replace(destino)
    rel["parquet"] = destino.name
    rel["parquet_bytes"] = destino.stat().st_size
    return rel


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tabuas", type=Path, required=True, help="pasta com tabua-*.csv baixadas pela coleta")
    p.add_argument("--saida", type=Path, required=True)
    p.add_argument("--estado", type=Path, help="pasta de estado da coleta (estado.json com sha256 e versao_id)")
    p.add_argument("--curados", type=Path, default=Path(__file__).resolve().parents[2] / "dados" / "curados")
    p.add_argument("--so", nargs="*", help="só estas tábuas (ex.: 2025-2026 perene-olericola-sem-safra)")
    a = p.parse_args(argv)

    estado = {}
    if a.estado and (a.estado / "estado.json").exists():
        estado = json.loads((a.estado / "estado.json").read_text(encoding="utf-8"))

    arquivos = sorted(a.tabuas.glob("tabua-*.csv"))
    if a.so:
        arquivos = [f for f in arquivos if f.stem.removeprefix("tabua-") in a.so]
    if not arquivos:
        print(f"nenhuma tabua-*.csv em {a.tabuas}", file=sys.stderr)
        return 1

    con = duckdb.connect()
    carregar_curados(con, a.curados)
    falhas = 0
    a.saida.mkdir(parents=True, exist_ok=True)
    for csv in arquivos:
        tabua = csv.stem.removeprefix("tabua-")
        esperada = tabua if tabua[:1].isdigit() else None
        print(f"normalizando {csv.name}...", flush=True)
        try:
            rel = normalizar_tabua(con, csv, a.saida, estado.get(tabua), safra_esperada=esperada)
            rel["status"] = "ok"
            print(
                f"  {rel['linhas']:,} linhas, {rel['parquet_bytes'] / 1e6:.1f} MB, "
                f"repetidas: {sum(d['linhas'] for d in rel['duplicatas'].values())}, avisos: {len(rel['avisos'])}"
            )
            for av in rel["avisos"]:
                print(f"::warning::{tabua}: {av}")
        except Bloqueio as e:
            falhas += 1
            rel = {"tabua": tabua, "status": "bloqueado", "motivos": e.motivos}
            for m in e.motivos:
                print(f"::error::{tabua}: {m}")
        (a.saida / f"relatorio-{tabua}.json").write_text(
            json.dumps(rel, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8"
        )
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
