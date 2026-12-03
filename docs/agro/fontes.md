# Fontes oficiais federais do ZARC (issue #4)

> Levantamento do `especialista-agro` em 2026-12-02. Só fontes oficiais e públicas. Tudo o que não foi verificado diretamente está marcado como **não confirmado**. Os números de linhas e os tamanhos vêm de downloads feitos nessa data e mudam a cada atualização.
> Fora do escopo: concorrentes (Agritec, apps), que estão em `docs/pesquisa/`, e regras estaduais, que estão em `docs/agro/regras-estaduais.md`.

## Resumo: o que usar, em ordem de importância

1. **Tábua de risco do ZARC (dados abertos do MAPA, CSV, CC-BY).** É a fonte principal da API. Traz uma linha por safra × cultura × município × ciclo × solo × manejo, com o risco (0/20/30/40) em cada um dos 36 decêndios e o nº da portaria. Há 12 arquivos: um por safra de 2016/2017 a 2026/2027, mais um de perenes, olerícolas e culturas sem safra. São cerca de 2 GB no total. Atualização declarada: semanal. [Dataset](https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico)
2. **API CKAN do portal** (`/api/3/action/...`). Não exige chave. Serve para descobrir os arquivos e saber quando mudaram. Não oferece consulta por linha, porque o portal não tem DataStore. [status_show](https://dados.agricultura.gov.br/api/3/action/status_show)
3. **Portarias do ZARC (gov.br/agricultura, PDF, uma por cultura × UF × safra).** São a base legal e trazem metodologia, grupos de cultivares, classes de solo, tabela de decêndios e cultivares indicadas. A lista de municípios fica no SISZARC e no Painel. Servem para validar dados e gerar o link da fonte de cada registro. [Portarias](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias)
4. **DOU via INLABS (Imprensa Nacional).** Avisa no dia que saiu uma portaria nova ou uma retificação. O cadastro é grátis e o download é XML/PDF. [Repositório oficial INLABS](https://github.com/Imprensa-Nacional/inlabs)
5. **ZARC – Cultivares (dados abertos, CSV.gz, "EM MANUTENÇÃO").** Lista cultivares indicadas por safra × cultura × UF × grupo. O arquivo é grande e de qualidade irregular. É útil numa fase posterior. [Dataset](https://dados.agricultura.gov.br/dataset/siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico)
6. **Tabelas de apoio:** a API de Localidades do IBGE (municípios) e a IN SPA/MAPA nº 1/2022 (classes AD1–AD6).
7. **Notas técnicas (AIR) da SPA.** Explicam o que mudou em cada leva de portarias (ex.: NT 21/2026 trouxe soja com Níveis de Manejo e milho 1ª safra em 6 ADs). Servem para o feed de novidades e para entender mudanças de metodologia. [Notas técnicas](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air)

---

## 1. Tábua de risco do ZARC (dados.agricultura.gov.br)

**Dataset:** "Zoneamento Agrícola de Risco Climático (Zarc) - Tábua de Risco"
- Página: <https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico>
- Metadados (API): <https://dados.agricultura.gov.br/api/3/action/package_show?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico>

| Item | Valor (consultado em 2026-12-02) |
|---|---|
| Órgão | Ministério da Agricultura e Pecuária (org `mapa`) |
| Descrição oficial | "Os dados referem-se aos períodos de plantio que constam nas Portarias de Zoneamento Agrícola de Risco Climático divulgadas pela Secretaria de Política Agrícola." |
| Licença | `cc-by` (Creative Commons Attribution, `isopen: true`) |
| Frequência declarada | "Semanal" (campo extra "Frequência de atualização") |
| Criado / modificado | 2019-06-10 / 2026-11-27 |
| Encoding declarado | utf-8 |
| Nº de recursos | 12 |

### Recursos (arquivos)

Todos usam o mesmo padrão de URL: `https://dados.agricultura.gov.br/dataset/6d3d141c-885e-41a4-ab7f-dc8ff323b96f/resource/<id-do-recurso>/download/<arquivo>.csv`. O tamanho vem do ETag do servidor, cujo formato é `"<mtime>-<bytes>"`. Nas quatro safras baixadas por inteiro, esse valor bateu com o tamanho real do arquivo.

| Recurso (nome no portal) | Arquivo | Tamanho aprox. | Linhas (sem cabeçalho) |
|---|---|---|---|
| Tábua de risco - Safra 2016/2017 | `dados-abertos-tabua-de-risco-safra-2016-2017.csv` | 9,9 MB | 53.583 |
| Tábua de risco - Safra 2017/2018 | `...-safra-2017-2018.csv` | 31 MB | não medido |
| Tábua de risco - Safra 2018/2019 | `...-safra-2018-2019.csv` | 46 MB | não medido |
| Tábua de risco - Safra 2019/2020 | `...-safra-2019-2020.csv` | 72 MB | não medido |
| Tábua de risco - Safra 2020/2021 | `...-safra-2020-2021.csv` | 126 MB | 652.558 |
| Tábua de risco - Safra 2021/2022 | `...-safra-2021-2022.csv` | 154 MB | não medido |
| Tábua de risco - Safra 2022/2023 | `...-safra-2022-2023.csv` | 146 MB | não medido |
| Tábua de risco - Safra 2023/2024 | `...-safra-2023-2024.csv` | 184 MB | não medido |
| Tábua de risco - Safra 2024/2025 | `...-safra-2024-2025.csv` | 202 MB | não medido |
| Tábua de risco - Safra 2025/2026 | `...-safra-2025-2026.csv` | 223 MB | 1.026.973 |
| Tábua de risco - Safra 2026/2027 | `...-safra-2026-2027.csv` | 261 MB | 1.189.856 (safra em andamento: cresce a cada portaria nova) |
| Tábua de risco - Perene, Olerícola e Sem Safra | `...-safra-perene-olericola-sem-safra.csv` | 581 MB | aprox. 2,5 milhões (estimado; download parcial) |

Os IDs atuais dos recursos estão no `package_show`. **Não fixe IDs no código** (veja Armadilhas).

### Formato do arquivo (verificado nos arquivos)

- CSV separado por **`;`**, **UTF-8 com BOM** e fim de linha **CRLF**.
- Decimal com **vírgula** (ex.: `0,75` na coluna `Produtividade`).
- Todas as safras de 2016/2017 a 2026/2027 e o arquivo de perenes têm o **mesmo cabeçalho**: 19 colunas descritivas + 36 colunas de decêndio = 55 colunas.
- Na safra 2025/2026, a combinação (Cod_Cultura, geocodigo, Cod_Ciclo, Cod_Solo, Cod_Outros_Manejos, Cod_Clima, Cod_NM, Produtividade) é **única** (0 duplicatas em 1.026.973 linhas). Nas outras safras a unicidade não foi conferida.

### Colunas

O dicionário de dados oficial ("Dicionário de Dados - Tábua de Risco", versões "04_24" e "2026") **foi removido do portal**: o recurso `bebb0ebb-...` responde 404 desde a recriação dos recursos em 24/11/2026. As descrições abaixo juntam três coisas: o trecho do dicionário que ainda aparece em mecanismos de busca, as portarias e a análise dos próprios dados. O grau de certeza de cada uma está indicado.

| Coluna | Significado | Exemplo | Certeza |
|---|---|---|---|
| `Nome_cultura` | Nome da cultura/zoneamento | `Soja`, `Milho 2ª Safra`, `Trigo - Duplo Propósito` | confirmado nos dados. **O nome muda entre safras** (ex.: `Trigo Sequeiro` em 2016/17 → `Trigo` em 2025/26) |
| `SafraIni` | Ano inicial do ano-safra | `2026` | confirmado; **vazio** no arquivo de perenes |
| `SafraFin` | Ano final do ano-safra | `2027` | confirmado; no arquivo de perenes vale `PERENE`, `OLERÍCOLA` ou `SEM SAFRA` |
| `Cod_Cultura` | Código da cultura (14 dígitos) | `12016720000011` (Soja) | é o **código de empreendimento do SICOR** (crédito rural do Bacen), tabela pública [Empreendimento.csv](https://www.bcb.gov.br/htms/sicor/Empreendimento.csv), que traz para cada código o produto, a cesta de safras (1ª safra, safrinha, inverno, fruticultura/olericultura, irrigadas, ano civil), se é consorciado e se é zoneado. Na prática os 3 últimos dígitos são consórcio + cesta + zoneamento (`11` 1ª safra, `21` 2ª safra, `31` inverno, `41` fruticultura/olericultura, `51` irrigado, `01` ano civil); a regra de posição é inferida, o significado de cada código é oficial. Exceção: `10000000000001` (Forrageira Pecuária) não está no SICOR. Ver docs/agro/revisao-culturas.md |
| `Cod_Ciclo` | Grupo de cultivares (ciclo) | `20`, `21`, `22` | o dicionário 2026 (trecho em busca) diz: códigos `13`, `19` e `20`–`26` = Perene, Semiperene e Grupos I a VI. A correspondência `20`=Grupo I, `21`=II, `22`=III é **provável, não confirmada** código a código. Valores vistos: 20/21/22/24 nas safras e 13/19/20/21/22/24/25/26 nos perenes |
| `Cod_Solo` | Tipo de solo ou classe de água disponível | `3`, `14` | dicionário 2026 (trecho em busca): `1` Arenoso (Tipo 1), `2` Textura média (Tipo 2), `3` Argiloso (Tipo 3), `11`–`16` = AD1–AD6. Bate com as culturas que migraram para 6 ADs ([IN SPA/MAPA 1/2022](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/InstruoNormativan1de21dejunhode2022site.pdf)) |
| `geocodigo` | Código IBGE do município (7 dígitos) | `4106902` | confirmado: os 5.571 códigos IBGE estão presentes. **Também aparecem `4300001` e `4300002`** (lagoas do RS, fora da lista de municípios do IBGE, com nome em branco) |
| `UF` | Sigla da UF | `PR` | confirmado |
| `municipio` | Nome do município | `Caçapava` | confirmado. **67 grafias diferentes das do IBGE** (ex.: `Anhangüera` × `Anhanguera`, `Itarare` × `Itararé`). Use o nome do IBGE |
| `Cod_Clima` | Código do recorte climático | `0`, `4`, `7` | confirmado nos dados: `0` = "Não se aplica"; há outros códigos para Semiárido, Tropical, Subtropical, Ameno, Quente e disponibilidade de frio (maçã) |
| `Nome_Clima` | Descrição do recorte climático | `Semiárido`, `Tropical` | confirmado; **vazio** nas safras antigas (2016–2021) |
| `Cod_Outros_Manejos` | Código do sistema de cultivo | `1`, `2` | confirmado: `1` Sequeiro, `2` Irrigado; **vazio** nas safras antigas |
| `Nome_Outros_Manejos` | Sistema de cultivo | `Sequeiro`, `Irrigado` | idem |
| `Produtividade` | Nível de produtividade da forrageira | `0,75` … `2,5` | só aparece em `Forrageira Pecuária` (valores de 0,75 a 2,5). Nas demais fica vazio ou `0`. **Unidade não confirmada** |
| `Cod_NM` | Nível de Manejo do solo (ZarcNM) | `1`–`4` | confirmado: soja em MS, PR, RS e SC desde 2025/26 ([Portaria SPA/MAPA 205/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf), item 2). Vazio ou `0` = sem NM |
| `Cod_Munic` | Código do município no Bacen | `002242` | trecho do dicionário 04/24 em busca: "código do município no Bacen". **Não é o código IBGE.** Não confirmado em fonte primária |
| `Cod_Meso` | Mesorregião (nº dentro da UF) | `01` | confirmado: são os 2 últimos dígitos da mesorregião **antiga** do IBGE |
| `Cod_Micro` | Microrregião (nº dentro da UF) | `004` | confirmado: são os 3 últimos dígitos da microrregião antiga do IBGE |
| `Portaria` | Nº e data (de assinatura) da portaria | `Port.205_de_30-06-2026`; antigo: `port.242-28-12-2016` | confirmado; **formato irregular** |
| `dec1` … `dec36` | Risco no decêndio de semeadura *n* | `0`, `20`, `30`, `40` | confirmado: `0` = semeadura não indicada; `20`/`30`/`40` = risco de perda de até 20%, 30% ou 40% ([Portaria 205/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf), item 1.6). Houve 48 células vazias em 2025/26 |

**Mapa dos decêndios** (tabela das portarias, ex.: Portaria 205/2026, item 4.3): `dec1` = 1–10/jan, `dec2` = 11–20/jan, `dec3` = 21–31/jan, …, `dec34` = 1–10/dez, `dec35` = 11–20/dez, `dec36` = 21–31/dez. O 3º decêndio de cada mês vai até o último dia do mês (28 em fevereiro, conforme a tabela).

### Culturas presentes (amostra)
- **2025/2026 (22 nomes):** Algodão Herbáceo, Amendoim, Arroz, Aveia, Cevada Cervejeira, Cevada Grãos, Feijão, Feijão 2ª Safra, Feijão Caupi, Girassol, Mamona, Milho 1ª Safra, Milho 1ª Safra consorciado com Braquiária, Milho 2ª Safra, Milho 2ª Safra consorciado com Braquiária, Soja, Sorgo Forrageiro, Sorgo Forrageiro 2ª Safra, Sorgo Granífero, Sorgo Granífero 2ª Safra, Trigo, Trigo - Duplo Propósito.
- **Perene/Olerícola/Sem safra (72 nomes):** por exemplo, café, citros, banana, cacau, cana, uva, maçã, macaúba e pêssego (vários em "Implantação" e "Produção"); alho, batata, cebola, melão e tomate industrial (olerícolas); arroz, canola, forrageira pecuária, gergelim, grão-de-bico, melancia, milheto e triticale (sem safra).
- **2016/2017 (5 nomes, só alguns estados):** o histórico antigo é **incompleto**. A série só fica cheia nas safras mais recentes.

### Migração solo Tipo 1–3 → AD1–AD6 vista nos dados
| Safra | Culturas com `Cod_Solo` 11–16 (AD) |
|---|---|
| 2020/2021 | nenhuma (todas Tipo 1–3) |
| 2025/2026 | Soja, Feijão, Feijão 2ª Safra, Trigo, Trigo DP, Aveia, Cevada (grãos e cervejeira) |
| 2026/2027 | as de 2025/26 + **Milho 1ª e 2ª Safra (e consórcios com braquiária) e Girassol** |
| continuam Tipo 1–3 em 2026/27 | Algodão, Amendoim, Arroz, Feijão Caupi, Mamona, Sorgos |

No arquivo de perenes convivem as duas classificações.

### Como automatizar
1. Chamar `package_show` e localizar os recursos pelo **nome** ("Tábua de risco - Safra AAAA/AAAA"), não pelo ID.
2. Para cada recurso, comparar `last_modified` (CKAN) e o `ETag`/`Last-Modified` (HTTP) com o que foi guardado na coleta anterior. Se mudou, baixar o arquivo inteiro e calcular um **sha256** próprio: o CKAN deixa `hash` e `size` vazios.
3. Só gerar uma nova versão dos dados se o sha256 mudou. Em seguida, calcular a diferença linha a linha pela chave natural (veja o modelo de dados) para alimentar o feed de novidades.
4. Guardar a URL, o `last_modified`, o ETag e o sha256 de cada download como metadados da fonte.

### Armadilhas
- **O servidor derruba a conexão com o User-Agent padrão do `curl`** (reset de TCP). Com User-Agent de navegador, funciona. Use um UA identificável e educado, testando antes.
- **Download parcial não funciona:** o cabeçalho `Range` foi ignorado e o servidor mandou o arquivo inteiro, apesar de `Accept-Ranges: bytes`. Não há `Content-Length`. Use timeout longo (o arquivo de perenes tem cerca de 581 MB) e confira o tamanho contra o ETag.
- **Os IDs dos recursos mudam:** todos os recursos foram recriados em 24/11/2026. Um ID antigo de "Safra 2023/2024" (`64664b7c-...`) ainda aparece em buscadores, mas o atual é outro. O dicionário de dados sumiu nessa recriação.
- **"Semanal" quer dizer que todos os arquivos são republicados juntos**: os 12 têm `last_modified` de 27/11/2026, com minutos de diferença. A data muda mesmo sem mudança de conteúdo. Por isso é preciso detectar mudança por hash.
- **Nome de cultura e `Cod_Cultura` mudam entre safras.** Ex.: em 2020/21 havia `Trigo Irrigado` (`12017100000051`) e `Trigo Sequeiro` (`...031`). Em 2025/26 é só `Trigo` (`...031`), com a coluna `Nome_Outros_Manejos` = Irrigado/Sequeiro. O mesmo vale para `Arroz Irrigado`/`Arroz Sequeiro` → `Arroz`. Também `Mamona Semi-árido Sequeiro` → `Mamona` + `Nome_Clima`=Semiárido. É preciso uma **tabela de equivalência de culturas** curada.
- Colunas de manejo e clima ficam **vazias** nas safras antigas. Aí o sistema de cultivo está embutido no nome da cultura.
- Há **dois sistemas de solo no mesmo arquivo** (1–3 e 11–16), e uma mesma cultura troca de sistema de uma safra para outra.
- Os geocódigos `4300001`/`4300002` não são municípios do IBGE.
- O campo `Portaria` é texto livre com formatos diferentes. Ele traz a data de **assinatura**, e a publicação no DOU costuma sair dias depois (ex.: Portaria 205 assinada em 30/06/2026 e publicada em 03/07/2026).
- O **decimal é com vírgula** e o **BOM** está no início do arquivo: na primeira coluna, o nome lido sai `﻿Nome_cultura` se não for tratado.
- O arquivo da safra em andamento (ex.: 2026/2027) **cresce ao longo do ano**: cada cultura entra quando sai a portaria dela.

---

## 2. API do portal (CKAN)

- Versão: **CKAN 2.6.9**. Extensões instaladas: `stats`, `text_view`, `image_view`, `recline_view`. Não tem `datastore`, então **não existe `datastore_search`**: só dá para baixar o arquivo inteiro. [status_show](https://dados.agricultura.gov.br/api/3/action/status_show)
- **Leitura sem chave**: todas as chamadas abaixo funcionaram sem autenticação.

| Endpoint | Uso |
|---|---|
| `GET /api/3/action/package_show?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico` | metadados + lista de recursos (`name`, `url`, `last_modified`, `created`) |
| `GET /api/3/action/package_show?id=siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico` | dataset de cultivares |
| `GET /api/3/action/resource_show?id=<id>` | um recurso específico |
| `GET /api/3/action/package_search?q=zarc` | descobrir datasets ZARC: hoje são 2 |
| `GET /api/3/action/package_search?fq=tags:zoneamento` | busca por tag; tags atuais da tábua: `agricola`, `zoneamento`. **Não existe tag `zarc`** |
| `GET /api/3/action/resource_search?query=name:...` | busca recursos por nome |

**Detectar novidade:** use `metadata_modified` do pacote e `last_modified` de cada recurso, mais `ETag`/`Last-Modified` no HTTP. Pedidos condicionais (`If-None-Match`/`If-Modified-Since` retornando 304) **não foram testados**. Os endpoints de atividade (`package_activity_list`, `recently_changed_packages_activity_list`) existem no CKAN 2.6, mas **não foram testados** neste portal.

---

## 3. Outros conjuntos ZARC no portal

### "Zoneamento Agrícola de Risco Climático (Zarc) - Cultivares" — marcado **EM MANUTENÇÃO**
- Página: <https://dados.agricultura.gov.br/dataset/siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico>
- Descrição oficial: cultivares indicadas para plantio no ZARC "por: Safra, Cultura, Obtentor, UF, Grupo e Região de Adaptação (trigo e soja)", conforme as portarias da SPA.
- Licença `cc-by`. Frequência declarada: "Semanal". Criado em 2022-12-28 e modificado em 2026-11-30.
- Um recurso: `siszarc_cronograma.csv.gz`, com cerca de **1,4 GB compactado** (pelo ETag). Descompactado deve passar de vários GB (**tamanho exato não confirmado**).
- Colunas (verificado; separador `;`): `Safra` (ex.: `2015-2016`) · `Cultura` · `Obtentor_Mantenedor` · `Cultivar` · `UF` · `Grupo` (valores `0`, `1`, `2`, `3`) · `Regiao_de_Adaptacao` (vazio fora de trigo e soja).
- Safras vistas: de 2015-2016 a 2026-2027.
- **Armadilhas:** o volume é desproporcional, com dezenas de milhões de linhas por safra, o que sugere repetição (**não confirmado**). Os nomes de cultura não seguem o padrão da tábua (`Arroz Irrigado` × `ARROZ SEQUEIRO - Oryza sativa L.`). Há valores estranhos no campo `Cultivar` (ex.: "Girassol"). O significado de `Grupo = 0` também não foi confirmado. **Recomendação:** deixar para depois do MVP.

### Nenhum outro dataset ZARC
`package_search` por "zarc" e por "zoneamento" retorna só esses dois.

### Sistemas oficiais que não são dados abertos (não raspar)
- **SISZARC**: <https://sistemasweb.agricultura.gov.br/siszarc/base.action>. Relatórios → "Publicações do Zarc", com exportação em PDF/XLS. É a fonte que a portaria indica para a lista de municípios ([Portaria 205/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf), item 6).
- **Painel de Indicação de Riscos do ZARC**: <https://mapa-indicadores.agricultura.gov.br/publico/extensions/Zarc/Zarc.html> ([manual](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdeInstruesdonovoPaineldoZarc.pdf)).
- Ambos servem para **conferência manual** de amostras contra a tábua.

---

## 4. Portarias do ZARC (gov.br/agricultura)

- Página-mãe: <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias>
- **Safra vigente por UF:** `.../portarias/safra-vigente/<uf-por-extenso>/<uf-por-extenso>-<sigla>`. Ex.: `.../safra-vigente/parana/parana-pr`, `.../safra-vigente/mato-grosso/mato-grosso-mt`. Há exceções: `acre/acre`, `alagoas/alagoas`, `bahia/bahia`, `rio-grande-do-sul/rio-grande-do-sul-rs-1`.
- **Safras anteriores:** cada página de UF tem links "Safras Anteriores" (2025/2026 até 2015/2016) e "Culturas Perenes ou Sem Ano-Safra Definido". Ex. de caminho: `.../portarias/2025-2026/rio-de-janeiro-rj/PORTN376SOJARJ.ret.pdf`.
- **Formato:** PDF, um por cultura × UF (às vezes por sistema: sequeiro/irrigado, ou por clima). Alguns itens apontam para `.xls`, `.rtf` ou para o SISLEGIS.

**Conteúdo de uma portaria** (ex.: [Portaria SPA/MAPA nº 205/2026, soja PR](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf); [Portaria nº 406/2026, trigo PR](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PO5F5C1.PDF)):
1. cabeçalho com nº, data de assinatura e data de publicação no DOU ("seção 1"); "vigência específica para o ano-safra";
2. metodologia: balanço hídrico SARRA/ISNA, séries de chuva desde 1980, geada etc.;
3. **grupos de cultivares** (Grupo I/II/III, com duração do ciclo e das fases; no trigo, a duração varia por região);
4. classes de solo aptas (Tipo 1–3 ou AD1–AD6) e, na soja NM, a tabela de CAD (AD × NM);
5. tabela decêndio → datas;
6. **cultivares indicadas** por obtentor e grupo. São atualizadas por **outras portarias** (ex.: soja PR atualizada pela Portaria SPA/MAPA nº 375, de 09/09/2026);
7. **lista de municípios e períodos: não vem mais no PDF.** A portaria remete ao SISZARC, ao Painel e ao app Plantio Certo (item 6 da Portaria 205/2026). Na prática, **a tábua de risco é a versão em dados dessa lista**.

**Relação com a tábua:** cada linha da tábua traz a portaria de origem na coluna `Portaria`. Na safra 2025/26 há 405 portarias distintas; no arquivo de perenes, 526.

**Detectar novas portarias:** (a) o INLABS/DOU, que é o caminho recomendado; (b) monitorar as páginas por UF, que é frágil: nomes de arquivo inconsistentes (`PORTN205SOJANMPR.ret.pdf`, `PO5F5C1.PDF`, `copy_of_...`), retificações com sufixos `.ret`, `.ret2`, `.ret3`, `.reti`, `.retific`, e links que apontam para pastas de outras UFs; (c) diferença na coluna `Portaria` da tábua entre duas coletas.

**Armadilhas:** a numeração recomeça a cada ano civil e não a cada safra. Uma retificação pode manter o mesmo nº. Uma portaria vale para um ano-safra, mas as perenes não têm safra. O link do texto da página às vezes traz um nº diferente do nome do arquivo (relatado na página do PR; conferir caso a caso).

---

## 5. Diário Oficial da União — INLABS

- Portal: <https://inlabs.in.gov.br> (acesso por login). Repositório oficial com scripts de exemplo: <https://github.com/Imprensa-Nacional/inlabs>.
- O que oferece: edições completas do DOU em **XML e PDF**, "livre e gratuito desde 1º de janeiro de 2020". A ferramenta guarda **cerca dos últimos 4 meses**; o histórico mais antigo fica nos dados abertos da Imprensa Nacional (**local exato não confirmado**).
- **Cadastro:** gratuito, com e-mail e senha. Os scripts oficiais fazem login em `POST https://inlabs.in.gov.br/logar.php` (campos `email`, `password`) e usam o cookie `inlabs_session_cookie`.
- **Download (dos scripts oficiais):**
  - XML: `https://inlabs.in.gov.br/index.php?p=AAAA-MM-DD&dl=AAAA-MM-DD-DO1.zip`. Seções: `DO1 DO2 DO3 DO1E DO2E DO3E` (o "E" é a edição extra).
  - PDF: `...&dl=AAAA_MM_DD_ASSINADO_do1.pdf`, e as extras com sufixo `_extra_A`…`_Z`.
  - Os scripts mandam o cabeçalho `origem: 736372697074`.
- As portarias do ZARC saem na **Seção 1** (a própria portaria diz "publicada no D.O.U. ... seção 1"), assinadas pela SPA/MAPA.
- **Como automatizar:** um job diário baixa `DO1` e `DO1E` e filtra os atos do órgão "Ministério da Agricultura e Pecuária / Secretaria de Política Agrícola" que tenham "Zoneamento Agrícola de Risco Climático" no texto. A credencial fica em um segredo do GitHub Actions, nunca no repositório.
- **Não confirmado:** a estrutura dos campos do XML (ex.: nomes das tags de órgão e tipo de ato), os termos de uso e eventuais limites de requisição. Isso deve ser verificado depois do cadastro, com um arquivo real.
- **Alternativa sem login:** a busca pública do DOU em in.gov.br serve só para consulta manual. **Não automatizar sem confirmar os termos.**

---

## 6. Notas técnicas e mudanças de metodologia

- As notas técnicas (AIR) "compõem o processo de autorização para publicação das Portarias" e ficam organizadas por cultura e por ano (ex.: pasta `notas-tecnicas-2026`). [Página](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air)
- **[Nota Técnica nº 21/2026/CGRA/DEGER/SPA/MAPA](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf)** (assinada em 30/06/2026): autoriza as portarias de **soja – Níveis de Manejo (MS, PR, RS, SC)** e **milho 1ª safra em 6 ADs** para 2026/2027, "com um novo estudo agroclimático, novas metodologias de água disponível do solo e níveis de manejo". A tábua 2026/27 confirma: milho passou para `Cod_Solo` 11–16 e a soja dessas 4 UFs tem `Cod_NM` 1–4.
- **[Nota Técnica nº 33/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica33AveiaCevadaeTrigo.pdf)** (05/11/2026): aveia, cevada e trigo 2026/27, com mudança de alguns municípios do Sul para o Grupo III no trigo sequeiro.
- **De solo Tipo 1–3 para AD1–AD6:**
  - Até 2021, o ZARC usava 3 tipos de solo por teor de argila (IN SPA/MAPA 2/2008 e IN 2/2021, com amostra de 0–50 cm). A [IN SPA/MAPA nº 1/2022](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/InstruoNormativan1de21dejunhode2022site.pdf) (alterada pela IN 2/2022) criou as **6 classes de água disponível**, calculadas por equação de pedotransferência a partir de areia, silte e argila na camada de 0–40 cm: AD1 de 0,34 a <0,46; AD2 até <0,61; AD3 até <0,80; AD4 até <1,06; AD5 até <1,40; AD6 ≥1,40 mm/cm.
  - **Não existe correspondência entre Tipo e AD.** A única forma de enquadrar uma área nas 6 ADs é pela equação ([Nota de Esclarecimento SPA, 22/05/2023](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file)).
  - A primeira cultura a migrar foi a soja, na safra 2023/2024. As demais migram "à medida que os estudos passem por revisão pela Embrapa".
- **ZarcNM (Níveis de Manejo):** são 4 níveis (NM1–NM4) definidos pela profundidade efetiva de raízes (40/60/80/100 cm). Combinados com AD1–AD6, dão 24 valores de CAD. O NM2 equivale ao ZARC tradicional. As regras estão na IN SPA/MAPA nº 2/2025, e o NM é usado no projeto-piloto do PSR (Resolução nº 111/2026) ([Portaria 205/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf), item 2).
- **Séries climáticas:** chuva desde 1980, cerca de 3.500 pontos; temperatura interpolada de 735 estações; modelo SARRA (mesma portaria, itens 1.7–1.9). As séries são atualizadas quando a Embrapa entrega um novo estudo, por isso **o risco de um mesmo município pode mudar entre safras sem mudança de regra**.
- **Impacto no modelo de dados:** um mesmo zoneamento pode ter solo Tipo ou AD conforme a cultura e a safra, uma dimensão NM opcional e uma dimensão de clima opcional. Comparar safras de sistemas diferentes exige avisar o usuário de que **a comparação não é direta**.

---

## 7. Tabelas de apoio

| Tabela | Fonte | Observações |
|---|---|---|
| Municípios | API de Localidades do IBGE: `https://servicodados.ibge.gov.br/api/v1/localidades/municipios` (com `?view=nivelado` vem plana); um município: `.../municipios/4106902` | sem chave; 5.571 registros. Traz micro e mesorregião antigas e as regiões imediata e intermediária. Confere com `geocodigo` da tábua. [Documentação](https://servicodados.ibge.gov.br/api/docs/localidades) (a página de documentação respondeu 403 ao robô; a API respondeu normalmente) |
| Culturas do ZARC | **Não há lista oficial separada** (não encontrada). Sai de `Nome_cultura` + `Cod_Cultura` da tábua; as páginas por UF listam culturas por portaria | montar tabela curada com equivalências entre safras |
| Decêndios | tabela nas portarias (item "Tabela de períodos de semeadura") | 36 por ano; 1–10, 11–20, 21–fim do mês |
| Classes AD | [IN SPA/MAPA 1/2022](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/InstruoNormativan1de21dejunhode2022site.pdf) | limites e equação |
| Códigos Cod_Ciclo/Cod_Solo | dicionário de dados da tábua (**removido do portal**) | pedir republicação ao MAPA (mantenedor do dataset no CKAN) ou via Fala.BR. Até lá, tratar como "inferido" |

---

## 8. Uso legal do ZARC (referência rápida)

- **Programa Nacional de ZARC:** Decreto nº 9.841, de 18/06/2019. A Portaria MAPA nº 412/2020 trata da formulação e da divulgação ([citados na NT 21/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf); [texto do decreto](https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2019/decreto/D9841.htm)).
- **Proagro / crédito de custeio:** pelo Manual de Crédito Rural (Bacen), cap. 12, seção 2, item 2, "o enquadramento de custeio agrícola está restrito aos empreendimentos conduzidos sob as condições do Zarc" (citação na NT 21/2026; [MCR](https://www3.bcb.gov.br/mcr)).
- **PSR (subvenção ao seguro):** Decreto nº 5.121/2004, art. 24: "Para as culturas temporárias, o seguro rural subvencionado deverá ser contratado em conformidade com o zoneamento agrícola" do MAPA ([Planalto](https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/decreto/d5121.htm)).
- **6 ADs obrigatórias no PSR e no Proagro** para as culturas migradas, a começar pela soja 2023/24 ([Nota de Esclarecimento 22/05/2023](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file)).
- **Não confirmado:** se o MCR exige ZARC para outras linhas de crédito rural além do enquadramento no Proagro. É preciso ler o MCR diretamente.

**Ponte para regras estaduais (só registro):** as portarias de soja remetem ao vazio sanitário e ao calendário de semeadura da **Portaria SDA/MAPA nº 1.579, de 09/04/2026** (art. 2º da Portaria 205/2026). Essa é a fonte federal do calendário e do vazio da soja 2026/27 e deve ser tratada na tarefa de regras estaduais.

---

## Glossário

- **Decêndio:** período de 10 dias usado para a data de semeadura. São 36 por ano: dec1 = 1–10/jan … dec36 = 21–31/dez. O 3º decêndio do mês vai até o último dia.
- **Risco 20/30/40:** classe de risco climático de perda de produtividade para semeadura naquele decêndio: até 20%, 30% ou 40%. `0` = semeadura não indicada pelo ZARC.
- **AD (Água Disponível), AD1–AD6:** classe do solo pela água que ele consegue reter (mm por cm), calculada a partir de areia, silte e argila (IN 1/2022). Substitui os antigos **Tipos de solo 1–3** (arenoso, médio, argiloso), sem correspondência direta entre os dois sistemas.
- **Grupo / ciclo (Grupo I, II, III…):** agrupamento de cultivares por duração do ciclo (ex.: soja PR: Grupo I com cerca de 100 dias, II com 115, III com 130). A lista de cultivares de cada grupo vem na portaria.
- **NM (Nível de Manejo), NM1–NM4:** qualidade do manejo do solo, medida pela profundidade de raízes. Por enquanto só existe na soja de MS, PR, RS e SC.
- **Sequeiro × Irrigado:** cultivo que depende da chuva × cultivo com irrigação. Lavoura irrigada pode ter zoneamento próprio ou não estar restrita aos períodos do sequeiro.
- **Portaria (SPA/MAPA):** ato da Secretaria de Política Agrícola, publicado no DOU, que aprova o ZARC de uma cultura numa UF para um ano-safra.
- **Ano-safra:** ciclo agrícola que atravessa dois anos civis (ex.: 2026/2027). Perenes, olerícolas e culturas "sem safra" não têm ano-safra.
- **1ª safra / 2ª safra ("safrinha"):** plantio principal de verão × plantio em sequência, no mesmo ano-safra.

---

## Implicações para o modelo de dados (para o arquiteto-software)

1. **Chave natural de uma linha de risco:** `safra` (ou `PERENE`/`OLERÍCOLA`/`SEM SAFRA`) + `cod_cultura` + `geocodigo` + `cod_ciclo` + `cod_solo` + `cod_manejo` + `cod_clima` + `cod_nm` + `produtividade`. Unicidade confirmada em 2025/26. Validar em todas as safras durante a carga.
2. **Solo com dois sistemas:** campo `sistema_solo` (`TIPO` | `AD`) + `classe` (1–3 ou 1–6). Não tentar converter um sistema no outro.
3. **Dimensões opcionais:** `clima`, `manejo` (sequeiro/irrigado), `nivel_manejo` (NM1–4), `produtividade` (forrageira). Devem ser anuláveis; nas safras antigas vêm vazias.
4. **Risco armazenado como 36 valores por linha** (array ou 36 colunas pequenas), porque o arquivo fonte já vem assim. A API pode expor "janelas" (intervalos contínuos de decêndios por classe de risco) calculadas.
5. **Tabela curada de culturas** com ID estável do projeto → (`cod_cultura`, `nome_cultura`, manejo/clima embutidos) por safra. Isso resolve trocas como `Trigo Irrigado` → `Trigo` + Irrigado.
6. **Tabela de códigos** (`Cod_Ciclo`, `Cod_Solo`, `Cod_Clima`, `Cod_NM`) versionada, com o campo `certeza` (oficial/inferido) até o dicionário oficial voltar.
7. **Municípios pela tabela do IBGE** (nome oficial). Guardar `Cod_Munic` (Bacen) como atributo. Tratar `4300001`/`4300002` como áreas não municipais (lagoas do RS).
8. **Proveniência em cada registro:** portaria (texto original + nº + data de assinatura normalizados; data de publicação no DOU quando houver), URL do recurso, `last_modified`, sha256 do arquivo e data da coleta. Isso segue a regra do `CLAUDE.md`.
9. **Versionamento por coleta:** a safra corrente muda ao longo do ano (novas culturas, retificações). Guardar snapshots ou diffs para o `/v1/novidades`.
10. **Volume:** cerca de 1,2 milhão de linhas por safra recente e cerca de 2 GB de CSV no total. Para uma carga em banco pequeno (ex.: D1), vale normalizar e comprimir, guardando só as linhas com algum decêndio diferente de zero (**verificar quantas linhas são só zeros**).
11. **Metodologia por safra:** registrar em cada combinação cultura × safra a nota técnica e as INs vigentes, para avisar quando uma comparação entre safras não é direta.

---

## Não confirmado (lista consolidada)

- Mapeamento exato `Cod_Ciclo` → Grupo (20/21/22 = I/II/III é provável; 23–26, 13 e 19 vêm do trecho do dicionário). O dicionário foi removido do portal e não foi possível recuperar a cópia arquivada.
- O que o código `Cod_Cultura` significa e de onde vem; o significado dos 2 últimos dígitos.
- `Cod_Munic` = código Bacen (só pelo trecho do dicionário 04/24 em buscador).
- Unidade de `Produtividade` (forrageira).
- Se o portal responde 304 a pedidos condicionais; endpoints de atividade do CKAN.
- Estrutura do XML do INLABS, termos de uso e limites; onde fica o histórico do DOU anterior a 4 meses.
- Tamanho descompactado e eventual duplicação no dataset de cultivares; significado de `Grupo = 0`.
- Número de linhas das safras 2017/18 a 2024/25 e do arquivo de perenes (download parcial).
- Existência de exigência de ZARC no MCR fora do capítulo do Proagro.
- Lista oficial consolidada de culturas do ZARC (não encontrada).

## Fontes

- Dataset Tábua de Risco — <https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico>
- API `package_show` da Tábua — <https://dados.agricultura.gov.br/api/3/action/package_show?id=tabua-de-risco-zoneamento-agricola-de-risco-climatico>
- Dataset Cultivares — <https://dados.agricultura.gov.br/dataset/siszarc-sistemas-de-zoneamento-agricola-e-risco-climatico>
- CKAN `status_show` — <https://dados.agricultura.gov.br/api/3/action/status_show>
- Dicionário de dados (removido; URL antiga) — <https://dados.agricultura.gov.br/dataset/6d3d141c-885e-41a4-ab7f-dc8ff323b96f/resource/bebb0ebb-bc75-460c-b900-a7a1ebd87bee/download/dicionario-de-dados-tabua-de-risco-2026.pdf>
- Portarias do ZARC — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias>
- Portarias safra vigente PR — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/parana-pr>
- Portaria SPA/MAPA nº 205/2026 (soja NM, PR) — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PORTN205SOJANMPR.ret.pdf>
- Portaria SPA/MAPA nº 406/2026 (trigo, PR) — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/parana/PO5F5C1.PDF>
- Notas técnicas (AIR) — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air>
- Nota Técnica nº 21/2026 — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf>
- Nota Técnica nº 33/2026 — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica33AveiaCevadaeTrigo.pdf>
- IN SPA/MAPA nº 1/2022 (classes AD) — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/InstruoNormativan1de21dejunhode2022site.pdf>
- Nota de Esclarecimento SPA (22/05/2023) — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file>
- Manual do Painel do ZARC — <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/ManualdeInstruesdonovoPaineldoZarc.pdf>
- SISZARC — <https://sistemasweb.agricultura.gov.br/siszarc/base.action>
- Painel de Indicação de Riscos — <https://mapa-indicadores.agricultura.gov.br/publico/extensions/Zarc/Zarc.html>
- INLABS (Imprensa Nacional) — <https://inlabs.in.gov.br> · <https://github.com/Imprensa-Nacional/inlabs>
- API de Localidades do IBGE — <https://servicodados.ibge.gov.br/api/docs/localidades> · <https://servicodados.ibge.gov.br/api/v1/localidades/municipios>
- Decreto nº 9.841/2019 — <https://www.planalto.gov.br/ccivil_03/_ato2019-2022/2019/decreto/D9841.htm>
- Decreto nº 5.121/2004 — <https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/decreto/d5121.htm>
- Manual de Crédito Rural (Bacen) — <https://www3.bcb.gov.br/mcr>
