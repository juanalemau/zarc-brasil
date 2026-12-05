# Plano de arquitetura e stack do MVP

> Issues #7 (arquitetura e stack) e #8 (modelo de dados, ver `modelo-de-dados.md`).
> Escrito pelo `arquiteto-software` em 2026-12-02. **Rascunho para decisão do Juan**: as escolhas de stack e de escopo só valem depois de registradas em `docs/decisoes.md`.
> Limites de planos grátis consultados nas páginas oficiais em 2026-12-02. Eles mudam: reconfira antes de cada etapa que depender deles.
> Convenção: **[a confirmar]** = não verifiquei numa fonte primária ou depende de teste.

## 0. Decisões do Juan (2026-12-02) — valem sobre o resto deste documento

1. **Stack aprovada** (Actions + DuckDB → R2 + Releases → Worker Hono, sem banco).
2. **Endereço:** começa no `workers.dev` grátis. Domínio próprio fica para antes do lançamento público (cache na borda melhor).
3. **Acesso para todo o público, sem prejudicar empresas atrás de VPN/NAT** (muitas pessoas saindo pelo mesmo IP). Substitui a seção 11.2:
   - **Sem chave**: qualquer pessoa usa direto, com limite por IP **generoso** (300 req/min) — conta só abuso, não uso normal.
   - **Chave grátis opcional já no MVP**: login com GitHub, sem guardar e-mail; a chave tem **cota própria, independente do IP** (ex.: 3.000 req/min). Empresas atrás de VPN usam a chave e não disputam o limite do IP com os colegas. Chave guardada só em hash (KV).
   - **Volume alto**: arquivos Parquet/NDJSON no Releases e fatias estáticas cacheadas — não gastam cota.
   - O teto real é o do plano grátis do Worker (100 mil req/dia somando todos); a observabilidade avisa quando passar de 70%.
4. **Regras estaduais automáticas, com IA na transcrição.** Substitui a revisão humana obrigatória da seção 12:
   - **IA 1 (transcreve)**: extrai do PDF/XML oficial para o YAML, com o **trecho literal** de cada data e lista de municípios.
   - **IA 2 (revisa)**: outro modelo confere a transcrição contra o texto oficial, sem ver o raciocínio da IA 1.
   - **Validações automáticas**: esquema; cada data e número de norma tem que **aparecer literalmente** no texto oficial (bloqueia invenção); municípios batem com o IBGE; ≥ 90 dias de vazio (soja) / ≥ 30 (feijão); sem sobreposição; confere contra a portaria federal.
   - **Tudo passou → publica sozinho** (merge automático), marcado `confianca: ia_verificada`, com link da norma e item no feed.
   - **Qualquer falha ou divergência → abre PR** para o Juan revisar; não publica até aprovar.
   - Modelo sugerido: Gemini no plano grátis (já funciona no pipeline do blog; modelo local Qwen foi reprovado por inventar fatos). Chave só como segredo do Actions.
   - Correções posteriores aparecem no feed como `tipo=correcao`.

---

## 1. Resumo em 10 linhas

1. **Ninguém precisa de servidor ligado.** O trabalho pesado (baixar e processar os 2 GB de CSV) roda **no GitHub Actions**, de graça, uma vez por semana. O resultado são arquivos prontos.
2. Os arquivos prontos ficam no **Cloudflare R2** (armazenamento grátis até 10 GB, sem cobrança de tráfego) e no **GitHub Releases** (downloads grandes, sem limite de banda).
3. A **API** é um único **Cloudflare Worker** (código pequeno que roda na borda da Cloudflare): ele lê o arquivo certo no R2, filtra, calcula a "checagem de data" e responde em JSON. O mesmo Worker também é o **servidor MCP** e serve a **documentação interativa**.
4. **Não há banco de dados no caminho da consulta.** Os dados viram pequenos arquivos JSON por safra × município ("fatias"). Isso evita os limites diários de banco grátis e deixa tudo auditável.
5. **Histórico por versão de publicação**: cada vez que o conteúdo de um CSV muda (detectado por hash sha256 próprio), nasce uma nova versão, com diferença calculada linha a linha e item no feed de novidades.
6. **Regras estaduais** são arquivos YAML no próprio repositório. Só entram por **Pull Request** com validação automática e revisão humana.
7. Linguagens: **Python + DuckDB** no processamento; **TypeScript + Hono** no Worker.
8. A biblioteca `agrobr` (MIT) **não vira dependência**: estudamos, damos crédito e usamos como teste cruzado. Detalhes na seção 6.
9. **Custo estimado: R$ 0/mês.** Um domínio próprio (opcional, cerca de R$ 40/ano no registro.br) melhora o cache e a aparência.
10. O MVP está dividido em **18 etapas pequenas** (seção 18). Cada uma vira uma issue.

---

## 2. Componentes e diagrama

```mermaid
flowchart LR
  subgraph Fontes oficiais
    CKAN["dados.agricultura.gov.br<br/>(CKAN: tábua de risco, CSV)"]
    IBGE["API de Localidades IBGE<br/>(municípios)"]
    PORT["Portarias SDA/MAPA<br/>(PDF no DOU)"]
  end

  subgraph GitHub["GitHub (repositório público)"]
    GA["GitHub Actions<br/>pipeline semanal<br/>Python + DuckDB"]
    YAML["dados/regras/*.yaml<br/>(regras estaduais curadas)"]
    PR["Pull Request<br/>+ validação automática<br/>+ revisão humana"]
    REL["GitHub Releases<br/>Parquet / NDJSON / CSV bruto"]
  end

  subgraph Cloudflare
    R2["R2<br/>fatias JSON, índices,<br/>dicionários, versões, feed"]
    W["Worker (TypeScript + Hono)<br/>/v1 API · /mcp · /docs"]
  end

  HF["Hugging Face Datasets<br/>(espelho opcional)"]

  CKAN --> GA
  IBGE --> GA
  PORT -. leitura humana / IA .-> PR
  PR --> YAML
  YAML --> GA
  GA --> R2
  GA --> REL
  GA -. opcional .-> HF
  R2 --> W
  W --> DEV["Devs, cooperativas, bancos<br/>(curl / JS / Python)"]
  W --> IA["Assistentes de IA<br/>(cliente MCP)"]
  REL --> CIENT["Cientistas de dados<br/>(Parquet / DuckDB / pandas)"]
```

