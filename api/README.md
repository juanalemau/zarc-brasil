# api/

Cloudflare Worker em TypeScript ([Hono](https://hono.dev) + `@hono/zod-openapi`): API `/v1`, contrato `/openapi.json` gerado das rotas e documentação interativa em `/docs` ([Scalar](https://scalar.com)). O servidor MCP (`/mcp`) entra na issue #25.

## Rotas (issue #19)

| Rota | Fonte dos dados |
|---|---|
| `GET /v1/status` | `atual.json`, `versoes.json` e `status.json` no R2 (lidos a cada 60 s no máximo) |
| `GET /v1/safras` | idem, com a versão, a fonte e os links dos arquivos de cada safra |
| `GET /v1/culturas?safra=` | `dados/curados/culturas.csv` e `cultura_safra.csv` (embutidos) |
| `GET /v1/dicionarios` · `/v1/dicionarios/{nome}` | `codigos.csv` e `decendios.csv` (embutidos) |
| `GET /v1/municipios?q=&uf=&limite=` · `/v1/municipios/{ibge}` | `municipios.csv` e `municipio_grafias.csv` (embutidos) |
| `GET /openapi.json` · `GET /docs` | gerados do código |

Os dicionários vão **embutidos** no Worker (`src/gerado/dicionarios.json`, ~60 KB comprimido): não gastam leitura no R2 e mudam junto com o código. O arquivo é gerado dos CSVs com `npm run gerar` e o CI falha se ele estiver desatualizado. Erros seguem a RFC 9457 (`application/problem+json`).

## Comandos

```bash
npm ci
npm run gerar   # dados/curados/*.csv → src/gerado/dicionarios.json
npm run tipos   # tsc
npm test        # vitest (R2 de mentira, sem rede)
npx wrangler dev --persist-to DIR   # local; carregue atual.json/versoes.json com `wrangler r2 object put --local`
```

No PC do Juan, `api/node_modules` é um link para `~/.local/share/zarc-brasil/api-node_modules` (o disco do repositório é NTFS).

## Deploy

Workflow `api`, a cada push na `main` que toque `api/` ou `dados/curados/`. Precisa dos segredos `CLOUDFLARE_API_TOKEN` (permissão *Workers Scripts: Edit*) e `CLOUDFLARE_ACCOUNT_ID`; sem eles o deploy é pulado com aviso. O Worker lê o bucket `zarc-brasil` pelo binding `DADOS` e nunca grava nele.
