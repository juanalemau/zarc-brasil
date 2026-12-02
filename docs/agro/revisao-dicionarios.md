# Revisão dos dicionários curados (issue #13)

Revisão feita pelo especialista-agro em 02/12/2026. Arquivos revisados: `codigos.csv`, `codigos_observados.csv`, `municipio_grafias.csv`, `municipios.csv` e `decendios.csv` (em `dados/curados/`).

**Como foi feito.** Só valem fontes oficiais e públicas (portarias do MAPA, instruções normativas, IBGE, Embrapa, TREs). Também comparei, linha a linha, as tábuas de risco já baixadas com as tabelas impressas nas portarias antigas, que ainda traziam a lista de municípios. Essas comparações estão descritas em cada ponto.

**O dicionário de dados oficial continua fora do ar.** O recurso no portal dá 404. A cópia no Internet Archive existe, mas não respondeu daqui. Por isso, nenhuma conclusão abaixo depende dele.

**Legenda da certeza**
- **oficial**: o documento oficial diz isso, ou a tábua bate célula a célula com a tabela de uma portaria.
- **inferido**: as fontes oficiais são compatíveis, mas nenhum documento afirma isso com todas as letras.
- **não confirmado**: não achei fonte.

---

## 1. `Cod_Ciclo` (grupo de cultivares)

### Conclusão
| Código | Significado | Certeza | Prova principal |
|---|---|---|---|
| 20 | Grupo I | **oficial** | Cevada SP: tábua 2022/23 × Portaria 361/2022, célula a célula |
| 21 | Grupo II | **oficial** | idem |
| 22 | Grupo III | **oficial** | idem |
| 24 | Grupo IV | inferido (forte) | arroz irrigado RS (4 grupos), cebola (6 grupos), citros (grupos II–V) |
| 25 | Grupo V | inferido (forte) | cebola (6 grupos), laranja (grupos II–V) |
| 26 | Grupo VI | inferido (forte) | cebola (6 grupos) |
| 13 | Perene | inferido | só aparece em culturas perenes |
| 19 | Semiperene | inferido | só aparece em cana-de-açúcar |
| 23 | não existe | não confirmado | nenhuma portaria analisada usa um código entre 22 e 24 |

### Provas
1. **20 = Grupo I, 21 = Grupo II, 22 = Grupo III (oficial).** A [Portaria SPA/MAPA nº 361, de 11/11/2022](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/2022-2023/sao-paulo-sp/port-no-361-cevada-de-sequeiro-sp.pdf) (cevada de sequeiro, SP, 2022/23) ainda traz as tabelas por município, grupo e solo. Comparei com as linhas da tábua 2022/2023, que citam essa mesma portaria:
   - **Sarapuí, Grupo I:**
     - na portaria: solo 1 com 40% no decêndio 12; solo 2 com 30% no 12 e 40% no 13; solo 3 com 20% no 12–13, 30% no 14 e 40% no 15;
     - na tábua (`Cod_Ciclo` 20): `Cod_Solo` 1 → {12: 40}; 2 → {12: 30, 13: 40}; 3 → {12–13: 20, 14: 30, 15: 40}.
     - Bate exatamente.
   - **Angatuba, Grupo II, solo 3:** a portaria dá 40% no decêndio 12, e a tábua (`Cod_Ciclo` 21, `Cod_Solo` 3) dá {12: 40}. Bate.

   Essa comparação também confirma que `Cod_Solo` 1, 2 e 3 são o "SOLO 1/2/3" da portaria (ponto 2).
2. **24 = Grupo IV.**
   - Na tábua, o código 24 só aparece em culturas cujas portarias têm quatro grupos ou mais.
   - **Arroz:** o 24 aparece **só no RS**. A [Portaria SPA/MAPA nº 66, de 14/04/2026](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/rio-grande-do-sul/PORTN62.PDF) (arroz irrigado, RS, item 1.10.3) é a única de arroz com **quatro grupos**: I ≤ 105 dias, II 106–120, III 121–135 e IV ≥ 136. As outras UFs têm três grupos e usam os códigos 20, 21 e 22.