| Componente | O que faz | Onde roda |
|---|---|---|
| **Pipeline de ingestão** | Descobre, baixa, confere, normaliza, versiona, calcula diferenças e publica | GitHub Actions (runner Linux grátis) |
| **Dados curados** | Tabela de culturas, códigos, regras estaduais (YAML/CSV pequenos) | No próprio repositório Git |
| **Armazém de serviço** | Fatias JSON por safra × município, índices, dicionários, versões, feed | Cloudflare R2 |
| **Arquivos para baixar** | Parquet e NDJSON por safra e versão; CSV original compactado (auditoria) | GitHub Releases (+ espelho opcional no Hugging Face) |
| **API HTTP `/v1`** | Consulta, checagem de data, dicionários, versões, diferenças, regras, novidades | Cloudflare Worker |
| **Servidor MCP `/mcp`** | As mesmas funções em forma de "ferramentas" para IA | O mesmo Worker |
| **Documentação** | OpenAPI 3.1 + página interativa + exemplos | Arquivos estáticos do mesmo Worker (Workers Static Assets) |

---

## 3. Pipeline de ingestão, passo a passo

Roda em GitHub Actions, agendado (sugestão: **diário às 06h de Brasília só para checar metadados**, e o processamento completo **só quando algo mudou**). Também pode ser disparado à mão.

1. **Descobrir os arquivos.** Chama `package_show` do CKAN e acha cada recurso **pelo nome** ("Tábua de risco - Safra AAAA/AAAA"), nunca pelo ID (os IDs mudam a cada republicação). Se aparecer um nome novo (ex.: safra 2027/2028), registra e avisa.
2. **Decidir se precisa baixar.** Compara `last_modified` do CKAN e `ETag` HTTP com o que foi guardado na coleta anterior (arquivo de estado `estado/fontes.json` no R2). Como o portal republica tudo toda semana mesmo sem mudança, a data mudar **não basta**: o passo 4 decide de verdade.
3. **Baixar com cuidado.**
   - User-Agent identificável e educado (ex.: `zarc-brasil/1.0 (+URL do repositório)`). O servidor derruba o UA padrão do `curl`; se o identificável também for recusado, usar um UA de navegador e registrar isso no README. **[a confirmar no teste da etapa 1]**
   - Um arquivo por vez (o disco do runner tem 14 GB), timeout longo, 3 tentativas com espera crescente.
   - O servidor **ignora `Range`**: não dá para retomar download. Se cair, recomeça.
   - Conferir o tamanho baixado contra o número de bytes que vem no `ETag` (`"<mtime>-<bytes>"`). Se não bater, descarta.
4. **Calcular o hash.** sha256 do arquivo inteiro. **Se o hash é igual ao da última versão, para aqui** (nada mudou, só a data). Grava "verificado em" no estado.
5. **Validar a estrutura.** 55 colunas, cabeçalho esperado (removendo o BOM), separador `;`, valores de decêndio só em {vazio, 0, 20, 30, 40, 50}. Qualquer surpresa **bloqueia a publicação** e abre uma issue automática.
6. **Normalizar** (DuckDB, em SQL, segundos por arquivo; ver `modelo-de-dados.md`):
   - solo → `sistema_solo` (`TIPO`/`AD`) + `classe`; nunca converter um no outro;
   - cultura → `cultura_id` estável do projeto pela **tabela curada de equivalência**; nome e código originais ficam guardados;
   - município → nome oficial do IBGE; `4300001`/`4300002` marcados como "área não municipal";
   - portaria → texto original + número + data de **assinatura** (a data de publicação no DOU fica vazia até ser conferida);
   - decêndios → 36 valores preservados como publicados (0 = "não indicado", vazio = "sem informação", 50 = "como publicado, sem interpretação").
7. **Checar qualidade.** Unicidade da chave natural; % de linhas com cultura sem mapeamento (deve ser 0 para soja e milho); municípios desconhecidos; número de linhas comparado à versão anterior (queda de mais de 5% bloqueia e pede revisão humana, porque pode ser arquivo truncado do lado do MAPA).
8. **Criar a versão de publicação.** Novo `versao_id` (ver modelo), Parquet normalizado da safra inteira (todas as culturas) e registro em `versoes.json`.
9. **Calcular as diferenças** contra a versão anterior da mesma tábua: linhas novas, removidas e alteradas (quais decêndios mudaram, de que risco para qual). Gera um resumo por cultura × UF × portaria e os itens do **feed de novidades**.
10. **Gerar as fatias da API.** Para cada safra que mudou: um JSON compacto por município com as culturas do escopo da API (no MVP, soja e milho). Gera também índices (culturas por safra, municípios com dados).
11. **Publicar, nesta ordem** (para nunca servir dado pela metade):
    1. sobe as fatias novas num prefixo novo `zarc/{safra}/{versao_id}/...` no R2;
    2. sobe Parquet/NDJSON e o CSV original compactado (zstd) num Release `dados-AAAA-MM-DD`;
    3. por último, atualiza o ponteiro `atual.json` (qual versão de cada safra está no ar), o feed e o `status.json`.
    Se qualquer passo falhar, o ponteiro não muda e a API continua servindo a versão anterior.
12. **Limpar.** Apaga do R2 os prefixos de fatias com mais de 3 versões de idade (o histórico completo continua no Releases e no Parquet histórico).
13. **Avisar.** Resumo no log do Actions; issue automática em caso de falha ou de bloqueio de qualidade.

**Regras estaduais** têm um fluxo próprio (seção 10), disparado quando um PR com YAML é aceito.

**Medições feitas para dimensionar** (safra 2025/2026, arquivo de 223 MB baixado em 2026-12-02):

| Medida | Valor |
|---|---|
| Tempo de download (rede doméstica no Brasil) | cerca de 33 s |
| Tempo de leitura + conversão com DuckDB (notebook comum) | cerca de 8 s |
| Linhas | 1.026.973, das quais 1.020.383 têm algum decêndio ≠ 0 (quase nada é "só zeros") |
| Parquet zstd, todas as culturas | **12 MB** (de 223 MB) |
| Parquet zstd, só soja + milho (215.709 linhas) | **2,6 MB** |
| CSV original compactado com zstd -19 | **6,7 MB** |
| Londrina, soja + milho | 102 linhas; cerca de 10–15 KB em JSON compacto (estimado) |

Conclusão: o volume é pequeno depois de normalizado. O gargalo é **baixar** 2 GB, não processar.

---

## 4. Onde cada parte roda e por quê

