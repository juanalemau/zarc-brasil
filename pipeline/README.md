# pipeline/

Python: coleta da tábua do ZARC no portal do MAPA, normalização (DuckDB/Parquet), diferenças entre versões e publicação.

- `zarc_pipeline/coleta.py` — descobre as tábuas no CKAN pelo nome, baixa com novas tentativas, confere o tamanho pelo ETag, calcula o sha256 e registra estado + diário (issue #12). Uso: `uv run python -m zarc_pipeline.coleta --estado DIR --downloads DIR [--tabuas 2025-2026]`.
- `zarc_pipeline/normalizar.py` — transforma cada tábua em `zarc-{tabua}.parquet` (formato de `docs/arquitetura/modelo-de-dados.md` §3.1) e grava `relatorio-{tabua}.json` (issue #15). **Bloqueia** (sai com erro e não grava o Parquet) se aparecer cabeçalho diferente, valor de decêndio fora de {vazio, 0, 20, 30, 40, 50}, código sem rótulo em `dados/curados/codigos.csv`, geocódigo fora do IBGE, soja/milho sem `cultura_id` ou arquivo diferente do que a coleta registrou. Uso: `uv run python -m zarc_pipeline.normalizar --tabuas DIR --estado DIR --saida DIR`. As 12 tábuas (9,6 milhões de linhas) levam cerca de 1 minuto e viram 118 MB.
- `zarc_pipeline/publicar.py` — monta o Release de dados `dados-AAAA-MM-DD` (issue #16). Só gera versão nova quando o **sha256** de uma tábua muda em relação ao `versoes.json` do último Release (a data no portal muda toda semana sem o conteúdo mudar). O Release leva os arquivos das tábuas que mudaram (`zarc-{tabua}.parquet`, `zarc-{tabua}.ndjson.gz` com `riscos_lista`, `fonte-original-{tabua}.csv.zst` byte a byte igual ao baixado) mais `versoes.json` (catálogo de **todas** as versões, com link de cada arquivo e `status` `publicada`/`substituida`), `dicionarios.zip`, `LICENSE-DADOS.md` e `SHA256SUMS`. Tábua bloqueada na normalização, ou com queda de mais de 5% nas linhas, fica de fora (a anterior continua valendo). Sem mudança, cria só `NADA_MUDOU`. No GitHub: workflow `coleta` com a opção **publicar** ligada (desligada, os arquivos ficam só como artefato para conferir).
- `zarc_pipeline/diferencas.py` — diferenças entre duas versões de uma tábua (`zarc-diferencas-{versao}.parquet`: nova / removida / alterada por chave natural, com os decêndios que mudaram) e histórico "válido de/até" (`zarc-historico-{tabua}.parquet`) (issue #17). O `publicar.py` chama os dois para cada tábua com versão nova, baixando o Parquet e o histórico da versão anterior pelos links do `versoes.json` (ou lendo de `--anteriores DIR`). Tempo medido: 6 s para comparar 1,2 milhão de linhas; 10 s para o histórico de 2,5 milhões.
- `zarc_pipeline/fatias.py` — fatias da API no Cloudflare R2 (issue #18): para a versão atual de cada tábua em `versoes.json`, um JSON por município com soja e milho (`zarc/{tabua}/{versao_id}/{ibge}.json`, formato em `docs/arquitetura/modelo-de-dados.md` §7) e o `_indice.json`, gravado por último para marcar o prefixo como completo. Depois sobe `versoes.json` e `status.json` e, **por último**, `atual.json` (o ponteiro que a API lê); se o envio cair no meio, o ponteiro não muda. Prefixo que já tem `_indice.json` não é refeito; por tábua ficam as 3 versões mais recentes. Uso: `uv run python -m zarc_pipeline.fatias --versoes versoes.json --parquet DIR (--local DIR | --r2)`; o `--r2` lê `R2_ACCOUNT_ID`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY` e `R2_BUCKET` do ambiente (no GitHub, *Secrets* do repositório). Medido: 58 mil fatias, 236 MB (mediana 3,4 KB, maior 14,6 KB), 26 s para gerar.
- `zarc_pipeline/dicionarios.py` — gera os dicionários de `dados/curados/` (ver o README de lá).
- Testes: `uv run --group dev pytest` (servidor local que imita o portal e CSVs pequenos montados no teste; não acessa a internet).
- Teste cruzado com a [agrobr](https://github.com/bruno-portfolio/agrobr) (MIT), fora do CI porque precisa das tábuas baixadas: `ZARC_TABUAS=DIR ZARC_PARQUET=DIR uv run --group dev --group conferencia pytest tests/test_conferencia_agrobr.py`. Sete amostras (soja com NM, milho, trigo com nome antigo, perenes, chaves repetidas) batem 100%.

### Chaves repetidas na fonte

A chave natural (safra, código da cultura, município, ciclo, solo, manejo, clima, NM, produtividade) se repete em algumas tábuas. Nada é descartado; a coluna `duplicata` diz o tipo:

| `duplicata` | O que é | Onde aparece (coleta de 2026-12-02) |
|---|---|---|
| nulo | chave única | quase tudo; 2021/22 em diante sem nenhuma repetição |
| `identica` | a mesma linha repetida | Feijão Caupi 2016–2019, perenes |
| `portarias_diferentes` | mesmos riscos publicados por duas portarias | 2018/19 a 2020/21 (milho, algodão, soja), Mamão |
| `riscos_diferentes` | a fonte diz coisas diferentes para a mesma combinação | 7 chaves: Milho 2ª Safra (MS, 2017/18) e Mamão (BA, Portaria 251/2011, janelas partidas em duas linhas) |

A API (#20) precisa decidir como mostrar `riscos_diferentes`; o pipeline só marca.

Dados baixados e Parquets nunca vão para o Git; localmente ficam em `~/.local/share/zarc-brasil` (use `UV_PROJECT_ENVIRONMENT=~/.local/share/zarc-brasil/venv` para o ambiente não cair no disco NTFS).
