# Créditos e avisos de terceiros

## Projetos que inspiraram ou ajudam a conferir este projeto

- **[agrobr](https://github.com/bruno-portfolio/agrobr)** — biblioteca Python (MIT) que normaliza fontes do agro brasileiro, incluindo o ZARC. Usada apenas como referência e em testes de conferência dos nossos resultados; nenhum código foi copiado. As equivalências de culturas renomeadas entre safras em `dados/curados/cultura_safra.csv` (ex.: `Trigo Irrigado` → `trigo` + irrigado, `Milho` → Milho 1ª Safra) foram conferidas contra a tabela de renomeações da agrobr (v2.0.1, `zarc/models.py`) e batem com ela. Ela é instalada só no grupo opcional `conferencia` do `pipeline/pyproject.toml`, para o teste cruzado `tests/test_conferencia_agrobr.py`; não faz parte do que é publicado. Se algum trecho for adaptado no futuro, o aviso de copyright e a licença MIT dela serão reproduzidos aqui.

## Dependências

As dependências de código e suas licenças ficam listadas nos arquivos de cada parte (`pipeline/pyproject.toml`, `api/package.json`).
