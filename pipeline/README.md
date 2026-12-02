# pipeline/

Python: coleta da tábua do ZARC no portal do MAPA, normalização (DuckDB/Parquet), diferenças entre versões e publicação.

- `zarc_pipeline/coleta.py` — descobre as tábuas no CKAN pelo nome, baixa com novas tentativas, confere o tamanho pelo ETag, calcula o sha256 e registra estado + diário (issue #12). Uso: `uv run python -m zarc_pipeline.coleta --estado DIR --downloads DIR [--tabuas 2025-2026]`.
- Testes: `uv run --group dev pytest` (servidor local que imita o portal; não acessa a internet).

Dados baixados nunca vão para o Git; localmente ficam em `~/.local/share/zarc-brasil`.