3. **25 = Grupo V e 26 = Grupo VI.**
   - **Cebola:** a [Portaria SPA/MAPA nº 3, de 07/02/2024](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/portarias/safra-vigente/acre/PORTN3CEBOLAIRRIGADABRASIL.ret3.pdf) (cebola irrigada, Tabela 1a) define **seis grupos, I a VI**. As linhas da tábua com essa portaria usam **exatamente seis códigos: 20, 21, 22, 24, 25 e 26**. A "Cebola Plantio com Bulbinho" tem só o Grupo I (Tabela 1b) e só o código 20 na tábua.
   - **Citros:** o ZARC Citros ([Embrapa, Documentos 255](https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1157512/1/SerieDocumentos255-Alecio-AINFO.pdf)) define:
     - Grupo I: lima-ácida e limões muito precoces;
     - Grupo II: limas, laranjas, limões e tangerinas precoces;
     - Grupo III: laranjas e tangerinas precoces a meia-estação;
     - Grupo IV: laranjas e tangerinas de meia-estação a tardias;
     - Grupo V: laranjas tardias a muito tardias.

     Na tábua, os códigos batem com essa lista:

     | Cultura | Códigos na tábua | Grupos |
     |---|---|---|
     | Limão | 20, 21 | I, II |
     | Lima | 21 | II |
     | Tangerina | 21, 22, 24 | II, III, IV |
     | Laranja | 21, 22, 24, 25 | II, III, IV, V |
4. **Por que não existe 23.** Nas culturas com quatro grupos ou mais (cebola, arroz RS, citros, mamona), a sequência pula do 22 para o 24. O código 23 parece não ser usado nesse esquema, mas **nenhum documento explica o motivo** (não confirmado). Para o projeto, o que importa é que o Grupo IV é o 24.
5. **13 e 19.**
   - O 13 aparece em culturas perenes: banana, café arábica, cacau, uva, manga, mamão, mandioca, sisal, dendê, palma forrageira, oliva e caju.
   - O 19 aparece só em cana-de-açúcar.
   - Isso bate com "Perene" e "Semiperene" do trecho do dicionário 2026 que aparece em buscadores, mas não achei documento primário que afirme isso. Fica como **inferido**.
   - **Atenção:** algumas perenes usam 20 (Grupo I) em vez de 13: café canéfora, açaí, macaúba, maçã, pêssego e citros. Logo, "perene" não é sinônimo de `Cod_Ciclo` 13.

### Alterações propostas em `codigos.csv`
| dimensao,codigo | rotulo | certeza | fonte | observacao |
|---|---|---|---|---|
| ciclo,20 | Grupo I | oficial | Portaria SPA/MAPA 361/2022 (cevada sequeiro SP) comparada célula a célula com a tábua 2022/23; Portaria SPA/MAPA 3/2024 (cebola) | Também usado como grupo único em várias culturas |
| ciclo,21 | Grupo II | oficial | idem | |
| ciclo,22 | Grupo III | oficial | idem | |
| ciclo,24 | Grupo IV | inferido | Portaria SPA/MAPA 66/2026 (arroz irrigado RS, 4 grupos); Portaria SPA/MAPA 3/2024 (cebola, 6 grupos); Embrapa Documentos 255 (citros) | O código 23 não é usado; a sequência pula de 22 para 24 |
| ciclo,25 | Grupo V | inferido | Portaria SPA/MAPA 3/2024 (cebola, 6 grupos); Embrapa Documentos 255 (laranja Grupo V) | Só no arquivo de perenes |
| ciclo,26 | Grupo VI | inferido | Portaria SPA/MAPA 3/2024 (cebola, 6 grupos) | Só no arquivo de perenes (cebola) |
| ciclo,13 | Perene | inferido | Dicionário de dados 2026 (trecho em buscador) + culturas em que aparece | Nem toda perene usa 13 (ex.: café canéfora usa 20) |
| ciclo,19 | Semiperene | inferido | Dicionário de dados 2026 (trecho em buscador) + culturas em que aparece | Só cana-de-açúcar |

---

## 2. `Cod_Solo` (tipo de solo e classe de água disponível)

### Conclusão
- **1, 2 e 3 = Solo Tipo 1, Tipo 2 e Tipo 3: oficial.**
  - **Definição:** está na IN MAPA nº 2, de 09/10/2008 ([cópia do DOU no gov.br](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/INN2DE13DEOUTUBRODE2010.pdf); resumo na [Nota de Esclarecimento ZARC de 22/05/2023](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/NotadeEsclarescimentoZARC22.05.2023.pdf/@@download/file)):
    - Tipo 1: textura arenosa, de 10% a menos de 15% de argila; também entra o solo com 15% ou mais de argila se a diferença areia − argila for de 50 ou mais;
    - Tipo 2: textura média, de 15% a menos de 35% de argila, com diferença areia − argila menor que 50;
    - Tipo 3: textura argilosa, com 35% ou mais de argila.
  - **Código:** a comparação com a Portaria 361/2022 (ponto 1) mostra que `Cod_Solo` 1, 2 e 3 são o "SOLO 1, 2, 3" das tabelas da portaria.
