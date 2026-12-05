# Modelo de dados

> Issue #8. Escrito pelo `arquiteto-software` em 2026-12-02, a partir de `docs/agro/fontes.md` e `docs/agro/regras-estaduais.md`. Rascunho para decisão do Juan. Pontos marcados **[validar agro]** precisam do `especialista-agro`.

## 1. Ideia geral (em linguagem simples)

- Não há um "banco de dados ligado". Os dados vivem em **arquivos**: tabelas em **Parquet** (para guardar e baixar), **fatias JSON** pequenas (para a API responder rápido) e **YAML/CSV curados** no Git (o que é feito à mão).
- Os nomes abaixo ("tabela", "campo", "chave") valem para os arquivos Parquet. O DuckDB lê tudo como se fosse um banco.
- Três regras de ouro:
  1. **Nunca perder o original.** Todo valor normalizado guarda ao lado o valor como veio da fonte.
  2. **Toda linha sabe de onde veio:** fonte, versão, portaria e data da coleta.
  3. **Nada é inventado.** Código sem significado confirmado fica marcado como `inferido`.

### Mapa das entidades

```mermaid
erDiagram
  FONTE_COLETA ||--o{ VERSAO_PUBLICACAO : "gera quando o hash muda"
  VERSAO_PUBLICACAO ||--o{ ZARC_RISCO : contém
  VERSAO_PUBLICACAO ||--o{ DIFF_LINHA : "diferenças vs anterior"
  VERSAO_PUBLICACAO ||--o{ NOVIDADE : anuncia
  ZARC_RISCO }o--|| CULTURA_SAFRA : "cod_cultura + safra"
  CULTURA_SAFRA }o--|| CULTURA : "ID estável"
  ZARC_RISCO }o--|| MUNICIPIO : geocodigo
  ZARC_RISCO }o--|| PORTARIA : portaria_id
  ZARC_RISCO }o--|| CODIGO : "ciclo, solo, clima, manejo, NM"
  CULTURA_SAFRA }o--o| METODOLOGIA : "sistema de solo, NM, nota técnica"
  REGRA }o--|| NORMA : "base legal"
  REGRA ||--o{ REGRA_MUNICIPIO : "área de aplicação"
  REGRA_MUNICIPIO }o--|| MUNICIPIO : ibge
  REGRA ||--o{ NOVIDADE : anuncia
```

---

## 2. Fontes e versões de publicação

### 2.1 `fonte_coleta` — cada vez que olhamos uma fonte

Uma linha por **verificação** de um recurso do CKAN (inclusive quando nada mudou). É o "diário de bordo".

| Campo | Tipo | Exemplo | Observação |
|---|---|---|---|
| `coleta_id` | texto (PK) | `2026-11-30T09:12:44Z/safra-2026-2027` | |
| `tabua_id` | texto | `2026-2027` \| `perene-olericola-sem-safra` | Identificador do **arquivo** de origem |
| `recurso_nome` | texto | `Tábua de risco - Safra 2026/2027` | Nome no CKAN (é por ele que achamos o arquivo) |
| `recurso_id_ckan` | texto | `a1b2…` | Muda a cada republicação; só registro |
| `url` | texto | `https://dados.agricultura.gov.br/…csv` | |
| `ckan_last_modified` | timestamp | `2026-11-27T07:12:01` | |
| `http_etag` | texto | `"1764227521-261034112"` | |
| `bytes_esperados` | inteiro | `261034112` | Tirado do ETag |
| `bytes_baixados` | inteiro | `261034112` | Nulo se não baixou |
| `sha256` | texto | `3f9a1c2e…` | Nulo se não baixou |
| `resultado` | enum | `sem_mudanca` \| `nova_versao` \| `falha_download` \| `bloqueado_qualidade` | |
| `versao_id` | texto (FK) | `2026-2027@2026-11-27.3f9a1c2e` | Nulo se não gerou versão |
| `coletado_em` | timestamp UTC | | |
| `user_agent` | texto | `zarc-brasil/1.0 (+…)` | Transparência |

### 2.2 `versao_publicacao` — "fotografia" de uma tábua com conteúdo novo

Nasce **só quando o sha256 muda**. É a unidade do histórico (uma safra tem muitas versões ao longo do ano).

