# Pesquisa de concorrentes e demanda — zarc-brasil

> Issue #3 · Pesquisa feita em 2026-12-02 pelo product-owner, com apoio do especialista-agro.
> Só fontes públicas: documentação, páginas oficiais, lojas de apps, notícias e repositórios/issues públicos do GitHub. Nada de descompilar apps, entrar em área logada ou violar termos de uso.
> Convenção: **[não confirmado]** = não consegui verificar numa fonte primária.

## Resumo executivo

1. **Os dados brutos do ZARC já são abertos e completos**: o MAPA publica a tábua de risco em CSV (CC-BY), uma tábua por safra de 2016/2017 até 2026/2027, mais perenes, com atualização semanal e com a portaria em cada linha. O problema não é acesso, é **usabilidade**: cada arquivo tem cerca de 250 MB, usa códigos sem dicionário fácil e as URLs mudam a cada publicação.
2. **Não existe API pública, gratuita e sem cadastro do ZARC.** A Agritec (Embrapa) é paga. O plano "grátis" é um **teste único de 1 mês ou 1.000 requisições**, e não 1.000 por mês como diz hoje a `visao.md`. Depois disso custa R$ 250/mês.
3. **O histórico por safra é pedido explicitamente por usuários** do app Plantio Certo, que só mostra a safra vigente. O Painel do MAPA tem filtro de safra, mas é uma tela, não uma API.
4. **Regras estaduais (vazio sanitário e calendário de semeadura) não têm nenhuma fonte estruturada.** Estão em portaria federal anual (SDA), em instruções normativas estaduais e em notícias. Ninguém entrega isso em formato de dados.
5. **Concorrente mais próximo no código aberto: a biblioteca Python `agrobr`** (MIT, cerca de 120 estrelas). Ela já baixa e normaliza a tábua ZARC, mas é uma biblioteca local (a primeira consulta leva cerca de 3 min), não uma API HTTP, e não cobre vazio sanitário.
6. Dezenas de projetos no GitHub (hackathons, TCCs, agtechs) **reimplementam o mesmo download e parse do CSV** ou deixam a janela ZARC "hardcoded". É um sinal claro de demanda por uma API pronta.
7. A **demanda regulatória cresceu**: desde a Res. CMN 5.229/2025, o custeio agrícola (inclusive parte do Pronaf) exige ZARC. Bancos e cooperativas precisam checar "esta data de plantio está dentro do ZARC da safra X?".

---

## 1. Embrapa Agritec / plataforma AgroAPI

