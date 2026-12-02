# Visão e arquitetura inicial (rascunho 2026-12-01)

> Rascunho para discussão. O plano técnico final sai do `arquiteto-software` + `especialista-agro` depois de confirmar as fontes de dados.

## Problema
Produtor, agrônomo, cooperativa, banco e dev de agtech precisam saber **quando plantar com risco aceitável** (ZARC) e **o que cada estado proíbe ou exige** (vazio sanitário, calendário de semeadura). Hoje isso está em CSVs enormes, PDFs de portaria e sites estaduais diferentes. A API da Embrapa (Agritec) existe, mas é paga (R$ 250/mês por 10 mil req.; grátis só um teste de 1 mês ou 1.000 req.) e não cobre regras estaduais nem histórico.

## Diferenciais
1. **Grátis e aberto** (código MIT, dados citando a fonte).
2. **Histórico por safra** versionado — dá para comparar o que mudou.
3. **Regras estaduais** num formato único.
4. **Feed de novidades** (o que mudou, onde, quando, com link da norma).

## Formas de acesso no MVP (decidido 2026-12-02)
- API HTTP com documentação OpenAPI interativa.
- **Servidor MCP** para assistentes de IA (ex.: "posso plantar soja em Londrina dia 15/10?").
- **Exemplos copiáveis** em curl, JavaScript e Python.
- **Arquivos prontos para baixar** (JSON e Parquet por safra).

## Fontes de dados
| Fonte | Conteúdo | Coleta |
|---|---|---|
| ZARC — tábua de risco (MAPA, dados abertos, CSV, CC-BY) | risco 20/30/40% por município × cultura × solo (AD1–AD6 / tipos 1–3) × ciclo × decêndio | job agendado |
| Portarias ZARC (gov.br / DOU) | publicação/alteração por UF e safra | job + INLABS (a confirmar) |
| Agências estaduais (ADAPAR, IMA, etc.) | vazio sanitário, calendário de semeadura | extração assistida por IA + revisão humana |

**Atenção:** o ZARC está migrando de 3 tipos de solo para 6 classes de água disponível (AD1–AD6) — modelo de dados precisa suportar os dois.

## Arquitetura candidata (custo ~zero)
1. **Coleta**: GitHub Actions agendado baixa CSVs e portarias.
2. **Dados versionados** por safra (auditáveis).
3. **API estática** (JSON pré-gerado por município/cultura) num CDN grátis.
4. **API de consulta** leve (ex.: Cloudflare Workers + D1) para filtros.
5. **Docs** OpenAPI interativa, chave grátis com limite generoso, feed de novidades.

Exemplos:
```
GET /v1/zarc?municipio=4106902&cultura=soja&safra=2025-2026&solo=AD3
GET /v1/estados/PR/regras
GET /v1/novidades
```

## Em aberto

- Stack final (a decidir com o arquiteto).
- Escopo do MVP (quais culturas/estados primeiro).
- Resultado da pesquisa de concorrentes (`docs/pesquisa/`).
