# Revisão da tabela de culturas e das equivalências entre safras (issue #14)

O especialista-agro revisou em 02/12/2026 os arquivos `culturas.csv`, `cultura_safra.csv` e `culturas_observadas.csv`, que ficam em `dados/curados/`.

**Método.** Só entram fontes oficiais: portarias da SPA/MAPA, notas técnicas da SPA e tabelas de domínio do SICOR/Bacen. Também conferi linhas das tábuas de risco do MAPA, porque cada linha traz a portaria de origem. Quando uma linha da tábua cita uma portaria, abri essa portaria para ver o que ela aprova.

**Legenda da certeza** (a mesma de `revisao-dicionarios.md`)
- **oficial**: um documento oficial afirma isso, ou a linha da tábua cita uma portaria que afirma isso.
- **inferido**: as fontes oficiais são compatíveis com a conclusão, mas nenhuma a afirma com todas as letras.
- **sem fonte**: não achei documento.

---

## 0. Descoberta principal: o `Cod_Cultura` é o código de empreendimento do SICOR (Bacen)

O `Cod_Cultura` da tábua é o **`CD_EMPREENDIMENTO` do SICOR**, o sistema de operações de crédito rural e Proagro do Banco Central. O Bacen publica a tabela de empreendimentos como tabela de domínio, em CSV aberto: [Empreendimento.csv](https://www.bcb.gov.br/htms/sicor/Empreendimento.csv). A página que lista essas tabelas é [Tabelas do crédito rural e do Proagro](https://www.bcb.gov.br/estabilidadefinanceira/tabelas-credito-rural-proagro) e as colunas estão descritas no [Manual de dados complementares do SICOR, v9](https://www.bcb.gov.br/htms/sicor/manualDadosComplementaresSicor_V9.pdf). Consultei tudo em 02/12/2026.

**Todos os códigos de 2016/17 a 2026/27 que conferi estão nessa tabela.** A única exceção é o `10000000000001` (Forrageira Pecuária), que parece ser um código do próprio MAPA. Cada linha da tabela informa, em colunas separadas: finalidade, atividade, modalidade, produto, variedade, **cesta de safras**, **zoneamento** e **consórcio**. Exemplos:

| Cod_Cultura | Produto / variedade (SICOR) | Cesta de safras | Zoneamento | Consórcio | Vigência no SICOR |
|---|---|---|---|---|---|
| 12016720000011 | Soja | Safra de Verão (1ª Safra) | Zoneado | Não consorciado | desde 01/07/2006 |
| 12015080000011 | Milho | Safra de Verão (1ª Safra) | Zoneado | Não consorciado | desde 12/02/1996 |
| 12015080000021 | Milho | Safrinha (2ª Safra) | Zoneado | Não consorciado | desde 12/12/2003 |
| 12015080000811 | Milho | Safra de Verão (1ª Safra) | Zoneado | **Consorciado** | desde 10/02/2020 |
| 12015080000821 | Milho | Safrinha (2ª Safra) | Zoneado | **Consorciado** | desde 01/12/2009 |
| 12013560000011 | Feijão | Safra de Verão (1ª Safra) | Zoneado | Não consorciado | desde 12/02/1996 |
| 12013560093041 | Feijão / Caupi (macaçar) | Fruticultura / Olericultura | Zoneado | Não consorciado | desde 12/12/2003 |
| 12014720000011 | Mamona | Safra de Verão (1ª Safra) | Zoneado | Não consorciado | desde 14/08/2020 |
| 12014720000041 | Mamona | Fruticultura / Olericultura | Zoneado | Não consorciado | desde 01/07/2005 |
| 12011860000031 | Canola | Safra de Inverno (3ª Safra) | Zoneado | Não consorciado | desde 29/04/2008 |
| 13121580048001 | Café / Arábica (Investimento, formação de culturas perenes) | Ano Civil / Ano de Exploração | Zoneado | Não consorciado | desde 27/10/2021 |

### Os dois últimos dígitos (pergunta 2)

Os valores dos dois últimos dígitos batem, um a um, com as tabelas de domínio [CestaSafras.csv](https://www.bcb.gov.br/htms/sicor/CestaSafras.csv) e [Zoneamento.csv](https://www.bcb.gov.br/htms/sicor/Zoneamento.csv). O antepenúltimo dígito bate com [Consorcio.csv](https://www.bcb.gov.br/htms/sicor/Consorcio.csv).

| Posição | Significado | Valores |
|---|---|---|
| 12º dígito | Consórcio | `0` não consorciado · `8` consorciado · `4` não se aplica |
| 13º dígito | Cesta de safras | `0` ano civil / ano de exploração · `1` safra de verão (1ª safra) · `2` safrinha (2ª safra) · `3` safra de inverno (3ª safra) · `4` fruticultura / olericultura · `5` irrigadas |
| 14º dígito | Zoneamento | `1` zoneado · `2` não zoneado · `3` laudo da ATER · `8` não se aplica |

Na tábua, então:
- `11` = verão (1ª safra), zoneado
- `21` = safrinha (2ª safra), zoneado
- `31` = inverno, zoneado
- `41` = "fruticultura / olericultura", zoneado
- `51` = irrigadas, zoneado
- `01` = ano civil, zoneado (café implantação)

O último dígito é sempre `1` na tábua, e isso faz sentido: a tábua só tem empreendimentos zoneados.

**Certeza.**
- **Oficial:** o significado de cada código. Ele vem da linha do próprio código na tabela Empreendimento.
- **Inferido (forte):** a regra "posição do dígito → campo". Nenhum documento do Bacen descreve a composição do código, mas os valores batem em todos os códigos conferidos. O mesmo vale para o começo do código: 1º dígito = atividade (`1` agrícola); 2º = finalidade (`2` custeio, `3` investimento, conforme [Finalidade.csv](https://www.bcb.gov.br/htms/sicor/Finalidade.csv)); 3º–4º = modalidade (`01` lavoura, `12` formação de culturas perenes, conforme [Modalidade.csv](https://www.bcb.gov.br/htms/sicor/Modalidade.csv)); 5º–8º = produto; 9º–11º = variedade. Isso explica por que as perenes "Implantação" começam com `1312` (investimento) e as "Produção" com `1201` (custeio).

**Cuidado:** a cesta é uma **categoria administrativa do crédito rural**, e não uma época agronômica. O feijão caupi e a "Mamona" (`041`) caem na cesta "Fruticultura / Olericultura", embora sejam lavouras anuais publicadas nos arquivos de ano-safra.

**Outras evidências oficiais que a tabela traz:**
- O Bacen encerrou os empreendimentos "Irrigadas" (`…051`) em 30/06/2023 (soja, milho e feijão) e em 30/06/2024 (arroz, aveia e cevada). Isso combina com a mudança vista na tábua, em que o sufixo `051` desaparece e o manejo vira coluna (`Nome_Outros_Manejos`). O trigo irrigado (`12017100000051`) continua sem data de fim no SICOR, mas também sumiu da tábua a partir de 2024/25.
- Existem códigos zoneados no SICOR que **nunca apareceram na tábua**, como soja safrinha (`12016720000021`), soja inverno (`…031`), milho inverno (`12015080000031`) e milho pipoca (`12015080244011`). Vários foram encerrados em 28/10/2026. A regra do pipeline (falhar quando surgir combinação nova numa cultura do escopo) cobre esse risco.

---

## 1. Soja e milho (critério de pronto)

### 1.1 "Milho" (`12015080000011`, 2017/18 a 2023/24) = Milho 1ª Safra: **correto e oficial**

| Prova | O que mostra |
|---|---|
| SICOR, tabela Empreendimento | `12015080000011` = Milho, **Safra de Verão (1ª Safra)**, zoneado, não consorciado. É o mesmo código que passa a se chamar "Milho 1ª Safra" na tábua 2024/25. |
| Tábua 2019/20, linha de Brasília/DF | cita `port.43_12-07-2019`. A [Portaria SPA/MAPA nº 43, de 01/07/2019](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-2019-2020/distrito-federal-df/port-no-43-milho-1a-safra-df-ret.pdf) diz no art. 1º: "Zoneamento Agrícola de Risco Climático para a cultura de **milho 1ª safra** no Distrito Federal, ano-safra 2019/2020". |
| Tábua 2022/23, linha de Brasília/DF | cita `Port.171_de_25-05-2022`. A Portaria 156/2023 (linha abaixo) revoga a 171/2022 e diz que ela "aprovou o ZARC para a cultura do **milho 1ª safra** no Distrito Federal, ano-safra 2022/2023". |
| Tábua 2023/24, linha de Brasília/DF | cita `Port.156_de_19-05-2023`. A [Portaria SPA/MAPA nº 156, de 18/05/2023](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/distrito-federal/PORTN156MILHO1SAFRADF.ret.pdf) (DOU de 19/05/2023) "Aprova o ZARC para a cultura do **milho 1ª safra** no Distrito Federal, ano-safra 2023/2024". |
| Contagem de linhas | "Milho" 2023/24 e "Milho 1ª Safra" 2024/25 têm o mesmo número de linhas (43.205). |
| O próprio MAPA, nas safras antigas | De 2019/20 a 2023/24, o mesmo arquivo trazia "Milho" ao lado de "Milho **1ª Safra** consorciado com Braquiária". "Milho" sem número era o par solteiro do consórcio de 1ª safra. |

**Conclusão:** manter `milho-1a-safra` e mudar a certeza para **oficial** nas 7 linhas.

### 1.2 Consórcio com braquiária: **manter como culturas separadas** (como já está)

Motivos, todos oficiais:
1. **É um ZARC próprio, com portaria própria.** Exemplo: a [Portaria SPA/MAPA nº 263, de 30/06/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/sao-paulo/POA7561.PDF) (DOU de 14/07/2026) "Aprova o ZARC para a cultura do **milho consorciado com braquiária - 1ª safra** no estado de São Paulo, ano-safra 2026/2027". O milho solteiro tem outra portaria. Os critérios de risco também são próprios: o anexo avalia a braquiária como forrageira de dupla finalidade (itens 1.5 a 1.7). Os períodos indicados não são os mesmos do milho solteiro.
2. **É outro empreendimento no crédito rural.** O SICOR usa `…811` e `…821` com "Consorciado". O banco registra o código do consórcio na operação de custeio e no Proagro.
3. **Separar evita erro grave na API.** Quem pergunta por `milho-1a-safra` não pode receber a janela do consórcio, nem o contrário.

**O que acrescentar (opcional):** uma coluna `consorcio` (`true`/`false`) em `culturas.csv`, para filtrar. Os IDs atuais continuam como estão. O `grupo = milho` já junta tudo na busca ampla.

### 1.3 O que mais vale registrar sobre soja e milho

1. **A data na coluna `Portaria` da tábua costuma ser a da publicação no DOU, e não a da assinatura.** Conferi 5 casos e em 4 deles a data da tábua é a do DOU:

   | Portaria | Assinatura | DOU | Data na tábua |
   |---|---|---|---|
   | 156/2023 | 18/05/2023 | 19/05/2023 | 19-05-2023 |
   | 14/2024 | 01/04/2024 | 04/04/2024 | 04-04-2024 |
   | 339/2025 | 04/06/2025 | 12/06/2025 | 12-06-2025 |
   | 263/2026 | 30/06/2026 | 14/07/2026 | 14-07-2026 |
   | 43/2019 | 01/07/2019 | não confirmado | 12-07-2019 |

   O `fontes.md` registra a 205/2026 com a data de assinatura na tábua. Ou seja, **o significado da data muda de caso para caso**. O campo `data_assinatura` do modelo de dados (seção 5.5, "é o que vem na tábua") está errado. Sugestão: renomear para `data_tabua`, sem afirmar o que ela é, e preencher `data_assinatura` e `data_publicacao_dou` só a partir da portaria.
2. **Risco 50 nos consórcios.** A Portaria 263/2026 (item 1.8) classifica o risco em "20%, 30%, 40% e **>40% ou inviável**". Isso reforça a leitura "risco 50 = acima de 40%, semeadura não indicada", registrada em `revisao-dicionarios.md` para o Milho 2ª Safra consorciado de 2019/20.
3. **Irrigado.** O ZARC do consórcio "está direcionado ao cultivo de sequeiro". As lavouras irrigadas "não estão restritas aos períodos de semeadura indicados" (Portaria 263/2026, item 1.18). A API deve repetir esse aviso: a tábua de milho só traz Sequeiro.
4. **Mudanças de metodologia que a tabela `metodologia` precisa marcar** (`comparavel_com_safra_anterior = false`):
   - soja em 2023/24 (Tipo 1–3 → AD1–AD6);
   - soja NM em MS, PR, RS e SC em 2026/27;
   - milho 1ª e 2ª safra e consórcios em 2026/27 (6 ADs, [NT 21/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf)).
5. **Não achei outros problemas nos nomes e códigos de soja e milho.** A soja tem um único código em todas as safras. O milho tem 4 códigos, estáveis desde 2019/20.

---

## 2. `tipo_safra`

### 2.1 Feijão caupi e mamona como `1a_safra`: **aceitável, mas sem fonte oficial**

- Nenhum dos dois tem par "2ª Safra" no ZARC. As portarias são de cultura única por ano-safra. Exemplos:
  - [Portaria SPA/MAPA nº 263, de 28/05/2025](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/bahia-ba/PORTN263FEIJOCAUPIBA.pdf): "cultura do feijão caupi no estado da Bahia, ano-safra 2025/2026";
  - [Portaria SPA/MAPA nº 339, de 04/06/2025](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/bahia-ba/PORTN339MAMONABA.pdf): "cultura da mamona no estado da Bahia, ano-safra 2025/2026".
- No SICOR, o caupi e a "Mamona" (`041`) estão na cesta "Fruticultura / Olericultura", e a "Mamona" semiárido (`011`) está na cesta "Safra de Verão". Como já dito, a cesta é uma categoria administrativa.
- **Recomendação:** manter `1a_safra`, entendido como "safra principal / única do ano-safra". Para que isso não pareça regra oficial, convém registrar o critério na documentação do dicionário. Se o Juan preferir precisão, a alternativa é criar o valor `safra_unica`, que serviria também para algodão, amendoim e girassol. **Decisão de escopo do Juan.**

### 2.2 Canola como `inverno`: **inconsistente com o resto da tabela**

- O SICOR classifica a canola como "Safra de Inverno (3ª Safra)". Agronomicamente, `inverno` está certo.
- **Só que hoje o MAPA publica a canola como cultura "sem ano-safra definido".** Desde as Portarias SPA/MAPA 16, 17 e 26, de 14/01/2025 (citadas nas linhas da tábua), ela está no arquivo "SEM SAFRA", com 6 ADs e um recorte "Tropical" irrigado (MG, SP). Antes disso, ela aparecia só na tábua 2023/24 (Portaria 237, de 11/06/2024, solo Tipo 1–3).
- Centeio, triticale e grão-de-bico também são cesta 3 (inverno) no SICOR e estão como `sem_safra` em `culturas.csv`. O milheto (cesta 2) e o gergelim (cesta 1) também estão como `sem_safra`.
- **Recomendação:** adotar um critério único: **`tipo_safra` = onde o MAPA publica a cultura hoje** (perene, olerícola ou sem safra); nas culturas de ano-safra, vale a cesta do SICOR. Com esse critério, **canola → `sem_safra`**. A outra opção é passar centeio, triticale e grão-de-bico para `inverno`, mas aí o campo deixaria de dizer em que arquivo procurar. **Decisão do Juan.**

---

## 3. Mamona: **uma cultura só (`mamona`), com clima como atributo. Concordo.**

A prova é oficial. A [Portaria SPA/MAPA nº 339/2025](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/bahia-ba/PORTN339MAMONABA.pdf) aprova **um** ZARC, "para a cultura da mamona". As linhas `011` e `041` da tábua 2025/26 na Bahia citam a mesma portaria. No item 5, ela ensina a consultar: "Cultura: 'Mamona'; … Clima: Selecionar o clima desejado entre 'Não se aplica' ou 'Semiárido'". A nota técnica da portaria explica: "O Zarc Mamona Semiárido se diferencia do Zarc Mamona por admitir uma disponibilidade hídrica muito mais baixa no período produtivo, o que pressupõe produtividades esperadas igualmente mais baixas", adequado aos sistemas tradicionais do semiárido.

**Armadilhas para a API:**
1. **O clima é uma escolha de sistema de produção, e não um recorte geográfico.** A portaria manda o usuário "selecionar o clima desejado". Por isso, a API **não pode juntar** os dois recortes numa só janela. Consulta de `mamona` sem `clima` deve devolver os dois, cada um identificado.
2. **No crédito rural os códigos são diferentes.** No SICOR, `12014720000011` é cesta "Safra de Verão" e `12014720000041` é cesta "Fruticultura/Olericultura", e o banco registra um ou outro. Logo, cada registro da API deve trazer o `cod_cultura` original. O modelo de dados já prevê isso.
3. A linha antiga "Mamona Semi-árido Sequeiro" (`011`, 2020/21 a 2023/24) leva `clima_implicito = semiarido` e `manejo_implicito = sequeiro`. Isso está certo. O código `011` foi criado no SICOR em 14/08/2020, o que bate com a primeira safra em que ele aparece (2020/21).

Certeza: passa a **oficial**.

---

## 4. "Feijão 1ª Safra" → `feijao`: **correto e oficial, com um aviso de metodologia**

| Prova | O que mostra |
|---|---|
| SICOR | `12013560000011` = Feijão, **Safra de Verão (1ª Safra)**, zoneado. |
| Tábua 2024/25 (Bahia) | linhas com o nome "Feijão" citam `Port.14_de_04-04-2024`. A [Portaria SPA/MAPA nº 14, de 01/04/2024](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/bahia/PORTN14FEIJO1SAFRABA.pdf) "Aprova o ZARC para a cultura do **Feijão 1ª Safra** no estado da Bahia, ano-safra 2024/2025". Ou seja, em 2024/25 o MAPA só encurtou o nome na tábua. |
| Contagem de linhas | "Feijão 1ª Safra" 2023/24 e "Feijão" 2024/25 têm o mesmo número de linhas (36.234). |

**Aviso: a partir de 2025/26, o mesmo código passou a cobrir outro zoneamento.** A [Nota Técnica nº 4/2025/CGRA/DEGER/SPA/MAPA](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2024/NotaTcnica4FeijoSequeiroeIrrigado.pdf) (assinada em 03 e 04/04/2025) autoriza as portarias do "**Feijão de Sequeiro e Feijão Irrigado**, ano-safra 2025/2026", com novo estudo da Embrapa (dados de 1992 a 2022, classes AD). Exemplo: a [Portaria SPA/MAPA nº 37, de 04/04/2025](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/rio-de-janeiro-rj/PORTN37FEIJOSEQUEIRORJ.pdf) (DOU de 11/04/2025) aprova o ZARC "para a cultura do feijão, em sistema de cultivo de sequeiro", com o modelo CROPGRO-Drybean, 2 grupos e 6 ADs. O nome da portaria já não diz "1ª safra".

Na prática, o "Feijão" de sequeiro continua sendo a safra principal. No PR, por exemplo, a janela vai de setembro a dezembro, e o "Feijão 2ª Safra" (`021`) continua separado, com portaria própria (ex.: Portaria 250/2025 PR). O `cultura_id = feijao` está certo. Mas:
- é preciso marcar **2025/26 como não comparável** com 2024/25 na tabela `metodologia`;
- o nome "Feijão" (sem "1ª Safra") em `culturas.csv` está certo, porque ele agora inclui o irrigado;
- `tipo_safra = 1a_safra` continua aceitável (mesmo critério do item 2.1). Vale observar que o irrigado tem janelas no ano todo.

---

## 5. Grupos

| Caso | Situação | Recomendação |
|---|---|---|
| **Citros** (laranja, lima, limão, pomelo, tangerina, toranja) | cada um está no próprio grupo | **Juntar em `grupo = citros`.** É um só estudo, o "Zoneamento Agrícola de Risco Climático dos citros" ([Embrapa, Documentos 255](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1157512/1/SerieDocumentos255-Alecio-AINFO.pdf)), publicado numa portaria por UF que cobre todas as espécies. Na tábua, Laranja Produção e Tangerina Produção de SP citam a mesma `Port.46_de_15-04-2021`. Os grupos de cultivares (I a V) são definidos juntos para todas as espécies (`revisao-dicionarios.md`, item 1). Os `cultura_id` não mudam. |
| **Feijão caupi** | grupo próprio `feijao-caupi` | **Manter separado.** É outra espécie (*Vigna unguiculata*, segundo a Portaria 263/2025; o feijão comum é *Phaseolus vulgaris*, segundo a Portaria 37/2025), com ZARC, portaria e grupos de cultivares próprios. Quem busca "feijão" quase sempre quer o feijão comum, e misturar as janelas confundiria o usuário. Contraponto oficial: no SICOR o caupi é a **variedade** "CAUPI (MACAÇAR)" do produto FEIJÃO. Se o Juan quiser que `cultura=feijao` traga também o caupi, basta mudar o grupo para `feijao`. **Decisão do Juan.** |
| Pêssego e nectarina | grupos separados | Manter. As portarias são conjuntas (ex.: "pêssego e nectarina", MG e SP), mas as espécies e os produtos são diferentes. Baixa prioridade. |
| Demais grupos (milho, sorgo, trigo, cevada, banana, cacau, café, macaúba, uva, cebola, batata, cana) | coerentes | Nenhuma alteração. |

---

## 6. Outras armadilhas para o modelo de dados

1. **Uma mesma cultura aparece em ano-safra e em "sem safra".** O `Arroz` (`12010900000011`) aparece nos arquivos de ano-safra e também no arquivo "SEM SAFRA" (Irrigado, clima Tropical). A canola também aparece nos dois (2023/24 e "SEM SAFRA"). Quem consultar `arroz` com `safra=2026-2027` não vai achar o arroz irrigado tropical. A API deve avisar quando houver linhas da mesma cultura em "SEM SAFRA".
2. **O código só identifica a cultura junto com o clima e o manejo.** Em 2025/26, a mamona tem dois códigos na mesma portaria, e o arroz, o trigo e o feijão têm um código para os dois manejos. A chave natural já inclui `cod_cultura`, `cod_manejo` e `cod_clima`; manter assim.
3. **Fonte complementar sugerida.** Vale guardar em `dados/curados/` uma cópia, com data e hash, das colunas relevantes da tabela Empreendimento do SICOR para os códigos presentes na tábua (código, produto, variedade, cesta, consórcio, zoneamento, vigência). Ela é a fonte oficial do significado do `Cod_Cultura` e pode alimentar uma coluna `cesta_sicor` em `cultura_safra.csv`.

---

## 7. Alterações propostas

### `cultura_safra.csv`
O texto de `fonte` está escrito sem vírgulas para dispensar aspas no CSV.

| Linha(s) do arquivo | Registro | Campo → valor novo |
|---|---|---|
| 10, 20, 32, 53, 76, 102, 130 | Milho (`12015080000011`), 2017/18 a 2023/24 | `certeza` → `oficial`; `fonte` → `SICOR/Bacen tabela Empreendimento: 12015080000011 = Milho Safra de Verão (1ª Safra) zoneado; Portarias SPA/MAPA 43/2019 e 156/2023 (milho 1ª safra DF) citadas nas linhas da tábua` |
| 29, 48, 70, 96, 124 | Feijão 1ª Safra (`12013560000011`), 2019/20 a 2023/24 | `certeza` → `oficial`; `fonte` → `SICOR/Bacen tabela Empreendimento: 12013560000011 = Feijão Safra de Verão (1ª Safra) zoneado; Portaria SPA/MAPA 14/2024 (feijão 1ª safra BA) citada nas linhas 'Feijão' de 2024/25` |
| 148, 171, 194 | Feijão (`…011`), 2024/25 a 2026/27 | `observacao` → `desde 2025/26 o código cobre o ZARC feijão de sequeiro e irrigado (NT 4/2025 SPA; ex. Portaria SPA/MAPA 37/2025): novo estudo com 6 ADs; não comparável com 2024/25` (na linha 148, de 2024/25, basta a primeira parte, como aviso) |
| 51, 74, 100, 128 | Mamona Semi-árido Sequeiro (`12014720000011`), 2020/21 a 2023/24 | `certeza` → `oficial`; `fonte` → `Portaria SPA/MAPA 339/2025 (mamona BA) item 5: cultura Mamona com clima Semiárido; mesmo Cod_Cultura; SICOR 12014720000011 = Mamona` |
| 152, 175, 198 | Mamona (`…011`), 2024/25 a 2026/27 | `observacao` → `Zarc Mamona Semiárido (Nome_Clima); é escolha de sistema de produção e não recorte geográfico (Portaria SPA/MAPA 339/2025)` |

### `culturas.csv`
| Linha(s) do arquivo | cultura_id | Campo → valor novo | Depende de decisão? |
|---|---|---|---|
| 30 | canola | `tipo_safra` → `sem_safra` | sim (critério do item 2.2) |
| 44, 45 | laranja-implantacao, laranja-producao | `grupo` → `citros` | recomendado |
| 46, 47 | lima-implantacao, lima-producao | `grupo` → `citros` | recomendado |
| 48, 49 | limao-implantacao, limao-producao | `grupo` → `citros` | recomendado |
| 80, 81 | pomelo-implantacao, pomelo-producao | `grupo` → `citros` | recomendado |
| 88, 89 | tangerina-implantacao, tangerina-producao | `grupo` → `citros` | recomendado |
| 91, 92 | toranja-implantacao, toranja-producao | `grupo` → `citros` | recomendado |

Sem alteração: soja, os 4 milhos, feijao, feijao-2a-safra, feijao-caupi (grupo e `tipo_safra`) e mamona.

### Documentos (fora dos CSVs)
- `docs/agro/fontes.md`, coluna `Cod_Cultura`: trocar "Não confirmado" por "código de empreendimento do SICOR/Bacen; 12º–14º dígitos = consórcio, cesta de safras e zoneamento" e citar a tabela Empreendimento. Tirar esse item da lista "Não confirmado".
- `docs/arquitetura/modelo-de-dados.md` §5.5: `data_assinatura` não é o que vem na tábua (item 1.3).

---

## Não confirmado
- A regra posicional completa do código (do 1º ao 11º dígito). Os valores batem, mas o Bacen não publica a composição.
- Por que o caupi e a mamona `041` estão na cesta "Fruticultura / Olericultura".
- A data de publicação no DOU da Portaria 43/2019.
- O código `10000000000001` (Forrageira Pecuária), que não está no SICOR.

## Fontes
- SICOR/Bacen, tabela Empreendimento: <https://www.bcb.gov.br/htms/sicor/Empreendimento.csv> (consultada em 02/12/2026)
- SICOR/Bacen, Cesta de Safras: <https://www.bcb.gov.br/htms/sicor/CestaSafras.csv> · Zoneamento: <https://www.bcb.gov.br/htms/sicor/Zoneamento.csv> · Consórcio: <https://www.bcb.gov.br/htms/sicor/Consorcio.csv> · Finalidade: <https://www.bcb.gov.br/htms/sicor/Finalidade.csv> · Modalidade: <https://www.bcb.gov.br/htms/sicor/Modalidade.csv>
- Página de tabelas do crédito rural e do Proagro (Bacen): <https://www.bcb.gov.br/estabilidadefinanceira/tabelas-credito-rural-proagro>
- Manual de dados complementares do SICOR, v9: <https://www.bcb.gov.br/htms/sicor/manualDadosComplementaresSicor_V9.pdf>
- Portaria SPA/MAPA nº 43, de 01/07/2019 (milho 1ª safra, DF, 2019/20): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-2019-2020/distrito-federal-df/port-no-43-milho-1a-safra-df-ret.pdf>
- Portaria SPA/MAPA nº 156, de 18/05/2023 (milho 1ª safra, DF, 2023/24): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/distrito-federal/PORTN156MILHO1SAFRADF.ret.pdf>
- Portaria SPA/MAPA nº 263, de 30/06/2026 (milho consorciado com braquiária 1ª safra, SP, 2026/27): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/sao-paulo/POA7561.PDF>
- Portaria SPA/MAPA nº 14, de 01/04/2024 (feijão 1ª safra, BA, 2024/25): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/bahia/PORTN14FEIJO1SAFRABA.pdf>
- Nota Técnica nº 4/2025/CGRA/DEGER/SPA/MAPA (feijão de sequeiro e irrigado, 2025/26): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2024/NotaTcnica4FeijoSequeiroeIrrigado.pdf>
- Portaria SPA/MAPA nº 37, de 04/04/2025 (feijão sequeiro, RJ, 2025/26): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/rio-de-janeiro-rj/PORTN37FEIJOSEQUEIRORJ.pdf>
- Portaria SPA/MAPA nº 263, de 28/05/2025 (feijão caupi, BA, 2025/26): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/bahia-ba/PORTN263FEIJOCAUPIBA.pdf>
- Portaria SPA/MAPA nº 339, de 04/06/2025 (mamona, BA, 2025/26): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2025-2026/bahia-ba/PORTN339MAMONABA.pdf>
- Nota Técnica nº 21/2026 (soja NM e milho 1ª safra em 6 ADs): <https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/notas-tecnicas-air/notas-tecnicas-2026/NotaTcnica21SojaeMilho1Safra6ADs.pdf>
- Embrapa, Documentos 255 (ZARC citros): <https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1157512/1/SerieDocumentos255-Alecio-AINFO.pdf>
- Tábua de risco do ZARC (MAPA, dados abertos): <https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico>