| Campo | Tipo | Exemplo | Observação |
|---|---|---|---|
| `versao_id` | texto (PK) | `2026-2027@2026-11-27.3f9a1c2e` | `{tabua_id}@{data do last_modified}.{8 primeiros caracteres do sha256}`: legível e único |
| `tabua_id` | texto | `2026-2027` | |
| `sha256` | texto | completo | |
| `versao_anterior_id` | texto (FK) | `2026-2027@2026-11-20.a71b04de` | Nulo na primeira |
| `publicado_fonte_em` | timestamp | `2026-11-27T07:12:01` | `last_modified` do CKAN |
| `coletado_em` | timestamp | | |
| `linhas` | inteiro | `1189856` | |
| `portarias_distintas` | inteiro | `412` | |
| `resumo_diff` | JSON | `{"novas":1320,"removidas":0,"alteradas":18}` | |
| `arquivo_original` | texto | URL do `.csv.zst` no Release | Auditoria |
| `arquivo_parquet` | texto | URL no Release | |
| `pipeline_commit` | texto | hash do commit do código que gerou | Reprodutibilidade |
| `status` | enum | `publicada` \| `bloqueada` \| `substituida` | |

**Por que a versão é do arquivo e não da safra:** o MAPA republica o arquivo inteiro; uma retificação (`.ret`, `.ret2`) muda linhas no meio da safra sem mudar a safra. Comparar por hash é a única forma confiável.

**Onde fica:** em `versoes.json`, publicado em cada Release de dados (`pipeline/zarc_pipeline/publicar.py`), com os campos acima mais `release`, `arquivos` (links) e `duplicatas`. `resumo_diff` fica nulo até a issue #17. Se uma tábua for bloqueada, o motivo vai em `tabuas.{tabua}.bloqueio` e a versão `atual` não muda.

**Primeira carga:** como não temos as versões antigas, cada tábua começa com **uma** versão (a de 2026-11-27). O histórico de versões cresce a partir daí. O histórico **entre safras** já existe desde 2016/17.

---

## 3. Tábua de risco

### 3.1 `zarc_risco` — uma linha da tábua, normalizada