- **11 a 16 = AD1 a AD6:**
  - **Classes: oficial.** A [IN SPA/MAPA nº 1, de 21/06/2022](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/InstruoNormativan1de21dejunhode2022site.pdf), art. 2º, define as seis classes:

    | Classe | Água disponível (mm/cm) |
    |---|---|
    | AD1 | 0,34 a menos de 0,46 |
    | AD2 | 0,46 a menos de 0,61 |
    | AD3 | 0,61 a menos de 0,80 |
    | AD4 | 0,80 a menos de 1,06 |
    | AD5 | 1,06 a menos de 1,40 |
    | AD6 | 1,40 ou mais |

  - **Ligação código → classe: inferido (forte).** Nenhuma portaria com 6 ADs traz tabela por município (elas mandam consultar o Painel), então não deu para comparar célula a célula. A ligação se apoia em dois fatos:
    - **Quem usa 11–16:** só as culturas cujas portarias usam 6 classes de AD. Exemplos: cebola (a Portaria 3/2024 cita "AD1 … AD6"), cana, macaúba, melão, tomate industrial, soja, milho e girassol (2026/27). As culturas com portaria em Tipo 1–3 (citros 2021, algodão, mamona, arroz) só têm 1–3.
    - **A ordem:** na soja 2026/27, a média de decêndios indicados por linha sobe de forma contínua do 11 para o 16: 9,3; 10,1; 10,7; 11,0; 11,2; 11,2. Os decêndios com risco de 20% sobem de 4,6 para 10,2. É o esperado se 11 é o solo com menos água (AD1) e 16 o com mais (AD6).

### Alterações propostas em `codigos.csv`
| dimensao,codigo | rotulo | certeza | fonte | observacao |
|---|---|---|---|---|
| solo,1 | Tipo 1 (textura arenosa) | oficial | IN MAPA 2/2008; Portaria SPA/MAPA 361/2022 comparada com a tábua 2022/23 | Classificação antiga em 3 tipos; não converter em AD |
| solo,2 | Tipo 2 (textura média) | oficial | idem | idem |
| solo,3 | Tipo 3 (textura argilosa) | oficial | idem | idem |
| solo,11 | AD1 | inferido | IN SPA/MAPA 1/2022 (classes); Portaria SPA/MAPA 3/2024 (6 classes); ordem 11→16 conferida nos dados | AD1 = 0,34 a menos de 0,46 mm/cm (menos água) |
| solo,12 | AD2 | inferido | idem | 0,46 a menos de 0,61 mm/cm |
| solo,13 | AD3 | inferido | idem | 0,61 a menos de 0,80 mm/cm |
| solo,14 | AD4 | inferido | idem | 0,80 a menos de 1,06 mm/cm |
| solo,15 | AD5 | inferido | idem | 1,06 a menos de 1,40 mm/cm |
| solo,16 | AD6 | inferido | idem | 1,40 mm/cm ou mais (mais água) |

---

## 3. Risco 50 e célula vazia

### Risco 50
- **Não existe definição oficial.** As portarias e a IN só falam em três níveis: 20%, 30% e 40%. Exemplo: a Portaria 361/2022, item 1, diz "três níveis de risco: 20%, 30%, 40%".
- **Onde aparece:**
  - Milho 2ª Safra consorciado com Braquiária, 2019/20, em 11 UFs (Portarias 355 a 365, de 17/12/2019);
  - Milho 2ª Safra RJ, 2020/21;
  - Cevada Grãos Sequeiro SP, de 2020/21 a 2022/23, e PR, em 2022/23.
- **O que a comparação mostrou na Portaria 361/2022 (cevada SP), Grupo III:**
  - **Alambari e Angatuba:** a tábua tem 50 em vários decêndios, mas esses municípios **não aparecem** na tabela do Grupo III da portaria.
  - **Sarapuí:** a tábua tem 40 nos decêndios 12–13 e 50 nos 14–16. A portaria só lista "12 a 13".
  - Ou seja, **o 50 marca um decêndio que a portaria não indica**: risco acima de 40%.
- **Certeza:** inferido (uma portaria conferida).
- **Recomendação:** publicar o valor bruto e, nas regras de elegibilidade (Proagro, PSR, crédito), tratá-lo como **não indicado**.

