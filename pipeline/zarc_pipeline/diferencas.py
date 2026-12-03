"""Diferenças entre duas versões de uma tábua e histórico "válido de/até" (issue #17).

Modelo: docs/arquitetura/modelo-de-dados.md §3.5 e §4.

Diferenças (`zarc-diferencas-{versao}.parquet`), uma linha por **chave natural** que mudou:
- `nova` / `removida`: a chave só existe numa das versões;
- `alterada`: mudou o risco de algum decêndio, a portaria ou outro atributo (`campos_mudados`).
Chaves repetidas na fonte (ver pipeline/README.md) são comparadas como conjunto: o "conteúdo" da chave
é a lista ordenada das suas linhas. Quando cada lado tem uma linha só, `decendios_mudados` diz
quais decêndios mudaram e de que valor para qual.

Histórico (`zarc-historico-{tabua}.parquet`, "SCD tipo 2"): cada linha da tábua (sem `versao_id` e
`duplicata`, que só fazem sentido dentro de uma versão) com
`valido_desde_versao` e `valido_ate_versao` (nulo = ainda vale). Uma linha só ganha registro novo
quando algo nela muda; linhas idênticas repetidas na fonte contam como ocorrências distintas.
"""

import duckdb

# Atributos comparados além do risco (os da chave natural não entram: mudança neles = outra chave).
ATRIBUTOS = [
    "riscos", "portaria_original", "nome_cultura_original", "cultura_id", "uf", "municipio_original",
    "cod_munic_sicor", "cod_meso", "cod_micro", "nome_clima", "nome_manejo", "manejo_efetivo", "clima_implicito",
]  # fmt: skip
FILTRO = ["cultura_id", "uf", "geocodigo", "cod_ciclo", "cod_solo", "cod_manejo", "cod_nm", "cod_clima"]
PARQUET = "(FORMAT parquet, COMPRESSION zstd, COMPRESSION_LEVEL 9)"


def _sql_str(caminho) -> str:
    return "'" + str(caminho).replace("'", "''") + "'"


def _conteudo(fonte: str) -> str:
    """Uma linha por chave, com o conteúdo de todas as linhas dela (ordenado) para comparar."""
    linha = " || '§' || ".join(f"coalesce(cast({c} as varchar), '∅')" for c in ATRIBUTOS)
    attrs = ", ".join(f"any_value({c}) as {c}" for c in ATRIBUTOS if c != "riscos")
    filtro = ", ".join(f"any_value({c}) as {c}" for c in FILTRO if c not in ATRIBUTOS)
    return f"""
        select chave, count(*) as n,
            string_agg({linha}, '¶' order by {linha}) as conteudo,
            case when count(*) = 1 then any_value(riscos) end as riscos_unico,
            string_agg(distinct riscos, ' | ' order by riscos) as riscos,
            {attrs}, {filtro}
        from read_parquet({fonte}) group by chave
    """


def diferencas(con: duckdb.DuckDBPyConnection, antes, depois, versao_antes: str, versao_depois: str, destino) -> dict:
    """Compara dois Parquets da mesma tábua; grava o diff e devolve o resumo."""
    con.execute(f"create or replace temp table a as {_conteudo(_sql_str(antes))}")
    con.execute(f"create or replace temp table d as {_conteudo(_sql_str(depois))}")
    mudados = ", ".join(f"case when a.{c} is distinct from d.{c} then '{c}' end" for c in ATRIBUTOS if c != "riscos")
    filtro = ", ".join(f"coalesce(d.{c}, a.{c}) as {c}" for c in FILTRO)
    con.execute(
        f"""
        create or replace temp table diff as
        select
            ? as versao_id, ? as versao_anterior_id,
            coalesce(d.chave, a.chave) as chave,
            case when a.chave is null then 'nova' when d.chave is null then 'removida' else 'alterada' end
                as tipo_mudanca,
            {filtro},
            a.riscos as riscos_antes, d.riscos as riscos_depois,
            case when a.riscos_unico is not null and d.riscos_unico is not null and a.chave is not null
                then [{{'n': i, 'antes': a.riscos_unico[i], 'depois': d.riscos_unico[i]}}
                      for i in range(1, 37) if a.riscos_unico[i] <> d.riscos_unico[i]]
            end as decendios_mudados,
            a.portaria_original as portaria_antes, d.portaria_original as portaria_depois,
            case when a.chave is not null and d.chave is not null then
                list_filter([
                    case when a.riscos is distinct from d.riscos then 'riscos' end,
                    case when a.n <> d.n then 'linhas_repetidas' end,
                    {mudados}
                ], lambda x: x is not null)
            end as campos_mudados
        from a full outer join d on a.chave = d.chave
        where a.chave is null or d.chave is null or a.conteudo <> d.conteudo or a.n <> d.n
        """,
        [versao_depois, versao_antes],
    )
    con.execute(
        f"copy (select * from diff order by cultura_id nulls last, uf, geocodigo, chave) "
        f"to {_sql_str(destino)} {PARQUET}"
    )
    tot = dict(con.execute("select tipo_mudanca, count(*) from diff group by 1").fetchall())
    resumo = {"novas": tot.get("nova", 0), "removidas": tot.get("removida", 0), "alteradas": tot.get("alterada", 0)}
    # diff_resumo (§4.2): cultura × UF × portaria nova; alimenta o feed (#22).
    resumo["por_cultura_uf_portaria"] = [
        dict(zip(("cultura_id", "uf", "portaria", "novas", "removidas", "alteradas"), r, strict=True))
        for r in con.execute(
            """
            select cultura_id, uf, coalesce(portaria_depois, portaria_antes),
                count(*) filter (where tipo_mudanca = 'nova'),
                count(*) filter (where tipo_mudanca = 'removida'),
                count(*) filter (where tipo_mudanca = 'alterada')
            from diff group by all order by all
            """
        ).fetchall()
    ]
    return resumo


