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
