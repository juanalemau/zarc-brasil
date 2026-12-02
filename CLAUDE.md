# zarc-brasil — instruções para o Claude

Projeto público: API gratuita do ZARC + regras estaduais do agro brasileiro. Leia `docs/visao.md` e `docs/decisoes.md` antes de propor qualquer coisa.

## Regras
- Fale com o Juan em **português**. Docs do projeto em português do Brasil.
- **Conventional Commits 1.0.0** em commits, títulos de PR e releases (hook `commit-msg` valida).
- Nada de segredos no repo (hook `pre-commit` roda gitleaks).
- O disco é NTFS: runtime pesado (venvs, caches, dados baixados) fica em `~/.local/share/zarc-brasil`, fora do repo.
- **Dados oficiais:** sempre guardar fonte (URL, nº da portaria, data de publicação) junto de cada registro. Nunca inventar regra; se não houver fonte, não entra.
- Concorrentes (ex.: Embrapa Agritec): estudar só por documentação pública, termos de uso e comportamento observável legítimo. Nada de descompilar apps, burlar autenticação, raspar áreas logadas ou violar termos de uso.
- Decisões de escopo são do Juan: apresente opções + recomendação e registre em `docs/decisoes.md`.

## Agentes do projeto (`.claude/agents/`)
- `especialista-agro` — ZARC, MAPA, Proagro/seguro rural, regras estaduais.
- `arquiteto-software` — arquitetura, stack, custos, modelo de dados.
- `product-owner` — público, prioridades, backlog, critérios de aceitação.
- `ux-designer` — portal de documentação, exemplos, experiência do dev (usar só quando houver interface).

Fora do repo esses agentes não carregam: use `general-purpose` mandando ler `.claude/agents/<nome>.md`.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

Rules:
- When graphify-out/graph.json exists, run `graphify query "<question>"` before your first grep, search or source-file read for a codebase question, and put this rule in every subagent prompt that explores code. Read raw files only for lines the graph or an earlier read already located. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
- A committed graphify-out/graph.json is rewritten whole on every build, so a large diff to it in a pull request is expected. Do not flag it as churn or suggest skipping the graph rebuild or its hooks.