def _com_identidade(con: duckdb.DuckDBPyConnection, fonte: str) -> None:
    """Tabela `atual`: as linhas da versão com `linha_hash` (64 bits do md5 do conteúdo completo) e `ocorrencia`
    (nº da cópia, para linhas idênticas repetidas na fonte). A identidade é (linha_hash, ocorrencia)."""
    cols = [r[0] for r in con.execute(f"describe select * from read_parquet({fonte})").fetchall()]
    # `duplicata` descreve o contexto (se há outra linha igual), não a linha: fica fora da identidade.
    conteudo = ", ".join(f"coalesce(cast({c} as varchar), '∅')" for c in cols if c not in ("versao_id", "duplicata"))
    con.execute(
        f"""
        create or replace temp table atual as
        select * exclude (versao_id, duplicata), md5_number_upper(concat_ws('§', {conteudo})) as linha_hash
        from read_parquet({fonte})
        """
    )
    con.execute(
        "create or replace temp table atual as "
        "select *, row_number() over (partition by linha_hash order by chave) as ocorrencia from atual"
    )


def historico(con: duckdb.DuckDBPyConnection, historico_antes, parquet_atual, versao_atual: str, destino) -> dict:
    """Aplica a versão atual sobre o histórico anterior (ou cria do zero, se `historico_antes` for None)."""
    _com_identidade(con, _sql_str(parquet_atual))
    if historico_antes is None:
        con.execute(
            "create or replace temp table hist as "
            "select *, ? as valido_desde_versao, cast(null as varchar) as valido_ate_versao from atual",
            [versao_atual],
        )
    else:
        con.execute(f"create or replace temp table h0 as select * from read_parquet({_sql_str(historico_antes)})")
        # A versão que estava valendo é a mais recente citada no histórico.
        ultima = con.execute(
            "select max(v) from (select valido_desde_versao v from h0 union all select valido_ate_versao from h0)"
        ).fetchone()[0]
        con.execute(
            """
            create or replace temp table hist as
            select * from h0 where valido_ate_versao is not null          -- já encerradas: ficam
            union all by name
            select h.* replace (                                            -- abertas: encerram se sumiram
                case when n.linha_hash is null then ? end as valido_ate_versao)
            from h0 h left join atual n using (linha_hash, ocorrencia)
            where h.valido_ate_versao is null
            union all by name
            select n.*, ? as valido_desde_versao, cast(null as varchar) as valido_ate_versao   -- novas
            from atual n anti join (select * from h0 where valido_ate_versao is null) h
                using (linha_hash, ocorrencia)
            """,
            [ultima, versao_atual],
        )
    con.execute(
        f"copy (select * from hist order by cultura_id nulls last, uf, geocodigo, chave, valido_desde_versao) "
        f"to {_sql_str(destino)} {PARQUET}"
    )
    abertas, fechadas = con.execute(
        "select count(*) filter (where valido_ate_versao is null), "
        "count(*) filter (where valido_ate_versao is not null) from hist"
    ).fetchone()
    return {"linhas_validas": abertas, "linhas_encerradas": fechadas}
