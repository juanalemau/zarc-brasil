# pipeline/

Python: coleta da tábua do ZARC no portal do MAPA, normalização (DuckDB/Parquet), diferenças entre versões e publicação.

- `teste_download.py` — teste da issue #11 (o portal aceita downloads do GitHub Actions?).

Dados baixados nunca vão para o Git; localmente ficam em `~/.local/share/zarc-brasil`.