### Célula vazia
- **Não existe definição oficial.**
- **Onde aparece:** 48 células por ano em Milho/Milho 1ª Safra PR, de 2020/21 a 2025/26, e 1 célula em Milho 2ª Safra AC, 2016/17.
- **Padrão:** em 2025/26, todas as linhas são Grupo III (22), solo 3. A célula vazia fica **logo antes do primeiro decêndio indicado** (ex.: vazio no dec22 e 40 no dec23).
- **Leitura provável:** é falha de exportação. Não confirmado.
- **Recomendação:** manter "Sem informação" e, na elegibilidade, tratar como **não indicado**, que é a leitura conservadora.

### Alterações propostas em `codigos.csv`
| dimensao,codigo | rotulo | certeza | fonte | observacao |
|---|---|---|---|---|
| risco,50 | Acima de 40% (semeadura não indicada) | inferido | Portaria SPA/MAPA 361/2022 (cevada sequeiro SP) comparada com a tábua 2022/23: os decêndios com 50 não constam da portaria, que só tem os níveis 20/30/40 | Valor fora dos 3 níveis oficiais; publicar o valor bruto; na elegibilidade, tratar como não indicado |
| risco,(vazio) | Sem informação | oficial | Dados da tábua | Milho PR (48 células/ano de 2020/21 a 2025/26) e Milho 2ª Safra AC 2016/17 (1 célula); fica logo antes do 1º decêndio indicado; provável falha de exportação; tratar como não indicado |

---

## 4. Geocódigos 4300001 e 4300002