| Parte | Onde | Por que lá | Plano B |
|---|---|---|---|
| Processar CSV grande | **GitHub Actions** (runner Linux: 4 CPU, 16 GB RAM, 14 GB de disco; grátis e sem limite de minutos em repositório público) | DuckDB lê 581 MB com folga; serverless (Workers: 128 MB de memória e 10 ms de CPU) não aguenta | Runner auto-hospedado no PC do Juan (também grátis), se o gov.br bloquear IPs de datacenter |
| Servir consultas | **Cloudflare Worker** | Grátis, sem servidor, roda perto do usuário, aguenta picos | Arquivos estáticos direto do R2/Releases (sem filtros) |
| Guardar fatias e estado | **Cloudflare R2** | 10 GB grátis, **tráfego de saída grátis**, Worker lê direto | GitHub Pages (1 GB) só com dados recentes |
| Downloads grandes | **GitHub Releases** | Arquivo até 2 GiB, **sem limite de tamanho total nem de banda** | R2 |
| Espelho para ciência de dados | **Hugging Face Datasets** (opcional) | Visível para quem usa pandas/DuckDB/`datasets`; Parquet tem visualizador | Só Releases |
| Regras estaduais | **Repositório Git + PR** | Revisão humana registrada, histórico grátis, sem painel admin para manter | — |

---

## 5. Stack escolhida e alternativas descartadas

### 5.1 Escolhas

| Camada | Escolha | Motivo |
|---|---|---|
| Linguagem do pipeline | **Python 3.12** | Ecossistema de dados; o Juan já usa `uv` |
| Motor de dados | **DuckDB** (+ `pyarrow` só se precisar) | Lê CSV enorme com pouca memória, escreve Parquet, faz diff com SQL; um arquivo só, sem servidor |
| Gerenciador de pacotes | **uv** | Rápido, trava versões (`uv.lock`) |
| Validação de esquema | **JSON Schema** (regras YAML) + checagens SQL no DuckDB | Mesma regra roda no CI e localmente |
| Linguagem da API | **TypeScript** | Linguagem nativa dos Workers |
| Framework da API | **Hono** + `@hono/zod-openapi` | Leve, feito para Workers; gera o **OpenAPI 3.1 a partir do código** (o contrato não fica desatualizado) |
| Página de docs | **Scalar API Reference** (MIT) servida como estático | Interativa ("testar agora"), mostra exemplos em curl/JS/Python |
| MCP | **SDK oficial do MCP em TypeScript**, transporte *Streamable HTTP* em modo sem estado, rota `/mcp` do mesmo Worker | Uma base de código só; sem Durable Objects. Alternativa: `createMcpHandler` do pacote `agents` da Cloudflare **[a confirmar a API exata na etapa 13]** |
| Armazenamento | **R2** (serviço) + **Releases** (downloads) | Ver seção 4 |
| Testes | `pytest` (pipeline) e `vitest` com o pool de Workers (API) | Padrões das duas linguagens |
| CI | GitHub Actions: lint, testes, gitleaks, validação de YAML, `commitlint` | Já é onde roda o pipeline |
| Deploy da API | `wrangler deploy` pelo Actions, com token da Cloudflare em segredo do GitHub | Sem deploy manual |

### 5.2 Alternativas descartadas

| Alternativa | Por que não (agora) |
|---|---|
| **Cloudflare D1** como banco da consulta | Plano grátis: 500 MB por banco, **5 milhões de linhas lidas por dia** e 100 mil escritas por dia; ao estourar, **o banco para até 00h UTC**. Carregar 1–2 milhões de linhas por versão estoura as escritas diárias, e consultas com filtro leem muitas linhas. Fatias no R2 não têm esse teto. D1 pode voltar depois para algo pequeno (ex.: chaves de API). |
| **Supabase** (Postgres) | 500 MB de banco, 5 GB de tráfego/mês e **projeto pausado após 1 semana sem uso**. Uma API pública não pode "dormir". |
| **Fly.io** | Novas contas só ganham US$ 5/mês de uso, e só para a organização pessoal, com cartão; seria um servidor para manter. |
| **Servidor próprio / VPS** | Custo fixo e manutenção (atualizações, segurança) para uma pessoa só. |
| **Só GitHub Pages (API 100% estática)** | 1 GB de site e 100 GB/mês de banda (limite "suave"); não faz checagem de data nem filtro; 61 mil arquivos por build é pesado. Fica como plano B de leitura. |
| **Cloudflare Pages Functions** | Contam no mesmo limite dos Workers e não trazem vantagem; o Worker com arquivos estáticos já cobre a documentação. |
| **Processar dentro do Worker** | 128 MB de memória e 10 ms de CPU por requisição: impossível com CSV de 260–581 MB. |
| **Python no Worker (Pyodide)** | Ainda mais lento para iniciar e com limites maiores de CPU; TypeScript é o caminho natural. |
| **pandas no pipeline** | Usa muito mais memória que DuckDB/Polars no arquivo de 581 MB. **Polars** seria uma boa alternativa; DuckDB ganha por fazer diff e Parquet direto em SQL. |
| **Depender da `agrobr`** | Ver seção 6. |

---

## 6. A biblioteca `agrobr` (MIT): reaproveitar, vendorizar ou estudar?

**O que ela faz bem:** descoberta via CKAN, cabeçalhos de navegador, conferência de tamanho, preserva 0/50/vazio sem interpretar, mapeia as 11 culturas renomeadas em 2024/25, cache DuckDB. Licença MIT, 123 estrelas, Python 3.11+.

| Opção | Prós | Contras |
|---|---|---|
| **A. Dependência** | Menos código | Biblioteca grande (41 fontes, extras opcionais); a primeira carga leva cerca de 3 min por validação linha a linha (nós fazemos em segundos com SQL); a v2 já quebrou compatibilidade; o nosso modelo (versão por hash, chave natural, solo em dois campos, cultura estável entre safras) é diferente do contrato dela |
| **B. Vendorizar (copiar trechos)** | Controle total | Temos de manter a cópia; o MIT exige manter o aviso de copyright e a licença junto do trecho |
| **C. Estudar + teste cruzado** (**recomendada**) | Independência; respeita a autoria; ganhamos uma "segunda opinião" automática | Escrevemos nosso próprio parse (cerca de 200 linhas de SQL/Python) |