**O que oferece** ([PDF oficial da Agritec](https://www.agroapi.cnptia.embrapa.br/portal/assets/docs/agritec.pdf)):
- Época de plantio por ZARC, por decêndio, com níveis de risco de 20/30/40% e "cerca de 45 culturas" (dado de 2020).
- Cultivares mais aptas para 12 culturas (lista do RNC/MAPA).
- Recomendação de adubação, previsão de produtividade e balanço hídrico para 5 culturas (arroz, feijão, milho, soja e trigo).
- Público declarado: produtores, cooperativas, ATER, bancos e seguradoras.

**Endpoints (observados em código público de terceiros; a documentação interativa exige login)** — [não confirmado na documentação oficial]:
- Base: `https://api.cnptia.embrapa.br/agritec/v2/`, com autenticação OAuth2 Bearer ([mcp-agro-brasil](https://github.com/DeHor-Labs/mcp-agro-brasil/blob/main/src/mcp_agro_brasil/providers/agroapi.py)).
- `GET /zoneamento?idCultura=&codigoIBGE=&risco=20|30|40|todos`, que devolve janelas com `risco`, `mesIni` e `mesFim` ([exemplo público](https://github.com/Igor-C-Lima/Hackathon_Amugos/blob/main/server/utils/coletores/zarc.ts)).
- `GET /culturas`, `GET /municipios?uf=`, `GET /cultivares?safra=&uf=&idCultura=`, `GET /obtentores`, `GET /produtividade?idCultura=&idCultivar=&codigoIBGE=&dataPlantio=&cad=...` ([esoja-api](https://github.com/cluster-8/esoja-api/blob/main/src/providers/agritec/agritec.service.ts)).
- **Histórico por safra no zoneamento:** os clientes públicos não passam `safra` no `/zoneamento`, o que sugere que só a safra vigente é servida [não confirmado]. Só o `/cultivares` aceita `safra`.
- **Solo e ciclo no zoneamento:** nenhum dos clientes observados passa esses parâmetros [não confirmado].

**Cadastro**: conta na "Loja de APIs", criação de aplicação, consumer key/secret e token de 60 min por padrão ([AgroAPI — primeiros passos](https://www.agroapi.cnptia.embrapa.br/portal/assets/docs/agroapi-primeiros-passos.pdf)). A contratação paga é feita via Faped ([Convergência Digital](https://convergenciadigital.com.br/telecom/embrapa-abre-plataforma-de-apis-para-solues-tecnolgicas-no-campo/)).

**Preço** ([PDF Agritec, seção Precificação](https://www.agroapi.cnptia.embrapa.br/portal/assets/docs/agritec.pdf)):

| Plano | Limite | Valor |
|---|---|---|
| Gratuito1KPorMes | **1 mês ou 1.000 requisições, o que vier primeiro; depois disso o acesso é cortado** | grátis (teste) |
| Pago | 10 mil req./mês | R$ 250,00/mês + R$ 1,50 a cada 100 req. extras |

Uma notícia antiga fala em 20 mil req. por R$ 250 e em teste de 90 dias/3.000 req. ([Convergência Digital](https://convergenciadigital.com.br/telecom/embrapa-abre-plataforma-de-apis-para-solues-tecnolgicas-no-campo/)). Vale a tabela do PDF atual.

**Regras estaduais (vazio sanitário/calendário)**: não aparecem na documentação. **Feed de novidades**: não aparece. **Frequência de atualização**: não informada [não confirmado].

**Pontos fortes**: fonte oficial (Embrapa, que faz os estudos do ZARC); junta ZARC com cultivares e produtividade; o próprio app Plantio Certo usa a Agritec ([Cultivar, 2021](https://revistacultivar.com.br/noticias/aplicativo-zarc-plantio-certo-ajuda-produtor-a-saber-qual-a-melhor-epoca-do-ano-para-plantar)).

**Lacunas**: não é gratuita de forma contínua; exige cadastro e token; não tem histórico do zoneamento (provável); não tem regras estaduais nem diff entre safras; a documentação interativa fica atrás de login.

## 2. App "Zarc – Plantio Certo" (Embrapa/MAPA)

**O que oferece**: datas de plantio para 43 culturas por município, tipo de solo e ciclo; acompanhamento de chuva e clima na safra; na versão 23.0 (05/09/2025), nova navegação, perfil climático de todos os municípios, precipitação em tempo real e **link para a portaria oficial** ([App Store](https://apps.apple.com/br/app/plantio-certo/id1518252333)). Lançado em 2019 pela SPA/MAPA e desenvolvido pela Embrapa; em 2021 tinha mais de 15 mil usuários ativos e consumia a API Agritec ([Cultivar](https://revistacultivar.com.br/noticias/aplicativo-zarc-plantio-certo-ajuda-produtor-a-saber-qual-a-melhor-epoca-do-ano-para-plantar)).

**Preço**: grátis ([App Store](https://apps.apple.com/br/app/plantio-certo/id1518252333)). No Android, uma matéria da Forbes de 2021 cita R$ 9,99 [não confirmado; fontes da Embrapa dizem grátis] ([Forbes Agro](https://forbes.com.br/forbes-agro/2021/09/8-aplicativos-do-agro-para-facilitar-o-gerenciamento-do-negocio/)).

**Notas e avaliações**:
- App Store: 4,4/5 com só 14 avaliações ([App Store](https://apps.apple.com/br/app/plantio-certo/id1518252333)).
- Google Play (`embrapa.br.zonamento`): a página não carregou para leitura automática; um agregador cita mais de 100 mil instalações [não confirmado] ([listagem Google Play](https://play.google.com/store/apps/details?id=embrapa.br.zonamento)).

**O que os usuários reclamam e pedem** (App Store, avaliações públicas):
- "Poderiam permitir a opção de selecionar ano safra anterior" (30/09/2024) → **histórico por safra**.
- Quer dados históricos; hoje precisa consultar as portarias do MAPA (18/03/2025) → **histórico + vínculo com a portaria**.
- Zoneamentos publicados em fevereiro de 2024 ainda não estavam no app (04/06/2024) → **atraso de atualização / feed de novidades**.
- Depois da atualização, não dá mais para escolher município e depois cultura (23/11/2025) → **fragilidade do app**.

**Lacunas**: não tem API, não tem histórico, não tem regras estaduais, não exporta dados para integração.

## 3. Painel de Indicação de Riscos do ZARC (MAPA)

**O que oferece** ([Manual do novo Painel v1.0](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdeInstruesdonovoPaineldoZarc.pdf)):
- Menu **Zarc Oficial** (publicado no DOU) e menu **Zarc Para Validação** (estudos ainda não oficiais, como o "Zarc – 6 solos" das classes AD).
- Filtros: Safra, Cultura, Grupo, Solo, UF, Município, Mesorregião e Microrregião. Safra, cultura, grupo, solo e UF são obrigatórios e aceitam um item só.
- Mapa com o menor risco do município nos 36 decêndios, tábua de risco por decêndio e aba "Dados" com tabela e **exportação**.
- Nova interface divulgada em fevereiro de 2026 ([Cultivar, 06/02/2026](https://revistacultivar.com.br/noticias/painel-do-zarc-ganha-nova-interface-e-agiliza-consulta-ao-risco-climatico); [Canal Rural](https://www.canalrural.com.br/agricultura/novo-painel-do-zarc-moderniza-consulta-as-janelas-de-plantio/)).
- Acesso: o MAPA diz que **não precisa de login** ([página do Painel](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/painel-de-indicacao-de-riscos-1)). Um blog da TOTVS diz o contrário ([TOTVS](https://www.totvs.com/blog/gestao-agricola/zarc/)); vale a fonte oficial.
- O Manual do Gestor do ZARC diz que a Embrapa entrega os períodos de plantio ao Painel via API interna ([Manual do Gestor ZARC v1.1](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdoGestorZARCV1.1.pdf/@@download/file)).

**Pontos fortes**: oficial, grátis, com safras anteriores via filtro, mostra estudos em validação e exporta.
**Lacunas**: é uma interface humana, sem API documentada; consulta de um item por vez; não compara safras; não tem regras estaduais nem notificações.

## 4. Portal de dados abertos do MAPA (CKAN)

Consulta feita pela API CKAN pública ([package_search?q=zarc](https://dados.agricultura.gov.br/api/3/action/package_search?q=zarc)), com 2 conjuntos encontrados:

**a) "Zarc – Tábua de Risco"** ([package_show](https://dados.agricultura.gov.br/api/3/action/package_show?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico)):
- 12 recursos CSV: safras 2016/2017 a 2026/2027, mais "Perene, Olerícola e Sem Safra". Licença CC-BY, frequência **semanal**, mantido pela CGRA/SPA/MAPA. Recursos recriados em 24/11/2026 e modificados em 27/11/2026.
- Colunas observadas no CSV 2026/2027 (`;`, UTF-8 com BOM): `Nome_cultura; SafraIni; SafraFin; Cod_Cultura; Cod_Ciclo; Cod_Solo; geocodigo; UF; municipio; Cod_Clima; Nome_Clima; Cod_Outros_Manejos; Nome_Outros_Manejos; Produtividade; …; Portaria; dec1…dec36`. A coluna **Portaria** vem preenchida (ex.: `Port.413_de_16-11-2026`), o que permite rastrear a fonte linha a linha.
- Tamanho: o CSV da safra 2026/2027 tem **cerca de 260 MB** (`Content-Range` observado); a `agrobr` relata cerca de 224 MB por safra e 535 MB na tábua perene ([agrobr — fonte ZARC](https://github.com/bruno-portfolio/agrobr/blob/main/docs/sources/zarc.md)).
- Problemas práticos: os IDs dos recursos mudam a cada republicação (é preciso descobrir as URLs via CKAN); o portal devolve 403 para User-Agent de robô ([agrobr](https://github.com/bruno-portfolio/agrobr/blob/main/docs/sources/zarc.md)); o **dicionário de dados** (PDF) aparece em buscadores, mas não está entre os recursos atuais e o link não baixou [não confirmado] ([link antigo](https://dados.agricultura.gov.br/dataset/6d3d141c-885e-41a4-ab7f-dc8ff323b96f/resource/bebb0ebb-bc75-460c-b900-a7a1ebd87bee/download/dicionario-de-dados-tabua-de-risco-2026.pdf)).
- Os códigos de solo seguem dois esquemas: 1–3 (clássico) e 11–16 (AD1–AD6) ([agrobr](https://github.com/bruno-portfolio/agrobr/blob/main/docs/api/zarc.md)).

**b) "Zarc – Cultivares" (SISZARC)** ([package_show](https://dados.agricultura.gov.br/api/3/action/package_show?id=siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico)):
- 1 recurso `siszarc_cronograma.csv.gz` (CC-BY, semanal). As notas trazem **"EM MANUTENÇÃO"**. São as cultivares indicadas por safra, cultura, obtentor, UF, grupo e região de adaptação (trigo e soja).

**Lacunas**: não tem API de consulta (só download de arquivo inteiro), não tem diff entre safras, não tem feed, não tem regras estaduais, e o dicionário está ausente.

## 5. Outras soluções que entregam ZARC ou calendário

| Solução | O que é | Público | Preço | Lacuna para nós | Fonte |
|---|---|---|---|---|---|
| **agrobr** (Python, MIT) | Biblioteca com mais de 41 fontes do agro; módulo `zarc.zoneamento(produto, uf, municipio, safra, solo, ciclo)` com todas as safras, coluna da portaria e cache DuckDB local | Devs e analistas de dados em Python | Grátis | Não é API HTTP; a primeira consulta leva cerca de 3 min e baixa o arquivo inteiro; não tem vazio sanitário nem feed | [GitHub](https://github.com/bruno-portfolio/agrobr), [docs ZARC](https://github.com/bruno-portfolio/agrobr/blob/main/docs/api/zarc.md) |
| **mcp-agro-brasil** (MIT) | Servidor MCP; o ZARC vem **via Agritec** (exige credenciais pagas); o "calendário de safra" é curado da CONAB | Usuários de IA/LLM | Grátis (mais o custo da Agritec) | Depende da Agritec; não tem histórico nem regras estaduais | [GitHub](https://github.com/DeHor-Labs/mcp-agro-brasil) |
| **EarthDaily Agro – ZARC** | Analytics que detecta a data de semeadura por satélite e diz se está "dentro ou fora do período legal" do ZARC; 7 culturas | Bancos, seguradoras, tradings | Sob consulta [não confirmado] | Fechado e pago; sem regras estaduais | [docs EarthDaily](https://docs.earthdaily.com/agro/library/ZARC/) |
| **Serasa Experian (Crop Monitor / Agro Report)** | Monitoramento geoespacial que ajuda a verificar aderência ao ZARC no crédito | Bancos e crédito rural | Pago [não confirmado] | Fechado; não há API ZARC pública documentada | [Serasa](https://www.serasaexperian.com.br/conteudos/zarc-zoneamento-agricola-risco-climatico/) |
| **SOMABRASIL / Agritempo** (Embrapa) | Visualizadores web com camada ZARC por município | Técnicos | Grátis | Interface humana, sem API documentada | [manual SOMABRASIL](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/publicacoes-seguro-rural/manual-de-acesso-somabrasil.pdf/@@download/file), [manual Agritempo](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/publicacoes-seguro-rural/manual-de-acesso-agritempo.pdf/@@download/file) |
| **CONAB – Calendário de Plantio e Colheita** | PDF com meses de plantio e colheita por região/UF | Analistas | Grátis | PDF, não é ZARC, sem município, edições esparsas (2020, 2022) | [CONAB](https://antigo.conab.gov.br/outras-publicacoes/item/download/36427_9534db174ba2bcddb8bad4be22818839) |
| **Agências estaduais (ADAPAR, Agrodefesa, IDARON…)** | Notícias, portarias e INs com as datas de vazio e semeadura; cadastro de produtores | Produtor, fiscal | Grátis | Texto e PDF, um formato por UF, sem dados estruturados | [ADAPAR](https://www.adapar.pr.gov.br/Noticia/Adapar-orienta-produtores-sobre-o-Vazio-Sanitario-e-Calendario-de-Semeadura-da-Soja-para), [Agrodefesa](https://goias.gov.br/agrodefesa/programa-de-soja/), [Rondônia IN 4/2026](https://rondonia.ro.gov.br/wp-content/uploads/2026/06/SEI_71685192_Instrucao_Normativa_4.pdf) |
| **Blogs de agtech (Aegro, TOTVS)** | Guias em texto sobre ZARC e vazio sanitário | Produtor | Grátis | Conteúdo editorial, não são dados | [Aegro](https://aegro.com.br/blog/vazio-sanitario-soja-2026-27-checklist/), [TOTVS](https://www.totvs.com/blog/gestao-agricola/zarc/) |

**Vazio sanitário e calendário de semeadura — fonte oficial**: a Portaria SDA/MAPA nº 1.579/2026 fixa os períodos da safra 2026/27 para todas as UFs, dentro do Programa Nacional de Controle da Ferrugem-Asiática (Portaria MAPA 306/2021; a SDA 1.124/2024 manda publicar os períodos todo ano). A Bahia passou a ter 4 regiões e o Paraná tem 3 ([Cultivar, 10/04/2026](https://revistacultivar.com.br/noticias/ministerio-da-agricultura-define-vazio-sanitario-da-soja-2026-27); [Portaria SDA 1.124/2024](https://www.adapar.pr.gov.br/sites/adapar/files/documento/2024-07/portaria_n_1.124_de_25_junho_2024.pdf)). As datas de assinatura e de publicação da 1.579 divergem entre as fontes (09/04 × 29/05) [não confirmado — conferir no DOU]. As portarias do ZARC de soja citam essa norma da SDA ([ex.: Portaria ZARC soja PI](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/piaui/PORTN204SOJAPI.pdf)). **Não achei nenhum conjunto de dados nem API com essas datas.** Há também exceções autorizadas publicadas em PDF ([MAPA – excepcionalidades](https://www.gov.br/agricultura/pt-br/assuntos/sanidade-animal-e-vegetal/sanidade-vegetal/arquivos-prevencao/EXCEPCIONALIDADES5.pdf)).

---

## 6. Tabela comparativa

Legenda: ✅ sim · ⚠️ parcial · ❌ não · ? não confirmado

| Funcionalidade | Agritec | Plantio Certo | Painel MAPA | CKAN MAPA | agrobr | mcp-agro-brasil | EarthDaily / Serasa | **zarc-brasil (proposto)** |
|---|---|---|---|---|---|---|---|---|
| API HTTP para máquinas | ✅ | ❌ | ❌ | ⚠️ (só arquivo inteiro) | ❌ (lib Python) | ⚠️ (MCP) | ✅ (fechado) | ✅ |
| Grátis contínuo | ❌ (teste de 1 mês) | ✅ | ✅ | ✅ | ✅ | ⚠️ | ❌ | ✅ |
| Sem cadastro/token | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ (p/ ZARC) | ❌ | ✅ (leitura estática) |
| Consulta por município/cultura/solo/ciclo | ⚠️ (solo/ciclo ?) | ✅ | ✅ | ❌ | ✅ | ⚠️ | ⚠️ | ✅ |
| Classes AD1–AD6 + tipos 1–3 | ? | ? | ✅ | ✅ | ✅ | ? | ? | ✅ |
| Histórico por safra (2016→) | ❌ ? | ❌ | ⚠️ (filtro, tela) | ✅ (arquivos) | ✅ | ❌ | ? | ✅ |
| Diff "o que mudou" entre safras/portarias | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Portaria vinculada a cada registro | ? | ⚠️ (link) | ? | ✅ | ✅ | ? | ? | ✅ |
| Vazio sanitário / calendário de semeadura | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Feed de novidades (RSS/JSON) | ❌ | ❌ | ❌ | ❌ | ❌ | ⚠️ (notícias RSS) | ❌ | ✅ |
| "Data X está dentro do ZARC?" (checagem) | ⚠️ | ⚠️ | ⚠️ | ❌ | ⚠️ | ❌ | ✅ | ✅ |
| Código aberto | ❌ | ❌ | ❌ | n/a | ✅ | ✅ | ❌ | ✅ |
| Cultivares indicadas | ✅ | ✅ | ? | ⚠️ (em manutenção) | ✅ | ✅ | ❌ | Could |
| Clima/produtividade | ✅ | ✅ | ❌ | ❌ | ⚠️ | ⚠️ | ✅ | Won't (fora de escopo) |

---

## 7. O que os usuários querem e ninguém entrega (MoSCoW)

Evidências de demanda:
- Pedidos de **safra anterior e histórico** no Plantio Certo ([App Store](https://apps.apple.com/br/app/plantio-certo/id1518252333)).
- Reclamação de **zoneamento novo que demorou a aparecer** (mesma fonte).
- Mais de 15 repositórios públicos que baixam e parseiam a tábua por conta própria ([busca de código no GitHub por "tabua-de-risco"](https://github.com/search?q=tabua-de-risco&type=code)) ou deixam a janela ZARC **hardcoded** ([issue pública](https://github.com/ValkorProjects/nasa-field-shift/issues/27)).
- Exigência do ZARC no custeio desde a Res. CMN 5.229/2025 ([Voto CMN 35/2025](https://normativos.bcb.gov.br/Votos/CMN/202535/Voto_do_CMN_35_2025.pdf); [Res. 5.229](https://www.normasbrasil.com.br/norma/resolucao-5229-2025_480371.html)).
- Migração dos solos para AD1–AD6, que confunde quem compara safras ([Nota de esclarecimento 2023](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file); [Nota Técnica 21/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf)).
- Não achei discussões sobre ZARC no Reddit nem em fóruns de devs; a demanda aparece em lojas de app, GitHub e normas, não em fóruns.

| Prioridade | Oportunidade | Público principal | Por quê |
|---|---|---|---|
| **Must** | API REST gratuita e sem cadastro para leitura: `municipio × cultura × safra × solo × ciclo → 36 decêndios` com risco | dev agtech, cooperativa | Ninguém oferece; a Agritec é paga e o CKAN só tem arquivo de 250 MB |
| **Must** | Histórico de todas as safras (2016/17 →) com a **portaria em cada registro** | agrônomo, banco, produtor | Pedido explícito de usuários; o dado existe e é aberto |
| **Must** | Endpoint de **checagem**: "plantio em DD/MM/AAAA no município X, cultura Y, solo Z, ciclo W → dentro/fora, risco, portaria" | banco/crédito rural, cooperativa | É a decisão real pela Res. CMN 5.229/2025; hoje só há solução paga (EarthDaily/Serasa) |
| **Must** | Dicionários abertos (códigos de cultura, ciclo, solo 1–3 e 11–16 AD, clima, manejo) | dev | O dicionário oficial sumiu do portal; é a maior barreira de entrada |
| **Should** | **Diff entre versões e safras** ("o que mudou neste município/cultura") + **feed** RSS/JSON de novidades | cooperativa, agrônomo, dev | Nenhum concorrente tem; resolve o "zoneamento novo não apareceu" |
| **Should** | Vazio sanitário + calendário de semeadura da **soja** (todas as UFs, pela portaria SDA anual), com regiões (PR 3, BA 4) | produtor, revenda, cooperativa | Não existe em formato de dados; uma norma federal cobre o país, então é viável para uma pessoa só |
| **Should** | Dumps estáticos por UF/cultura (JSON/Parquet) com o mesmo contrato da API | dev, cientista de dados | Barato de servir; atende quem hoje reimplementa o parse |
| **Could** | Cultivares indicadas (SISZARC) | agrônomo | Dado em manutenção na fonte; é bom ter, mas é instável |
| **Could** | Vazio e calendário de outras culturas (algodão, feijão) e normas estaduais complementares | produtor | Fontes muito fragmentadas por UF; exige revisão humana |
| **Could** | Camada "Zarc para validação" (estudos em consulta) separada do oficial | agrônomo, pesquisador | Útil, mas risco de confundir com regra vigente |
| **Won't (agora)** | Clima, produtividade, recomendação de adubação, satélite | — | Fora da missão; a Agritec e as agtechs já cobrem |
| **Won't** | Recomendação agronômica individual | — | O projeto informa regra pública, não substitui o responsável técnico |

---

## 8. Riscos

**Jurídicos**
- **CC-BY exige atribuição**: citar "MAPA – dados.agricultura.gov.br" e a portaria em toda resposta e na documentação. Risco baixo se for feito.
- **Parecer oficial**: alguém pode usar a API como prova perante banco ou Proagro. Mitigação: aviso claro de que "a fonte legal é a portaria publicada no DOU", com link da portaria em cada registro e data da última sincronização. Não usar marca nem logo do MAPA/Embrapa (evitar parecer oficial).
- **Agritec**: não espelhar nem revender a Agritec (termos de uso e custo). Isso já está decidido em `decisoes.md`.
- **Dados estaduais**: transcrever normas é legítimo (atos oficiais são de domínio público pela Lei 9.610/98, art. 8º, IV), mas erros de transcrição podem gerar prejuízo. Mitigação: só publicar com fonte, data e revisão humana.

**De dados**
- **Arquivos grandes e voláteis**: cerca de 260 MB por safra, IDs de recurso que mudam, 403 para robôs, republicação em massa (todos os recursos foram recriados em 24/11/2026). É preciso discovery via CKAN, checagem de tamanho/hash e tolerância a falha.
- **Dicionário ausente**: os códigos (`Cod_Ciclo`, `Cod_Solo`, `Cod_Clima`) precisam ser reconstruídos e validados pelo especialista-agro com as portarias.
- **Mudança de metodologia**: solos 1–3 → AD1–AD6 (11–16); culturas renomeadas em 2024/2025 (11 rótulos, segundo a agrobr). A comparação entre safras precisa de mapeamento explícito, não de equivalência ingênua.
- **Valores especiais**: 0, 50 e célula vazia têm significados diferentes (a agrobr preserva sem interpretar). Não inventar semântica.
- **Retificações**: portarias com `.ret`/`.ret2` mudam dados no meio da safra. O histórico precisa ser por **versão de publicação**, não só por safra.
- **SISZARC em manutenção**: não depender dele no MVP.

**De dependência de fonte**
- Ponto único de falha: dados.agricultura.gov.br. Mitigação: guardar snapshots versionados (o próprio histórico vira backup) e servir estático do CDN.
- O MAPA pode lançar a própria API (o Painel já consome uma API interna da Embrapa). Se isso acontecer, o zarc-brasil ainda se diferencia por histórico, diff, regras estaduais e feed; vale manter o contrato da API simples para poder trocar a fonte.
- Vazio sanitário depende de uma portaria anual da SDA, publicada em data incerta (abril a maio). É preciso monitorar o DOU (INLABS, XML gratuito com cadastro; [Imprensa Nacional no GitHub](https://github.com/Imprensa-Nacional)).

**Concorrência/colaboração**
- A `agrobr` já resolve o parse em Python. Em vez de competir, o zarc-brasil pode ser a **camada HTTP/estática + histórico + regras** e citar ou colaborar com ela (ambas MIT).

## 9. Recomendações para o escopo do MVP

Opções para o Juan decidir (registrar em `docs/decisoes.md`):

- **Opção A (recomendada) — "ZARC aberto e auditável"**: ingestão semanal da tábua CKAN de **todas as safras**, para **soja e milho 1ª/2ª safra** (as culturas de maior uso em crédito); API estática por município (`/v1/zarc/{safra}/{cultura}/{geocodigo}.json`); endpoint de checagem de data; dicionários; portaria em cada registro; feed simples "nova versão publicada" (com diff por município/cultura). Mais **vazio sanitário + calendário da soja** de todas as UFs, pela portaria SDA 2026/27 (uma norma, cerca de 30 linhas de dado revisadas à mão).
- **Opção B — só ZARC, todas as culturas**: sem regras estaduais no MVP. Mais simples, mas perde o diferencial mais único.
- **Opção C — começar por regras estaduais**: diferencial máximo, mas sem a base ZARC que atrai os devs; e a base estadual é a mais trabalhosa de manter.

**Recomendação: Opção A.** Métrica de sucesso sem rastreamento invasivo: estrelas e forks no GitHub, issues abertas por terceiros, contagem agregada de requisições no CDN (sem IP nem identificação) e número de projetos públicos que citam a API.

Correção para a documentação existente: a `visao.md` e a `decisoes.md` dizem que a Agritec tem "plano grátis de 1.000 consultas/mês". Segundo o PDF oficial, é um **teste único de 1 mês ou 1.000 requisições** e depois só pago. Sugiro corrigir numa próxima edição (não alterei aqueles arquivos).

---

## Fontes

**Oficiais (MAPA/Embrapa/Bacen)**
- Agritec — documentação e preços: https://www.agroapi.cnptia.embrapa.br/portal/assets/docs/agritec.pdf
- AgroAPI — primeiros passos: https://www.agroapi.cnptia.embrapa.br/portal/assets/docs/agroapi-primeiros-passos.pdf
- CKAN MAPA — busca "zarc": https://dados.agricultura.gov.br/api/3/action/package_search?q=zarc
- CKAN MAPA — Tábua de Risco: https://dados.agricultura.gov.br/api/3/action/package_show?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico
- CKAN MAPA — Cultivares (SISZARC): https://dados.agricultura.gov.br/api/3/action/package_show?id=siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico
- Painel de Indicação de Riscos (página): https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/painel-de-indicacao-de-riscos-1
- Novo Painel do ZARC: https://mapa-indicadores.agricultura.gov.br/publico/extensions/Zarc/Zarc.html
- Manual do novo Painel do ZARC v1.0: https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdeInstruesdonovoPaineldoZarc.pdf
- Manual do Gestor ZARC v1.1: https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdoGestorZARCV1.1.pdf/@@download/file
- Nota de esclarecimento ZARC (6 classes de solo), 2023: https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file
- Nota Técnica 21/2026 (soja e milho 1ª safra, 6 ADs): https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf
- Portaria ZARC soja PI 2026/27 (cita a SDA 1.579): https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/piaui/PORTN204SOJAPI.pdf
- Portaria SDA/MAPA 1.124/2024: https://www.adapar.pr.gov.br/sites/adapar/files/documento/2024-07/portaria_n_1.124_de_25_junho_2024.pdf
- Excepcionalidades vazio/calendário (MAPA): https://www.gov.br/agricultura/pt-br/assuntos/sanidade-animal-e-vegetal/sanidade-vegetal/arquivos-prevencao/EXCEPCIONALIDADES5.pdf
- Manual SOMABRASIL: https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/publicacoes-seguro-rural/manual-de-acesso-somabrasil.pdf/@@download/file
- Manual Agritempo: https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/seguro-rural/publicacoes-seguro-rural/manual-de-acesso-agritempo.pdf/@@download/file
- Voto CMN 35/2025: https://normativos.bcb.gov.br/Votos/CMN/202535/Voto_do_CMN_35_2025.pdf
- Resolução CMN 5.229/2025 (texto em normasbrasil): https://www.normasbrasil.com.br/norma/resolucao-5229-2025_480371.html
- Rondônia — IN 4/2026 (vazio sanitário): https://rondonia.ro.gov.br/wp-content/uploads/2026/06/SEI_71685192_Instrucao_Normativa_4.pdf
- ADAPAR — vazio e calendário 2026/27: https://www.adapar.pr.gov.br/Noticia/Adapar-orienta-produtores-sobre-o-Vazio-Sanitario-e-Calendario-de-Semeadura-da-Soja-para
- Agrodefesa — Programa de Soja: https://goias.gov.br/agrodefesa/programa-de-soja/
- CONAB — Calendário de Plantio e Colheita: https://antigo.conab.gov.br/outras-publicacoes/item/download/36427_9534db174ba2bcddb8bad4be22818839
- Imprensa Nacional (INLABS) no GitHub: https://github.com/Imprensa-Nacional

**Lojas de apps**
- Plantio Certo — App Store: https://apps.apple.com/br/app/plantio-certo/id1518252333
- Zarc – Plantio Certo — Google Play: https://play.google.com/store/apps/details?id=embrapa.br.zonamento

**Notícias e conteúdo de mercado**
- Cultivar — novo Painel do ZARC (06/02/2026): https://revistacultivar.com.br/noticias/painel-do-zarc-ganha-nova-interface-e-agiliza-consulta-ao-risco-climatico
- Canal Rural — novo Painel do ZARC: https://www.canalrural.com.br/agricultura/novo-painel-do-zarc-moderniza-consulta-as-janelas-de-plantio/
- Cultivar — app Plantio Certo e Agritec: https://revistacultivar.com.br/noticias/aplicativo-zarc-plantio-certo-ajuda-produtor-a-saber-qual-a-melhor-epoca-do-ano-para-plantar
- Cultivar — vazio sanitário 2026/27 (10/04/2026): https://revistacultivar.com.br/noticias/ministerio-da-agricultura-define-vazio-sanitario-da-soja-2026-27
- Convergência Digital — lançamento AgroAPI: https://convergenciadigital.com.br/telecom/embrapa-abre-plataforma-de-apis-para-solues-tecnolgicas-no-campo/
- Forbes Agro — apps do agro (2021): https://forbes.com.br/forbes-agro/2021/09/8-aplicativos-do-agro-para-facilitar-o-gerenciamento-do-negocio/
- TOTVS — guia ZARC: https://www.totvs.com/blog/gestao-agricola/zarc/
- Aegro — vazio sanitário 2026/27: https://aegro.com.br/blog/vazio-sanitario-soja-2026-27-checklist/
- Serasa Experian — ZARC e crédito: https://www.serasaexperian.com.br/conteudos/zarc-zoneamento-agricola-risco-climatico/
- EarthDaily Agro — ZARC: https://docs.earthdaily.com/agro/library/ZARC/

**Repositórios e issues públicos (GitHub)**
- agrobr: https://github.com/bruno-portfolio/agrobr · docs ZARC: https://github.com/bruno-portfolio/agrobr/blob/main/docs/api/zarc.md · fonte: https://github.com/bruno-portfolio/agrobr/blob/main/docs/sources/zarc.md
- mcp-agro-brasil: https://github.com/DeHor-Labs/mcp-agro-brasil
- esoja-api (uso da Agritec): https://github.com/cluster-8/esoja-api
- Hackathon_Amugos (uso do /zoneamento da Agritec): https://github.com/Igor-C-Lima/Hackathon_Amugos
- Issue "janela do ZARC hardcoded": https://github.com/ValkorProjects/nasa-field-shift/issues/27
- Busca de código "tabua-de-risco": https://github.com/search?q=tabua-de-risco&type=code