### Conclusão
**Os nomes provisórios estão trocados.**
- **4300001 = Lagoa Mirim: oficial.** O IBGE publica a malha de setores com esse código e esse nome no arquivo: [`4300001_Lagoa Mirim_Setores_2020.kml`](https://geoftp.ibge.gov.br/organizacao_do_territorio/malhas_territoriais/malhas_de_setores_censitarios__divisoes_intramunicipais/2020/Malha_de_setores_(kml)_por_municipios/UF/RS/4300001_Lagoa%20Mirim_Setores_2020.kml).
- **4300002 = Lagoa dos Patos: oficial, por exclusão.** O [Quadro Geográfico de Referência do IBGE (Município)](https://www.ibge.gov.br/apps/quadrogeografico/pdf/qg_2025_030_munic.pdf) diz que existem só **dois** polígonos operacionais extras, "representando a Lagoa dos Patos e Lagoa Mirim, ambas no Rio Grande do Sul, que devido à legislação gaúcha não pertencem a nenhum município". Se 4300001 é a Mirim, a 4300002 é a dos Patos. Não é a Lagoa Mangueira: ela não tem código próprio.
- **O que dá para ver na tábua:**
  - as linhas desses códigos têm `UF` = RS, mas `municipio`, `Cod_Munic`, `Cod_Meso` e `Cod_Micro` vêm **vazios**. Não dá para confirmar pela meso ou micro;
  - aparecem no arquivo de perenes (cebola, cana, macaúba, melão, tomate industrial) e em 2026/27 (girassol);
  - a API de localidades do IBGE devolve lista vazia para os dois códigos. Isso é esperado, porque não são municípios.

### Alterações propostas em `municipios.csv`
| ibge | nome (novo) | uf | tipo | demais colunas |
|---|---|---|---|---|
| 4300001 | Lagoa Mirim | RS | area_nao_municipal | vazias (sem meso, micro ou região) |
| 4300002 | Lagoa dos Patos | RS | area_nao_municipal | vazias |

**Sugestão:** documentar a fonte (os links acima) em `fontes.md` ou numa observação do gerador, já que `municipios.csv` não tem coluna `fonte`.

---

## 5. Decêndio 6 em ano bissexto

### Conclusão
- **O que é oficial:** todas as portarias analisadas (66/2026, 3/2024 e 361/2022) e a [Tabela de Períodos de Plantio do ZARC](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico/documentos/tabela-de-periodo-de-plantio-do-zarc.pdf/@@download/file) definem o período 6 como **"21 a 28" de fevereiro**. O período 7 começa em "1º de março".
- **O que não achei:** nenhuma regra oficial para o dia 29/02, nem nas portarias nem nos documentos de apoio. **Não confirmado.**
- **Recomendação:**
  - manter `decendios.csv` como está (dia_fim = 28), igual à fonte;
  - na API, pôr 29/02 no **decêndio 6** como **convenção do projeto** (inferido): em todos os outros meses, o 3º decêndio vai até o último dia do mês, e o 29/02 não pode ser do período 7, que começa em 1º de março;
  - deixar essa convenção escrita na documentação da API, dizendo que não é regra oficial.

Nenhuma alteração em `decendios.csv`.

---

## 6. Grafias diferentes do IBGE (`municipio_grafias.csv`)

### Conclusão
**Nenhum par é município diferente.** Todos os 13 pares com `mesma_forma_normalizada=False` têm o mesmo geocódigo, e o nome do IBGE é o atual, conferido na [API de localidades do IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/municipios/2104552) em 02/12/2026. A tábua só está com o nome antigo ou com outra grafia.

| Geocódigo | Nome na tábua | Nome IBGE | Motivo | Certeza / fonte |
|---|---|---|---|---|
| 2104552 | Governador Edison Lobão | Ribeirãozinho do Maranhão | **mudança de nome**: plebiscito em 06/10/2024, com 83,87% a favor | oficial: [ata do TRE-MA](https://www.tre-ma.jus.br/servicos-judiciais/sessoes-de-julgamento/processos-julgados/atas-das-sessoes/2025/arquivos/tre-ma-ata-da-2a-sessao-ordinaria-administrativa-por-meio-eletronico) + nome atual na API do IBGE. **O número da lei estadual não foi confirmado** |
| 1400605 | São Luiz | São Luiz do Anauá | **mudança de nome**: plebiscito em 06/10/2024, com 83,43% a favor; está nas Alterações Toponímicas 2025 do IBGE | oficial: [resultado do TRE-RR](https://www.tre-rr.jus.br/eleicoes/eleicoes-2024/arquivos-de-eleicao-2024/resultado-das-eleicoes-2024/tre-rr-consulta-sao-luiz-relatorio-resultado-da-totalizacao-2024) + API do IBGE. O número da lei não foi confirmado |
| 2405306 | Boa Saúde | Januário Cicco | **nome antigo do distrito**: "Boa Saúde" (1938) virou o município "Januário Cicco" pela Lei estadual RN nº 996, de 11/12/1953 | oficial: [histórico do IBGE](https://biblioteca.ibge.gov.br/visualizacao/dtb/riograndedonorte/januariocicco.pdf) |
| 2401206 | Arês | Arez | **mudança de grafia** registrada pelo IBGE (Alterações Toponímicas 2025) | oficial: [IBGE, Alterações Toponímicas](https://www.ibge.gov.br/geociencias/organizacao-do-territorio/estrutura-territorial/27336-alteracoes-toponimicas-municipais.html). A página bloqueou a leitura automática; conferi pelo trecho em buscador e pela API |
| 3303807 | Parati | Paraty | grafia (nome atual no IBGE) | oficial: API do IBGE |
| 1706001 | Couto de Magalhães | Couto Magalhães | grafia | oficial: API do IBGE |
| 2608503 | Lagoa do Itaenga | Lagoa de Itaenga | grafia | oficial: API do IBGE |
| 2800100 | Amparo de São Francisco | Amparo do São Francisco | grafia | oficial: API do IBGE |
| 2802601 | Gracho Cardoso | Graccho Cardoso | grafia | oficial: API do IBGE |
| 3105509 | Barão de Monte Alto | Barão do Monte Alto | grafia | oficial: API do IBGE |
| 3165206 | São Thomé das Letras | São Tomé das Letras | grafia | oficial: API do IBGE |
| 5107800 | Santo Antônio do Leverger | Santo Antônio de Leverger | grafia | oficial: API do IBGE |
| 3546207 | Santa Cruz da Conceic?o | Santa Cruz da Conceição | **erro de codificação** na tábua (ã virou ?) | dados da tábua |

### Recomendações
- Continuar ligando tudo pelo **geocódigo**, nunca pelo nome.
- Na API, aceitar o nome antigo como **apelido** na busca. Quem procura "Governador Edison Lobão" ou "São Luiz" deve achar o município.
- Opcional: incluir em `municipio_grafias.csv` uma coluna `motivo` com os valores `mudanca_de_nome`, `grafia` ou `erro_codificacao`, preenchida conforme a tabela acima. Nenhuma alteração obrigatória.

---

## Resumo das alterações
- **Passam de inferido para oficial:** ciclo 20, 21 e 22; solo 1, 2 e 3.
- **Continuam inferidos, com prova melhor e sem "(a validar)":** ciclo 24 (Grupo IV), 25 (Grupo V) e 26 (Grupo VI); solo 11 a 16 (AD1 a AD6); ciclo 13 e 19.
- **Novo rótulo:** risco 50 = "Acima de 40% (semeadura não indicada)", inferido.
- **Correção:** 4300001 = Lagoa Mirim e 4300002 = Lagoa dos Patos. Estavam trocados.
- **Sem confirmação:** por que o ciclo 23 não existe; a regra oficial do 29/02; a origem da célula vazia; o número das leis de Ribeirãozinho do Maranhão e São Luiz do Anauá.