**Recomendação: C.**
- Implementar nosso parse em DuckDB.
- Usar a `agrobr` **só como dependência de desenvolvimento** num teste de conferência: para uma amostra (ex.: soja PR 2025/26), os nossos 36 decêndios têm de bater com os dela.
- Se algum conhecimento dela for reaproveitado (ex.: a lista das 11 culturas renomeadas), citar no arquivo de dados curados e no `README` ("equivalências baseadas no trabalho da agrobr, MIT, © autor original") e conferir com o `especialista-agro`.
- Se algum **trecho de código** for copiado, guardar com o cabeçalho de copyright original e a licença MIT num arquivo `THIRD_PARTY_NOTICES.md`.
- Abrir uma issue amigável na `agrobr` contando do projeto, para colaborar em vez de competir.

---

## 7. Custos e limites dos planos grátis

Valores das páginas oficiais em 2026-12-02.

| Serviço | Limite grátis relevante | Nosso uso estimado | O que acontece se estourar |
|---|---|---|---|
| **GitHub Actions** (repo público) | Runners padrão **grátis sem limite de minutos**; job até 6 h; runner com 4 CPU / 16 GB RAM / 14 GB disco; cache 10 GB por repo | 1 checagem diária (1 min) + processamento semanal (cerca de 20–40 min, quase tudo download) | Job de mais de 6 h é cortado (dividir por safra). **Agendamentos são desligados após 60 dias sem atividade no repositório**: ver seção 15 |
| **GitHub Releases** | Arquivo < 2 GiB; até 1.000 arquivos por release; **sem limite total nem de banda** | cerca de 50–100 MB por release (Parquet de todas as safras + CSV compactado) | — (limite por arquivo: dividir por safra, que já é o plano) |
| **Cloudflare Workers** (Free) | **100 mil requisições/dia** (zera 00h UTC); 10 ms de CPU por requisição; 128 MB de memória; 50 subrequisições; 5 cron triggers | Começo: centenas a poucos milhares/dia | **Erro 1027** até 00h UTC (21h de Brasília). Ver mitigação abaixo. Plano pago: US$ 5/mês com 10 milhões/mês |
| **Workers Static Assets** (docs) | Requisições de arquivos estáticos **não contam** no limite acima **[a confirmar]** | Página de docs, OpenAPI, exemplos | — |
| **Cloudflare R2** (Free) | 10 GB-mês; 1 milhão de escritas (Classe A)/mês; 10 milhões de leituras (Classe B)/mês; **saída grátis** | cerca de 1–3 GB (fatias de 3 versões + estado); 6–60 mil escritas por build; leituras ≤ requisições da API (≤ 3 milhões/mês, travado pelo limite do Worker) | Cobrança por uso (precisa de cartão cadastrado para ativar o R2 **[a confirmar]**); mitigação: alarme de uso a 70% |
| **Workers Analytics Engine** | 100 mil pontos gravados/dia; 10 mil consultas/dia | 1 ponto por requisição | Pontos excedentes são descartados **[a confirmar]**; não afeta a API |
| **Hugging Face** (opcional) | Armazenamento público "best-effort" (sem número fixo); arquivos < 200 GB recomendados | cerca de 1 GB por ano | Pedem uso responsável; sem impacto na API |
| **Domínio** (opcional) | — | registro.br `.com.br` cerca de R$ 40/ano | — |

**Custo total do MVP: R$ 0/mês** (ou cerca de R$ 40/ano com domínio próprio).

**Se o Worker passar de 100 mil requisições/dia:**
1. O cliente recebe erro claro; a documentação já orienta quem precisa de volume a usar os **arquivos Parquet** (que não passam pelo Worker).
2. Cache agressivo (seção 9) reduz requisições que chegam a gerar leitura.
3. Se for uso legítimo e constante, é sinal de sucesso: o plano pago (US$ 5/mês) resolve, e dá para buscar patrocínio (GitHub Sponsors, Open Collective).

---

## 8. API v1

Base: `https://<host>/v1` (host = `zarc-brasil.<conta>.workers.dev` ou domínio próprio). Todas as respostas são JSON UTF-8, com o bloco `fonte` e o `aviso` legal. Datas em ISO (`AAAA-MM-DD`). Safra na URL com hífen: `2026-2027`.

**Bloco comum em toda resposta de dados:**

```json
"fonte": {
  "dados": "MAPA – Tábua de Risco do ZARC (dados.agricultura.gov.br), CC-BY",
  "versao": "2026-2027@2026-11-27.3f9a1c2e",
  "coletado_em": "2026-11-30T09:12:44Z",
  "url_recurso": "https://dados.agricultura.gov.br/dataset/..."
},
"aviso": "Informação pública com a fonte indicada. A base legal é a portaria publicada no DOU. Não substitui o responsável técnico."
```

### 8.1 Lista de endpoints

| Método e rota | Para quê |
|---|---|
| `GET /v1/status` | Saúde: última coleta, última mudança, versões no ar |
| `GET /v1/safras` | Safras disponíveis e versão atual de cada uma |
| `GET /v1/culturas?safra=` | Culturas (ID estável do projeto) e nomes originais por safra |
| `GET /v1/dicionarios` · `GET /v1/dicionarios/{nome}` | `solos`, `ciclos`, `climas`, `manejos`, `niveis-manejo`, `decendios`, `riscos`, com `certeza` (`oficial`/`inferido`) |
| `GET /v1/municipios?uf=&q=` · `GET /v1/municipios/{ibge}` | Busca de município (nome IBGE, grafias do ZARC) |
| `GET /v1/zarc` | **Consulta principal**: tábua de risco por município × cultura × safra |
| `GET /v1/zarc/checagem` | **"Esta data de plantio está dentro do ZARC?"** |
| `GET /v1/versoes?safra=` · `GET /v1/versoes/{versao_id}` | Versões de publicação (hash, data, nº de linhas, resumo) |
| `GET /v1/versoes/{versao_id}/diferencas?cultura=&uf=&municipio=` | O que mudou em relação à versão anterior |
| `GET /v1/novidades?desde=&tipo=` · `GET /v1/novidades.atom` | Feed de novidades (JSON e Atom/RSS) |
| `GET /v1/regras?uf=&cultura=&safra=&tipo=` · `GET /v1/regras/{id}` | Vazio sanitário, calendário de semeadura etc. |
| `GET /v1/municipios/{ibge}/regras?data=` | O que vale neste município nesta data |
| `GET /v1/downloads` | Catálogo de arquivos (Parquet/NDJSON) com links, tamanho e sha256 |
| `GET /openapi.json` · `GET /docs` | Contrato e documentação interativa |
| `POST /mcp` | Servidor MCP (seção 9) |

### 8.2 Exemplos

**Consulta principal**