Um arquivo Parquet por tábua (`zarc-{tabua}.parquet`, gerado por `pipeline/zarc_pipeline/normalizar.py`; o nome com a versão entra na publicação, #16). Metadados do arquivo: `versao_id`, `sha256_fonte`, `tabua`, `licenca`, `recurso_nome`, `ckan_last_modified`.

| Campo | Tipo | Exemplo | Origem / observação |
|---|---|---|---|
| `versao_id` | texto (FK) | `2025-2026@2026-11-27.9c0d…` | |
| `chave` | texto (16 hex) | `e3b0c44298fc1c14` | Hash (xxhash64 ou sha256 truncado) da **chave natural** abaixo; liga a mesma linha entre versões |
| `safra` | texto | `2025-2026` \| `perene` \| `olericola` \| `sem-safra` | De `SafraIni`/`SafraFin` (mesmos valores de `cultura_safra.csv`) |
| `cod_cultura` | texto (14) | `12016720000011` | Original; **texto**, não número (zeros à esquerda) |
| `nome_cultura_original` | texto | `Soja` | Original |
| `cultura_id` | texto (FK) | `soja` | Pela tabela curada `cultura_safra` |
| `geocodigo` | inteiro | `4113700` | Original |
| `uf` | texto(2) | `PR` | |
| `municipio_original` | texto | `Anhangüera` | Grafia como veio; o nome oficial vem de `municipio` |
| `cod_munic_sicor` | texto | `002242` | `Cod_Munic`, código de município do SICOR/Bacen |
| `cod_meso` / `cod_micro` | texto | `01` / `004` | Divisão antiga do IBGE |
| `cod_ciclo` | inteiro | `21` | Original |
| `cod_solo` | inteiro | `13` | **Original, sempre guardado** |
| `solo_sistema` | enum | `TIPO` \| `AD` | Derivado: 1–3 → `TIPO`; 11–16 → `AD` |
| `solo_classe` | inteiro | `3` | Derivado: `cod_solo` (TIPO) ou `cod_solo − 10` (AD). **Nunca converter TIPO ↔ AD** |
| `cod_clima` | inteiro, nulo | `0` | `0` = "não se aplica" (é valor real, não nulo) |
| `nome_clima` | texto, nulo | `Semiárido` | Vazio nas safras 2016/17–2023/24 |
| `clima_implicito` | texto, nulo | `semiarido` | Clima que só estava no nome da cultura (`Mamona Semi-árido Sequeiro`), pela tabela curada |
| `cod_manejo` | inteiro, nulo | `1` | `Cod_Outros_Manejos`: 1 sequeiro, 2 irrigado, 3–5 ver `codigos.csv` |
| `nome_manejo` | texto, nulo | `Irrigado` | `Nome_Outros_Manejos` como veio |
| `manejo_efetivo` | texto, nulo | `sequeiro` | Rótulo de `cod_manejo` em minúsculas (`irrigado-com-controle-de-geada`…) ou, nas safras antigas, **tirado do nome da cultura** pela tabela curada (`Trigo Irrigado` → irrigado) |
| `manejo_origem` | enum, nulo | `coluna` | `coluna` \| `nome_cultura` \| nulo (sem informação) |
| `cod_nm` | inteiro, nulo | `2` | Nível de Manejo como veio: vazio → nulo, `0` continua `0` (os dois = sem NM, ver `codigos.csv`) |
| `produtividade_texto` | texto, nulo | `0,75` | Mantido como texto, unidade desconhecida |
| `portaria_id` | texto, nulo | `2026-205` | `{ano da data}-{número}`, extraído das 14 grafias vistas (`Port.205_de_30-06-2026`, `port.231_09_12_2016`, `port213_23-10-2017`…); nulo se não seguir nenhum padrão |
| `portaria_numero` | inteiro, nulo | `205` | |
| `portaria_data_tabua` | data, nula | `2026-06-30` | A data escrita na tábua; **não dizer se é assinatura ou publicação** (§5.5) |
| `portaria_original` | texto | `Port.205_de_30-06-2026` | Literal |
| `riscos` | texto (36 car.) | `000000000000000000000000002222234000` | **Um caractere por decêndio** (ver 3.2) |
| `duplicata` | enum, nulo | `identica` | nulo = chave única; `identica`, `portarias_diferentes` ou `riscos_diferentes` (ver `pipeline/README.md`) |

**Chave natural** (o que identifica "a mesma combinação" entre versões):
`safra + cod_cultura + geocodigo + cod_ciclo + cod_solo + cod_manejo + cod_clima + cod_nm + produtividade_texto`
(nulos tratados como vazio). Unicidade confirmada em 2025/26; o pipeline confere em **toda** carga. Se houver duplicata, a carga não quebra: as linhas ficam com o tipo de repetição em `duplicata` e o relatório da carga lista os conflitos (`riscos_diferentes`). Na coleta de 2026-12-02: nenhuma repetição de 2021/22 em diante; 7 chaves com riscos diferentes no total (Milho 2ª Safra MS 2017/18 e Mamão BA).

### 3.2 Como guardar os 36 decêndios

Na fonte só existem: vazio, `0`, `20`, `30`, `40` e `50` (este só no arquivo de perenes). Guardamos como **texto de 36 caracteres**:

| Caractere | Valor na fonte | Significado na API |
|---|---|---|
| `.` | célula vazia | `null` = sem informação |
| `0` | 0 | semeadura **não indicada** |
| `2` | 20 | risco de até 20% |
| `3` | 30 | risco de até 30% |
| `4` | 40 | risco de até 40% |
| `5` | 50 | publicado como 50; **sem interpretação** (só perenes) **[validar agro]** |

- Por quê: 36 bytes por linha em vez de 36 colunas; o diff vira comparação de texto; o Parquet comprime muito bem.
- Qualquer outro valor na fonte **bloqueia** a publicação (não adivinhamos).
- Nos arquivos para baixar, além do texto, vai a coluna `riscos_lista` (lista de 36 inteiros com nulos), para quem não quer decodificar.

### 3.3 `decendio` (dicionário fixo)

| `n` | `mes` | `dia_ini` | `dia_fim` |
|---|---|---|---|
| 1 | 1 | 1 | 10 |
| 2 | 1 | 11 | 20 |
| 3 | 1 | 21 | 31 |
| … | | | |
| 6 | 2 | 21 | 28 (29 em ano bissexto **[validar agro]**: a tabela das portarias diz 28) |
| 36 | 12 | 21 | 31 |

Fórmula: `n = (mês − 1) × 3 + (1 se dia ≤ 10; 2 se dia ≤ 20; senão 3)`.

### 3.4 Janelas (calculadas, não guardadas)

A API transforma os 36 valores em intervalos contínuos de mesmo risco. Ex.: `riscos` com `2` nos decêndios 27–31 → janela "risco 20%, de 21/set a 10/nov". Janelas que cruzam o fim do ano (dec36 → dec1) são unidas **só se a cultura fizer sentido assim [validar agro]**; no MVP elas são mostradas separadas.

### 3.5 Histórico compacto "válido de / até" (`zarc_risco_historico`)

Guardar uma cópia completa por versão é simples e barato (cerca de 12 MB por versão de safra), mas para consultas "como estava em tal data" existe um arquivo único:

| Campo | Observação |
|---|---|
| todos os campos de `zarc_risco` exceto `versao_id` e `duplicata` (só fazem sentido dentro de uma versão) | |
| `linha_hash` | 64 bits do md5 do conteúdo completo da linha (inteiro); identidade da linha junto com `ocorrencia` |
| `ocorrencia` | 1, 2… para linhas idênticas repetidas na fonte |
| `valido_desde_versao` | primeira versão em que a linha apareceu com esses valores |
| `valido_ate_versao` | última versão em que ela estava assim (nulo = ainda vale) |

Uma linha só ganha registro novo quando **algo muda** (riscos, portaria ou atributos). Isso é o que os engenheiros de dados chamam de "SCD tipo 2".

Implementado em `pipeline/zarc_pipeline/diferencas.py`. Um arquivo **por tábua** (`zarc-historico-{tabua}.parquet`), publicado no Release junto com a versão nova da tábua (um arquivo único teria de ser reenviado inteiro a cada mudança de qualquer tábua). "Como estava na versão V": `valido_desde_versao <= V and (valido_ate_versao is null or valido_ate_versao >= V)` — os `versao_id` ordenam pela data. Tamanho medido: 55 MB para a tábua de perenes (2,5 milhões de linhas).

---

## 4. Diferenças e novidades

### 4.1 `diff_linha` — o que mudou numa versão

| Campo | Tipo | Exemplo |
|---|---|---|
| `versao_id` | texto | versão nova |
| `versao_anterior_id` | texto | |
| `chave` | texto | |
| `tipo_mudanca` | enum | `nova` \| `removida` \| `alterada` |
| `cultura_id`, `uf`, `geocodigo`, `cod_ciclo`, `cod_solo`, `cod_manejo`, `cod_nm`, `cod_clima` | | para filtrar sem juntar tabelas |
| `riscos_antes` / `riscos_depois` | texto(36) | nulo conforme o tipo; chave repetida na fonte com riscos diferentes: os textos separados por ` \| ` |
| `decendios_mudados` | lista de `{n, antes, depois}` | só em `alterada` e quando cada lado tem uma linha só |
| `portaria_antes` / `portaria_depois` | texto | troca de portaria = provável retificação ou nova portaria |
| `campos_mudados` | lista de texto | ex.: `["riscos"]`, `["portaria_original"]`, `["linhas_repetidas"]` (a chave passou a ter mais ou menos linhas) |

Arquivo `zarc-diferencas-{versao_id com @ trocado por _}.parquet` no Release da versão nova. Chaves repetidas na fonte são comparadas como conjunto (o conteúdo da chave é a lista ordenada das suas linhas).

### 4.2 `diff_resumo`

Agregado por `versao_id × cultura_id × uf × portaria_depois` (ou `portaria_antes`, nas removidas): contagem de novas, removidas e alteradas. Fica em `versoes.json`, em `resumo_diff.por_cultura_uf_portaria` de cada versão. É o que alimenta o feed e o `/diferencas` sem precisar ler milhares de linhas.

### 4.3 `novidade` — feed

| Campo | Tipo | Exemplo |
|---|---|---|
| `id` | texto | `2026-11-27-zarc-2026-2027-milho-1a-safra-PR` |
| `publicado_em` | timestamp | quando o zarc-brasil detectou |
| `tipo` | enum | `zarc_nova_portaria` \| `zarc_alteracao` \| `zarc_remocao` \| `regra_nova` \| `regra_alterada` \| `regra_revogada` \| `fonte_indisponivel` \| `api` |
| `titulo` | texto | "ZARC milho 1ª safra 2026/27: PR ganhou 1.320 combinações (Port. 413/2026)" |
| `resumo` | texto | 1–3 frases neutras |
| `uf` / `cultura_id` / `safra` | texto, nulos | filtros |
| `versao_id` ou `regra_id` | texto | ligação com o detalhe |
| `links` | lista | API de diferenças, portaria, Release |

Regras para gerar: **uma novidade por cultura × UF × portaria** (e não por linha). Mudanças só na grafia de município ou em colunas sem efeito não geram novidade, ficam só no diff.

---

## 5. Dicionários (dados curados, no Git)

Todos são CSV pequenos em `dados/curados/`, versionados no Git (o histórico do Git é o histórico do dicionário) e publicados como JSON pela API.

### 5.1 `cultura` — ID estável do projeto

| Campo | Exemplo | Observação |
|---|---|---|
| `cultura_id` (PK) | `milho-1a-safra` | slug minúsculo, sem acento, **nunca muda** |
| `nome` | `Milho 1ª Safra` | rótulo atual |
| `grupo` | `milho` | para busca ampla (`cultura=milho` → todas as de milho) |
| `tipo_safra` | `1a_safra` \| `2a_safra` \| `inverno` \| `perene` \| `olericola` \| `sem_safra` | |
| `na_api` | `true` | escopo da API no MVP (soja, milhos) |

### 5.2 `cultura_safra` — tabela de equivalência

Liga o que veio na fonte ao ID estável. Resolve renomeações (`Trigo Irrigado` 2020/21 → `Trigo` + Irrigado 2025/26).

| Campo | Exemplo |
|---|---|
| `safra` | `2020-2021` |
| `cod_cultura` | `12017100000051` |
| `nome_cultura_original` | `Trigo Irrigado` |
| `cultura_id` | `trigo` |
| `manejo_implicito` | `irrigado` (nulo se não estiver no nome) |
| `clima_implicito` | nulo (ex.: `semiarido` para `Mamona Semi-árido Sequeiro`) |
| `certeza` | `oficial` \| `inferido` |
| `fonte` | "nome na tábua; equivalência baseada na agrobr (MIT) e conferida pelo especialista-agro em AAAA-MM-DD" |

O pipeline **falha** se aparecer combinação `safra + cod_cultura + nome` que não está nesta tabela e a cultura for do escopo da API; para as demais culturas, registra `cultura_id = null` e abre issue.

### 5.3 `codigo` — códigos da tábua

Uma tabela para todas as dimensões:

| `dimensao` | `codigo` | `rotulo` | `certeza` | `fonte` |
|---|---|---|---|---|
| `solo` | `1` | Tipo 1 (arenoso) | oficial* | dicionário 2026 (trecho em buscador) + IN 2/2008 |
| `solo` | `13` | AD3 | oficial* | dicionário 2026 + IN SPA/MAPA 1/2022 |
| `ciclo` | `21` | Grupo II | inferido | dicionário 2026 (trecho); correspondência código a código não confirmada |
| `clima` | `0` | Não se aplica | oficial | dados |
| `manejo` | `1` | Sequeiro | oficial | dados (`Nome_Outros_Manejos`) |
| `nm` | `2` | NM2 (equivale ao ZARC tradicional) | oficial | Portaria SPA/MAPA 205/2026 |
| `risco` | `0` | semeadura não indicada | oficial | Portaria 205/2026, item 1.6 |

\* "oficial" só depois de conferido com documento primário; até lá, `inferido`. A API devolve `certeza` junto do rótulo.

Também ficam aqui: `vigente_desde`/`vigente_ate` (se um código mudar de significado) e `observacao`.

### 5.4 `municipio`

| Campo | Exemplo | Observação |
|---|---|---|
| `ibge` (PK) | `4113700` | |
| `nome` | `Londrina` | nome **oficial do IBGE** |
| `uf` | `PR` | |
| `tipo` | `municipio` \| `area_nao_municipal` | `4300001`, `4300002` = lagoas do RS |
| `nome_area` | `Lagoa dos Patos` **[validar agro]** | só para não municipais |
| `meso_antiga`, `micro_antiga` | | do IBGE, para casar com `Cod_Meso`/`Cod_Micro` |
| `atualizado_em` | | coleta da API de Localidades |

`municipio_grafia` (para busca e auditoria): `ibge`, `grafia` (`Anhangüera`), `origem` (`tabua_zarc` \| `portaria_sda_1579`), `normalizada` (sem acento, minúscula). As 67 grafias divergentes da tábua e as variantes das portarias ("PauD'Arco", "Itú") entram aqui.

### 5.5 `portaria`

| Campo | Exemplo | Observação |
|---|---|---|
| `portaria_id` (PK) | `spa-2026-205` | `{orgao}-{ano}-{numero}`; se não der para extrair, hash do texto original |
| `texto_original` | `Port.205_de_30-06-2026` | uma portaria pode ter várias grafias → tabela `portaria_grafia` |
| `orgao` | `SPA/MAPA` | |
| `numero` | `205` | |
| `ano` | `2026` | a numeração reinicia por ano civil |
| `data_tabua` | `2026-06-30` | a data escrita na coluna `Portaria` da tábua; **não dizer se é assinatura ou publicação** (na maioria dos casos conferidos é a do DOU, mas varia — docs/agro/revisao-culturas.md) |
| `data_assinatura` | `2026-06-30` \| nulo | só quando conferida na própria portaria |
| `data_publicacao_dou` | `2026-07-03` \| nulo | só quando conferido no DOU (futuro INLABS) |
| `retificacao` | `0`, `1`, `2` | quando houver indício (`.ret`, `.ret2`) |
| `url_pdf` | nulo no MVP | preenchido quando mapeado |
| `parse_ok` | `true` | `false` = formato irregular não reconhecido (fica só o original) |

### 5.6 `metodologia` (por cultura × safra)

| Campo | Exemplo |
|---|---|
| `cultura_id`, `safra` | `milho-1a-safra`, `2026-2027` |
| `solo_sistema` | `AD` |
| `tem_nm` | `false` |
| `normas` | `["IN SPA/MAPA 1/2022", "NT 21/2026"]` |
| `comparavel_com_safra_anterior` | `false` |
| `nota` | "Milho passou de Tipo 1–3 para AD1–AD6; não existe correspondência entre os sistemas." |

A API usa isso para **avisar** quando alguém compara safras com metodologias diferentes.

---

## 6. Regras estaduais (e federais)

Segue o formato de `docs/agro/regras-estaduais.md` §4, com três ajustes de modelagem:
1. a **norma** vira entidade própria (várias regras citam a mesma portaria);
2. os **municípios** viram uma tabela de ligação (para responder "o que vale neste município");
3. a **revisão** vira campos obrigatórios verificados pelo CI.

### 6.1 Arquivo-fonte (YAML no Git, um por regra ou por norma)

`dados/regras/2026-2027/PR/soja-vazio-PR-II-2026-2027.yaml`

```yaml
id: soja-vazio-PR-II-2026-2027
esfera: federal
uf: PR
orgao: MAPA/SDA
orgao_fiscalizador: ADAPAR
cultura: soja
praga_alvo: Phakopsora pachyrhizi
tipo_regra: vazio_sanitario
inicio: 2026-06-02
fim: 2026-08-31
safra: 2026-2027
regiao_nome: Região II
municipios_ibge: [4113700, 4115200]   # lista completa na versão real
municipios_texto_original: "Abatiá, Alvorada do Sul, …"   # trecho literal da nota de rodapé
excecoes_area: null
descricao: Proibido manter plantas vivas de soja em qualquer fase.
norma: sda-2026-1579
link_oficial: https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654
link_copia:
  - https://www.cidasc.sc.gov.br/defesasanitariavegetal/files/2026/05/PORTARIA-SDA_MAPA-No-1.579-DE-9-DE-ABRIL-DE-2026.pdf
vigencia: {status: vigente, revogada_por: null}
confianca: oficial_verificado
coletado_em: 2026-12-02
revisado_por: juanalemau
revisado_em: 2026-12-05
hash_fonte: sha256:…
trecho_literal: "PR – Região II … 02/06/2026 a 31/08/2026"
```

`dados/regras/normas/sda-2026-1579.yaml`

```yaml
id: sda-2026-1579
tipo: Portaria
numero: "1.579"
orgao: SDA/MAPA
data_assinatura: 2026-04-09
data_publicacao: 2026-04-10
veiculo: DOU, Seção 1, Ed. 68, p. 4
link_oficial: https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654
relacionadas:
  - {relacao: base, norma: sda-2024-1124}
```

`revisado_por` guarda o **usuário do GitHub** (dado público do projeto), nunca nome completo nem e-mail.

### 6.2 Tabelas geradas

**`norma`**: `id`, `tipo`, `numero`, `orgao`, `data_assinatura`, `data_publicacao`, `veiculo`, `link_oficial`, `link_copia[]`, `hash_fonte`.
**`norma_relacao`**: `norma_id`, `relacao` (`base` \| `revoga` \| `altera` \| `retifica` \| `regulamenta`), `outra_norma_id`.
**`regra`**: todos os campos do YAML exceto as listas de municípios; `norma_id` (FK).
**`regra_municipio`**: `regra_id`, `ibge`, `origem` (`lista` \| `todos_da_uf` \| `demais_municipios`).

- `municipios_ibge: todos` → o gerador expande para todos os municípios da UF.
- "Demais municípios" (ex.: SC Região II) → o gerador calcula **UF menos as outras regiões** e confere que cada município da UF caiu em **exatamente uma** região.
- `excecoes_area` (distritos do PA) fica como texto e aparece na resposta da API com aviso.

### 6.3 Validações do CI (bloqueiam o merge)

| Validação | Regra |
|---|---|
| Esquema | JSON Schema; datas completas `AAAA-MM-DD` |
| Fonte | `link_oficial` obrigatório; `norma` existente |
| Revisão | `confianca = oficial_verificado`, `revisado_por` e `revisado_em` preenchidos |
| Duração | vazio soja ≥ 90 dias (Portaria SDA 1.124/2024, art. 6º, §3º); vazio feijão ≥ 30 dias (Portaria SDA 1.107/2024) |
| Coerência | vazio e calendário da mesma UF/região não se sobrepõem; `inicio ≤ fim` |
| Cobertura | todo município da lista tem código IBGE válido e é da UF; regiões da mesma UF não se sobrepõem |
| Federal × estadual | regra estadual com datas diferentes da federal da mesma UF/cultura/safra → **falha**, a não ser que tenha `divergencia_justificada` com explicação |
| ID | único e estável; mudar dados de uma regra publicada exige nova `vigencia` (a antiga vira `revogada`/`substituida`), nunca sobrescrever |

### 6.4 Histórico das regras

Cada regra publicada nunca é apagada. Se a norma for retificada: nova regra com novo `id` (sufixo `-r1`), a antiga recebe `vigencia.status = substituida` e `substituida_por`. O Git guarda quem mudou e quando; o feed recebe `regra_alterada`.

---

## 7. Fatias da API (formato no R2)

### 7.1 Organização

```
atual.json                                   ponteiro: versão no ar de cada tábua
status.json                                  última verificação, última mudança
zarc/{safra}/{versao_id}/{ibge}.json         fatia: soja + milho do município na safra
zarc/{safra}/{versao_id}/_indice.json        culturas e municípios presentes
diferencas/{versao_id}/resumo.json
diferencas/{versao_id}/{uf}.json             detalhe por UF (paginável)
dicionarios/{nome}.json
regras/{safra}.json  ·  regras/por-municipio/{ibge}.json
novidades/feed.json  ·  novidades/feed.atom
versoes.json
estado/fontes.json                           uso interno do pipeline (hashes, ETags)
```

Número de fatias: no máximo cerca de 5.571 municípios × 11 safras ≈ 61 mil arquivos. Só a safra que mudou é regravada (cerca de 5,6 mil escritas por mudança).

### 7.2 Fatia por município (compacta)

```json
{
  "v": 1,
  "versao": "2026-2027@2026-11-27.80ceb726",
  "ibge": 4113700, "uf": "PR", "municipio": "Londrina",
  "culturas": {
    "milho-1a-safra": {
      "nome_original": "Milho 1ª Safra",
      "cod_cultura": "12015080000011",
      "linhas": [
        {"c": 20, "s": 13, "m": 1, "nm": null, "cl": 0, "p": "2026-230", "r": "000000000000000000000434444433222222"}
      ]
    }
  },
  "portarias": {"2026-230": {"original": "Port.230_de_10-07-2026", "numero": 230, "data_tabua": "2026-07-10"}}
}
```

- Chaves das linhas: `c` ciclo, `s` solo, `m` manejo, `nm` nível de manejo, `cl` clima (códigos da tábua; rótulos nos dicionários), `p` portaria (`portaria_id`, ou o texto original quando não segue o padrão), `r` riscos (§3.1). Opcionais: `pt` produtividade (texto, só quando a fonte preenche) e `d` tipo de duplicata (§3.1, só quando a chave se repete).
- Só as culturas com `na_api = true` em `dados/curados/culturas.csv` (soja e os 4 milhos). `uf` e `municipio` vêm do IBGE (`municipios.csv`).
- As linhas seguem ordem fixa: a mesma versão gera sempre os mesmos bytes.
- `_indice.json` do prefixo: `{"v", "versao", "culturas": {cultura_id: linhas}, "municipios": [ibge...], "linhas"}`. É gravado **por último**; prefixo sem ele está incompleto e não vale.
- Medido na coleta de 2026-11-27: 58 mil fatias, 236 MB, mediana 3,4 KB e maior 14,6 KB (até 132 linhas por município e safra).

Chaves curtas porque o Worker tem 10 ms de CPU: ler 10–20 KB de JSON cabe com folga. A resposta pública da API usa os nomes longos (seção 8 do `plano.md`).

### 7.3 `atual.json`

```json
{
  "formato": 1,
  "gerado_em": "2026-12-05T18:19:39Z",
  "tabuas": {
    "2026-2027": {"versao": "2026-2027@2026-11-27.80ceb726", "linhas": 362503, "municipios": 5358,
                  "culturas": {"milho-1a-safra": 81717, "soja": 139791, "...": 0}}
  }
}
```

`linhas` conta só as culturas da API (as fatias), não a tábua inteira. Ordem de gravação no R2: fatias → `_indice.json` → `versoes.json` e `status.json` → `atual.json`. Limpeza depois da troca: por tábua ficam as 3 versões mais recentes do `versoes.json` (a atual nunca sai). (Exemplo da coleta de 2026-11-27, com as culturas resumidas.)

---

## 8. Exemplos de ponta a ponta

**Uma linha do CSV** (simplificada):

```
Soja;2025;2026;12016720000011;21;13;4113700;PR;Londrina;0;;1;Sequeiro;;2;002242;10;002;Port.205_de_30-06-2025;0;0;…;20;20;20;20;20;30;40;0;0;0
```

**Vira em `zarc_risco`:**

| campo | valor |
|---|---|
| `safra` | `2025-2026` |
| `cultura_id` | `soja` |
| `geocodigo` / `uf` | `4113700` / `PR` |
| `cod_ciclo` | `21` (Grupo II, inferido) |
| `cod_solo` → `solo_sistema`, `solo_classe` | `13` → `AD`, `3` |
| `cod_manejo` → `manejo_efetivo` | `1` → `sequeiro` (origem: coluna) |
| `cod_nm` | `2` |
| `portaria_id` | `spa-2025-205` |
| `riscos` | `000000000000000000000000002222234000` (36 caracteres) |

**Nova versão chega com o decêndio 32 passando de 30 para 20** → `diff_linha` tipo `alterada`, `decendios_mudados = [{n: 32, antes: 30, depois: 20}]` → `diff_resumo` soja/PR/+1 alterada → `novidade` "ZARC soja 2025/26 no PR: 1 combinação alterada (Port. 205/2025)".

(Todos os valores desta seção são ilustrativos.)

---

## 9. Pontos para o `especialista-agro` validar

1. `Cod_Ciclo` → Grupo (20 = I, 21 = II, 22 = III…).
2. `Cod_NM` vazio × `0`: os dois significam "sem NM"?
3. Valor `50` nos decêndios dos perenes: o que significa?
4. Regra para ligar data → ano-safra na checagem (onde "vira" o ano em cada cultura).
5. Fevereiro em ano bissexto: o 3º decêndio vai até 29?
6. Nome das áreas `4300001`/`4300002`.
7. Tabela de equivalência de culturas entre safras (conferir as 11 renomeações e as divisões por manejo/clima).
8. Se faz sentido unir janelas que cruzam dezembro → janeiro.