```
GET /v1/zarc?municipio=4113700&cultura=soja&safra=2025-2026&solo=AD3&ciclo=21
```

Parâmetros: `municipio` (IBGE, obrigatório), `cultura` (obrigatório), `safra` (padrão: a mais recente com dados para a cultura), `solo` (`T1`–`T3` ou `AD1`–`AD6`), `ciclo` (código), `manejo` (`sequeiro`/`irrigado`), `nm` (`NM1`–`NM4`), `clima`, `risco_max` (20/30/40, padrão 40). Filtros ausentes = todas as combinações.

```json
{
  "municipio": {"ibge": 4113700, "nome": "Londrina", "uf": "PR"},
  "cultura": {"id": "soja", "nome_original": "Soja", "cod_cultura": "12016720000011"},
  "safra": "2025-2026",
  "resultados": [
    {
      "ciclo": {"codigo": 21, "rotulo": "Grupo II", "certeza": "inferido"},
      "solo": {"sistema": "AD", "classe": 3, "rotulo": "AD3", "codigo_original": 13},
      "manejo": "sequeiro",
      "nivel_manejo": "NM2",
      "clima": null,
      "riscos": [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,20,20,20,20,20,30,40,0,0,0],
      "janelas": [
        {"risco": 20, "de_decendio": 27, "ate_decendio": 31, "inicio": "09-21", "fim": "11-10"},
        {"risco": 30, "de_decendio": 32, "ate_decendio": 32, "inicio": "11-11", "fim": "11-20"},
        {"risco": 40, "de_decendio": 33, "ate_decendio": 33, "inicio": "11-21", "fim": "11-30"}
      ],
      "portaria": {"texto_original": "Port.205_de_30-06-2025", "numero": 205, "data_tabua": "2025-06-30", "data_publicacao": null}
    }
  ],
  "fonte": {"...": "..."},
  "aviso": "..."
}
```

(Valores ilustrativos.) `riscos` usa `null` para célula vazia na fonte e `0` para "semeadura não indicada".

**Checagem de data**

```
GET /v1/zarc/checagem?municipio=4113700&cultura=soja&safra=2025-2026&data=2025-10-15&solo=AD3&ciclo=21
```

```json
{
  "data": "2025-10-15",
  "decendio": 29,
  "resultado": "dentro",
  "risco": 20,
  "combinacoes_avaliadas": 1,
  "detalhe": [
    {"ciclo": 21, "solo": "AD3", "manejo": "sequeiro", "nivel_manejo": "NM2", "risco": 20, "dentro": true,
     "portaria": {"texto_original": "Port.205_de_30-06-2025", "numero": 205}}
  ],
  "fonte": {"...": "..."},
  "aviso": "..."
}
```

Valores de `resultado`: `dentro` (risco 20/30/40 ≤ `risco_max`), `fora` (0 ou acima de `risco_max`), `sem_dado` (célula vazia, combinação inexistente) e `depende` (sem filtro de solo/ciclo e as combinações discordam; aí `detalhe` lista todas).

> **Ponto a validar com o `especialista-agro` antes da etapa 9:** como ligar uma data a um ano-safra. O decêndio é só "dia/mês". Para soja 2025/26, outubro é 2025 e janeiro é 2026, mas a regra exata (onde "vira" o ano em cada cultura) precisa de fonte. Até lá, a checagem **exige `safra` explícita** e não tenta adivinhar.

**Diferenças entre versões**

```
GET /v1/versoes/2026-2027@2026-11-27.3f9a1c2e/diferencas?cultura=milho-1a-safra&uf=PR
```

```json
{
  "versao": "2026-2027@2026-11-27.3f9a1c2e",
  "versao_anterior": "2026-2027@2026-11-20.a71b04de",
  "resumo": {"linhas_novas": 1320, "linhas_removidas": 0, "linhas_alteradas": 18},
  "por_portaria": [{"portaria": "Port.413_de_16-11-2026", "uf": "PR", "cultura": "milho-1a-safra", "novas": 1320}],
  "alteracoes": [
    {"municipio": 4106902, "ciclo": 22, "solo": "AD2", "decendios_mudados": [{"decendio": 30, "antes": 30, "depois": 20}]}
  ],
  "pagina": {"proxima": "?cursor=..."}
}
```

**Regras de um município numa data**

```
GET /v1/municipios/4113700/regras?data=2026-07-15
```

```json
{
  "municipio": {"ibge": 4113700, "nome": "Londrina", "uf": "PR"},
  "data": "2026-07-15",
  "regras": [
    {"id": "soja-vazio-PR-II-2026-2027", "tipo_regra": "vazio_sanitario", "cultura": "soja",
     "inicio": "2026-06-02", "fim": "2026-08-31", "em_vigor_na_data": true,
     "norma": {"tipo": "Portaria", "numero": "1.579", "orgao": "SDA/MAPA", "data_publicacao": "2026-04-10"},
     "link_oficial": "https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654"}
  ]
}
```

### 8.3 Erros

Formato único (RFC 9457 "problem details"):

```json
{"type": "https://<host>/docs/erros#parametro-invalido", "title": "Parâmetro inválido",
 "status": 400, "detail": "solo deve ser T1–T3 ou AD1–AD6", "parametro": "solo"}
```

Códigos: 400 (parâmetro), 404 (município/cultura/safra sem dado), 429 (limite de uso, com `Retry-After`), 503 (fonte em manutenção / cota diária).

### 8.4 Exemplos copiáveis (vão para a documentação)

```bash
curl "https://<host>/v1/zarc/checagem?municipio=4113700&cultura=soja&safra=2025-2026&data=2025-10-15&solo=AD3&ciclo=21"
```

```js
const r = await fetch("https://<host>/v1/zarc?municipio=4113700&cultura=soja&safra=2025-2026");
const dados = await r.json();
```

```python
import requests
r = requests.get("https://<host>/v1/zarc", params={"municipio": 4113700, "cultura": "soja", "safra": "2025-2026"})
r.raise_for_status(); dados = r.json()
```

```python
# Volume grande: use o Parquet, sem passar pela API
import duckdb
duckdb.sql("SELECT * FROM 'https://<url-do-release>/zarc-2025-2026.parquet' WHERE uf = 'PR' AND cultura_id = 'soja'")
```

Os exemplos são **testados no CI** contra a API de homologação, para nunca ficarem quebrados.

---

## 9. Servidor MCP

Endpoint remoto: `https://<host>/mcp` (Streamable HTTP, sem estado, sem login). Mesmo limite de uso da API. As ferramentas chamam **as mesmas funções** da API (uma lógica só).

| Ferramenta | Entrada | Saída (resumo em texto + JSON) |
|---|---|---|
| `buscar_municipio` | `nome`, `uf?` | Lista de municípios com código IBGE (resolve "Londrina" → 4113700) |
| `listar_culturas` | `safra?` | Culturas disponíveis com ID |
| `consultar_zarc` | `municipio`, `cultura`, `safra?`, `solo?`, `ciclo?`, `manejo?`, `nm?` | Janelas de plantio por risco, com portaria |
| `checar_data_plantio` | `municipio`, `cultura`, `data`, `safra`, `solo?`, `ciclo?` | dentro/fora/depende + risco + portaria + aviso |
| `regras_do_municipio` | `municipio`, `data?`, `cultura?` | Vazio sanitário, calendário, prazos vigentes |
| `novidades` | `desde?`, `uf?`, `cultura?` | O que mudou (novas portarias, alterações) |
| `explicar_codigo` | `dimensao` (`solo`/`ciclo`/...), `codigo` | Significado + grau de certeza + fonte |

Regras para as respostas do MCP:
- Sempre incluir a **portaria** e o **aviso** (a IA tende a apresentar como verdade absoluta).
- Quando faltar solo ou ciclo, devolver as opções em vez de escolher uma, para o assistente perguntar ao usuário.
- Descrição de cada ferramenta em português, com exemplo, para o modelo de IA usar bem.

Exemplo de conversa: "posso plantar soja em Londrina dia 15/10?" → `buscar_municipio("Londrina","PR")` → `checar_data_plantio(4113700,"soja","2025-10-15","2025-2026")` → resposta "depende do solo e do grupo: em AD3 Grupo II, risco 20% (dentro); em AD1 Grupo I, fora. Fonte: Portaria 205/2025."

---

## 10. Arquivos para baixar

| Arquivo | Conteúdo | Formato | Onde |
|---|---|---|---|
| `zarc-{safra}.parquet` | Tábua normalizada da safra, **todas as culturas**, versão atual (cada Release leva só as tábuas que mudaram; a versão atual de cada uma está em `versoes.json`) | Parquet zstd (cerca de 1–15 MB) | Release `dados-AAAA-MM-DD` + atalho estável `/v1/downloads/{safra}.parquet` (redireciona) |
| `zarc-{safra}.ndjson.gz` | O mesmo em JSON Lines (uma linha por registro, decêndios como lista) | NDJSON gzip | Release |
| `zarc-historico-{tabua}.parquet` | Todas as versões da tábua em formato "válido de/até" (ver modelo §3.5) | Parquet | Release (com cada versão nova da tábua) |
| `zarc-diferencas-{versao}.parquet` | Diferenças por chave natural de uma versão para a anterior (ver modelo §4.1) | Parquet | Release |
| `dicionarios.zip` | Culturas, códigos, municípios, decêndios (CSV + JSON) | ZIP | Release |
| `regras-{safra}.json` | Regras publicadas | JSON | Release + API |
| `fonte-original-{tabua}.csv.zst` | O CSV **exatamente como baixado**, para auditoria (Release não aceita pastas) | zstd | Release (só quando o hash muda) |
| `versoes.json` | Catálogo de todas as versões de todas as tábuas, com o link do Release de cada arquivo | JSON | Release |
| `SHA256SUMS` | Hash de todos os arquivos | texto | Release |

- **Por que Parquet:** 223 MB de CSV viram 12 MB; colunas tipadas; DuckDB, pandas, Polars e R leem direto pela URL.
- **Licença dos dados:** CC-BY 4.0 com atribuição ao MAPA (exigência da fonte) e aviso de que o zarc-brasil normalizou os dados. Vai num `LICENSE-DADOS.md` dentro de cada Release.
- **JSON "por safra" completo não é recomendado**: mesmo só soja + milho deu 176 MB em JSON comum. Por isso NDJSON compactado e decêndios em lista.

---

## 11. Cache, limite de uso e versionamento

### 11.1 Cache
- As fatias no R2 têm nome com a versão (`zarc/{safra}/{versao_id}/{ibge}.json`): **nunca mudam**. Podem ser guardadas em cache "para sempre".
- O ponteiro `atual.json` é lido pelo Worker e guardado na memória por 60 s.
- Respostas da API: `Cache-Control: public, max-age=3600, stale-while-revalidate=86400` + `ETag` = versão. Respostas com `versao` explícita na URL: `max-age=31536000, immutable`.
- Cache na borda (Cache API) funciona com domínio próprio. Em `*.workers.dev` o efeito é limitado **[a confirmar]**; é um dos motivos para recomendar domínio.

### 11.2 Limite de uso (rate limit) e chave
**Recomendação: sem chave no MVP.**
- Limite por IP: **60 requisições/minuto** (binding de Rate Limiting da Cloudflare; aproximado e por região, o que é suficiente para conter abuso). O IP é usado só na memória do contador, **nunca gravado**.
- Cabeçalhos `RateLimit-Limit`/`RateLimit-Remaining`/`Retry-After`.
- Quem precisa de volume usa o Parquet.
- **Chave grátis opcional (fase 2, só se houver abuso ou pedidos):** login com GitHub (sem guardar e-mail), chave armazenada em hash, limite maior. Guardaria isso em D1 ou KV (volume pequeno). Isso evita dados pessoais e manutenção de cadastro no MVP.

| Opção | Prós | Contras |
|---|---|---|
| **Sem chave** (recomendada) | Zero atrito, zero dado pessoal, zero manutenção | Abuso só se contém por IP |
| Chave grátis obrigatória | Controle por usuário | Cadastro = dado pessoal (LGPD), tela de login, suporte; afasta usuários |
| Chave opcional | Melhor dos dois | Mais código; deixar para quando houver demanda |

### 11.3 Versionamento
- **Do contrato:** `/v1` estável. Adicionar campos é permitido; remover ou mudar significado só em `/v2`, com 6 meses de convivência. Mudanças anunciadas no feed (`tipo=api`).
- **Do software:** releases com SemVer gerados por Conventional Commits (ex.: `release-please`).
- **Dos dados:** versão de publicação por tábua (`{safra}@{data}.{hash8}`). A API aceita `versao=` opcional para consultar uma das versões ainda guardadas no R2 (as 3 últimas). Versões mais antigas: Parquet histórico.

---

## 12. Regras estaduais: fluxo com revisão humana

```mermaid
flowchart LR
  A["Gatilho<br/>(calendário de datas, monitor de página,<br/>aviso do Juan)"] --> B["Rascunho YAML<br/>(IA extrai do PDF,<br/>com trecho literal)"]
  B --> C["Pull Request<br/>rótulo regra-estadual"]
  C --> D["CI valida<br/>esquema, datas, ≥90 dias,<br/>sem sobreposição, IBGE ok,<br/>confere contra federal"]
  D --> E["Revisão humana<br/>confere com o PDF oficial<br/>checklist do PR"]
  E --> F["Merge na main"]
  F --> G["Actions publica<br/>regras.json + item no feed"]
```

- Arquivos em `dados/regras/{safra}/{uf}/{id}.yaml` (formato do `regras-estaduais.md`, detalhado no modelo de dados).
- O CI **recusa** publicar registro sem `link_oficial`, sem `revisado_por`/`revisado_em` ou com `confianca` diferente de `oficial_verificado`.
- **Detalhe importante:** no GitHub, o autor de um PR não pode aprovar o próprio PR. Duas saídas: (a) a IA/robô abre o PR e o Juan revisa e aprova; (b) o Juan abre e marca o checklist "conferi com o PDF oficial" no template do PR, e a proteção de branch exige o checklist marcado. Recomendo (a).
- Listas de municípios por região: o texto original fica no YAML; a conversão para IBGE é feita por um script com busca aproximada **e revisada à mão** (grafias como "PauD'Arco").

---

## 13. Segurança e LGPD

- **Sem dados pessoais:** não há cadastro, login nem cookies. Logs e métricas não guardam IP, User-Agent completo nem parâmetros com texto livre. Política de privacidade curta na documentação dizendo isso.
- **Segredos:** token da Cloudflare (deploy e escrita no R2) e, no futuro, credencial do INLABS, só em **GitHub Secrets**, com o menor escopo possível (token do R2 restrito ao bucket). Gitleaks no `pre-commit` e no CI.
- **Leitura pública, escrita fechada:** o Worker só tem permissão de **ler** o R2. Só o Actions escreve.
- **Entrada validada:** todos os parâmetros por esquema (zod); nada de montar caminho de arquivo com texto do usuário sem validar (`municipio` só 7 dígitos; `safra` só `AAAA-AAAA`), o que impede leitura de arquivos fora do lugar.
- **CORS** aberto para `GET` (é API pública), cabeçalhos de segurança (`X-Content-Type-Options`, `Content-Security-Policy` na página de docs).
- **Cadeia de suprimentos:** dependências travadas (`uv.lock`, `package-lock.json`), Dependabot, ações do GitHub fixadas por hash de commit.
- **Integridade dos dados:** sha256 de cada fonte e de cada arquivo publicado (`SHA256SUMS`).
- **Aviso legal** em toda resposta; sem marca/logo do MAPA ou da Embrapa.
- `bla harden` não se aplica ao MVP (não há app cliente); checklist de produção com gitleaks antes do lançamento.

---

## 14. Observabilidade

| O quê | Como | Custo |
|---|---|---|
| Saúde do pipeline | Resumo no Actions + **issue automática** em falha ou bloqueio de qualidade | grátis |
| "Dado velho" | `GET /v1/status` mostra `ultima_verificacao` e `ultima_mudanca`; um job diário abre issue se a última verificação tiver mais de 3 dias | grátis |
| Erros da API | Workers Logs (painel da Cloudflare; amostragem e retenção curta no plano grátis **[a confirmar]**) | grátis |
| Uso agregado | Analytics Engine: rota, código HTTP, tempo, país (sem IP) | grátis |
| Disponibilidade externa | Job do Actions a cada hora chama `/v1/status` e abre issue se falhar 3 vezes seguidas | grátis |
| Métrica de sucesso | Estrelas, forks, issues de terceiros, contagem agregada de requisições, downloads dos Releases | grátis |

---

## 15. Riscos

| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| **gov.br bloqueia IPs do GitHub Actions** (datacenter nos EUA) | média | alto | Testar na etapa 1. Plano B: runner auto-hospedado no PC do Juan (grátis; só precisa estar ligado na hora do job) |
| Agendamento do Actions **desligado após 60 dias** sem atividade no repo | alta (projeto parado) | alto | O próprio pipeline faz commit leve mensal (ex.: atualizar `estado/ultima-verificacao` num branch) ou usar ação de "keepalive"; alerta no `/v1/status` |
| MAPA muda formato/colunas do CSV | média | alto | Validação de estrutura bloqueia publicação; a API segue com a versão anterior |
| Códigos inferidos (ciclo, cultura) estarem errados | média | médio | Campo `certeza`; validação pelo `especialista-agro`; pedido do dicionário ao MAPA via Fala.BR |
| Mapeamento data → ano-safra errado na checagem | média | alto | `safra` obrigatória no MVP; validação agro antes de inferir |
| Usuário tratar a API como prova legal | média | médio | Aviso em toda resposta, portaria em cada registro, data da coleta |
| Erro de transcrição em regra estadual | média | alto | PR + validações + revisão humana + `link_oficial` obrigatório |
| Estourar 100 mil req/dia | baixa no início | médio | Cache, Parquet para volume, plano pago de US$ 5 |
| Mudança nos planos grátis (Cloudflare, GitHub) | baixa | médio | Arquitetura portável: são só arquivos estáticos + um Worker pequeno; Releases como cópia |
| Uma pessoa só (Juan indisponível) | média | médio | Tudo automático; falha nunca derruba a API (serve versão anterior); README de operação |
| Arquivo da fonte truncado/parcial | baixa | alto | Conferência de tamanho com ETag + queda de linhas > 5% bloqueia |
| Licença: esquecer atribuição CC-BY ou crédito da `agrobr` | baixa | médio | Atribuição no bloco `fonte`, no Release e no README; `THIRD_PARTY_NOTICES.md` |

---

## 16. Estrutura sugerida do repositório

```
pipeline/            Python (uv): ingestão, normalização, diff, publicação
api/                 Worker TypeScript (Hono): /v1, /mcp, docs estáticas
dados/curados/       culturas.csv, codigos.csv, equivalencias, metodologia
dados/regras/        regras estaduais em YAML (por safra/UF)
esquemas/            JSON Schema das regras e do contrato de fatias
docs/                documentação do projeto (este arquivo etc.)
.github/workflows/   ingestao.yml, regras.yml, api-deploy.yml, ci.yml, vigia.yml
```

Nada de dados grandes no Git. Localmente, downloads e caches ficam fora do repositório (diretório de dados do usuário), conforme o `CLAUDE.md`.

---

## 17. Decisões que dependem do Juan

1. **Stack** desta proposta (Actions + DuckDB → R2 + Releases → Worker Hono). Recomendo aprovar.
2. **Chave de API:** sem chave no MVP (recomendado) × chave grátis obrigatória.
3. **Domínio próprio** (cerca de R$ 40/ano) × `workers.dev` grátis. Recomendo domínio antes do lançamento público (cache melhor e endereço estável).
4. **Conta Cloudflare** (grátis; ativar o R2 pode pedir cartão **[a confirmar]**).
5. **Escopo do PO:** soja + milho em todas as safras na API; **todas as culturas nos arquivos Parquet** (custa quase nada a mais; recomendo); regras de soja nas 22 UFs + feijão federal.
6. **`agrobr`:** estudar + teste cruzado + crédito, sem dependência (recomendado).
7. **Espelho no Hugging Face:** sim/não (recomendo depois do lançamento).
8. **Revisão de regras:** robô abre PR e o Juan aprova (recomendado).
9. **Licença dos dados derivados:** CC-BY 4.0 (recomendado; o código segue MIT).

---

## 18. Plano do MVP em etapas

Cada etapa vira uma issue. Ordem pensada para ter algo útil cedo (dados para baixar já na etapa 7).

| # | Título da issue (Conventional Commits) | Critério de pronto |
|---|---|---|
| 1 | `chore(ingestao): testar download da tábua a partir do GitHub Actions` | Workflow manual baixa 2016/17 e 2025/26 do runner; registra tempo, UA aceito e se o IP foi aceito. Decisão: runner do GitHub ou auto-hospedado |
| 2 | `chore: estrutura do repositório, CI e licenças` | Pastas da seção 16; CI com lint, testes vazios, gitleaks, commitlint; `LICENSE` (MIT), `LICENSE-DADOS.md` (CC-BY 4.0), `THIRD_PARTY_NOTICES.md` |
| 3 | `feat(ingestao): descoberta via CKAN, download robusto e registro de fontes` | Acha os 12 recursos pelo nome; baixa com retry; confere tamanho pelo ETag; grava sha256 e estado; não rebaixa/reprocessa quando o hash é igual; testes com respostas gravadas |
| 4 | `feat(dicionarios): municípios IBGE, decêndios e códigos com grau de certeza` | Tabelas geradas e versionadas; 67 grafias divergentes mapeadas; `4300001/2` marcados; cada código com `certeza` e fonte; revisado pelo `especialista-agro` |
| 5 | `feat(dicionarios): tabela curada de culturas e equivalências entre safras` | Todas as culturas de todas as safras mapeadas para `cultura_id`; soja e milho conferidos pelo `especialista-agro`; crédito à `agrobr` onde aplicável |
| 6 | `feat(ingestao): normalização para Parquet com checagens de qualidade` | As 12 tábuas viram Parquet; chave natural única (ou duplicatas registradas); valores fora do esperado bloqueiam; teste cruzado com `agrobr` numa amostra bate 100% |
| 7 | `feat(publicacao): versões de publicação e arquivos para baixar no Releases` | `versoes.json`; Release com Parquet, NDJSON, CSV original compactado, `SHA256SUMS`, licença; Release só nasce quando algum hash muda |
| 8 | `feat(versionamento): diferenças entre versões e histórico válido de/até` | Diff por chave natural (novas/removidas/alteradas por decêndio); `zarc-historico.parquet`; testado com duas versões reais |
| 9 | `feat(publicacao): fatias por município no R2 com troca atômica de versão` | Fatias soja + milho de todas as safras no R2; `atual.json` só muda no fim; falha no meio não afeta o que está no ar; limpeza de versões antigas |
| 10 | `feat(api): esqueleto do Worker com status, safras, culturas, dicionários e municípios` | Deploy pelo Actions; `/openapi.json` gerado do código; `/docs` interativa; testes com vitest |
| 11 | `feat(api): consulta da tábua de risco com janelas` | `GET /v1/zarc` com todos os filtros; janelas calculadas; bloco `fonte` e `aviso`; < 50 ms medidos no Worker |
| 12 | `feat(api): checagem de data de plantio` | `GET /v1/zarc/checagem` com `dentro/fora/sem_dado/depende`; casos de teste validados pelo `especialista-agro` (incluindo virada de ano e NM) |
| 13 | `feat(api): versões, diferenças e feed de novidades` | `/v1/versoes`, `/diferencas` paginado, `/v1/novidades` e `.atom` válido em leitor de RSS |
| 14 | `feat(regras): transcrição automática com IA, validações e publicação` | JSON Schema; IA 1 transcreve com trecho literal, IA 2 revisa; validações (literal no texto oficial, ≥90/≥30 dias, sem sobreposição, IBGE, federal); tudo ok → merge automático; falha → PR para o Juan (ver seção 0) |
| 15 | `feat(regras): vazio e calendário da soja 2026/27 (22 UFs) e vazio federal do feijão` | Portaria SDA 1.579/2026 e 1.107/2024 em YAML, municípios das regiões convertidos para IBGE e revisados; `GET /v1/regras` e `/v1/municipios/{ibge}/regras?data=` no ar |
| 16 | `feat(mcp): servidor MCP remoto com as ferramentas do ZARC e das regras` | `/mcp` funciona no Claude Desktop e no MCP Inspector; 7 ferramentas; respostas com portaria e aviso |
| 17 | `feat(api): limite de uso, chave grátis opcional, cache, segurança e observabilidade` | Limite por IP 300/min + chave grátis opcional (login GitHub, cota própria, hash em KV) com 429 + `Retry-After`; alerta a 70% do teto diário; cabeçalhos de cache/ETag; métricas no Analytics Engine sem IP; vigia de disponibilidade; keepalive contra os 60 dias |
| 18 | `docs: guia de uso com exemplos em curl, JavaScript e Python` | Página de início rápido, downloads, MCP, aviso legal, privacidade e atribuição; exemplos testados no CI; checklist de lançamento (gitleaks, domínio) |

**Depois do MVP (não entra agora):** monitor do DOU via INLABS; regras estaduais complementares (GO, MT, RO, MA, SC); algodão; demais culturas na API (é só configuração, os dados já estão no Parquet); chave grátis opcional; camada "ZARC para validação"; cultivares (SISZARC).
