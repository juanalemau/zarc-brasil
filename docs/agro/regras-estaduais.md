# Regras estaduais: vazio sanitário, calendário de semeadura e cadastro

> Levantamento do `especialista-agro` para a issue #5. Data da coleta: **2026-12-02**.
> Escopo: regras **fitossanitárias ligadas a calendário de plantio** (vazio sanitário, calendário de semeadura, cadastro de lavoura, destruição de restos culturais, proibição de soja sobre soja).
> **Fora do escopo** (outros documentos): tábua de risco e portarias do ZARC, INLABS (`docs/agro/fontes.md`) e concorrentes (`docs/pesquisa/`).
>
> Regra do documento: **"não confirmado"** quando não achei o texto oficial. Quando a informação vem de imprensa ou de agregador (LegisWeb, NormasBrasil) e não do Diário Oficial ou do site do órgão, isso aparece indicado.

---

## 1. Resumo

**O que existe**

- **Soja (ferrugem-asiática):** é a única cultura com regra **federal, anual e nacional**. O MAPA publica todo ano uma portaria SDA com o vazio sanitário e o calendário de semeadura de **cada UF**, e em algumas UFs divide o estado em regiões com lista de municípios. Para a safra 2026/2027 essa portaria é a **Portaria SDA/MAPA nº 1.579, de 9/4/2026 (DOU de 10/4/2026)**. Ela cobre **22 UFs**. ES, PB, PE, RN e SE não aparecem no anexo.
- Os órgãos estaduais **não mudam essas datas**. Eles **complementam**: cadastro obrigatório de lavoura com prazo próprio, declaração de conformidade, regras de cultivo excepcional, multa e destruição de tiguera. Alguns repetem as datas federais numa norma estadual, como MT, MA e RO.
- **Feijão (mosca-branca / mosaico-dourado):** há vazio **federal** de 20/9 a 20/10 em DF, GO (57 municípios) e MG (6 municípios), pela Portaria SDA/MAPA nº 1.107/2024. GO soma a ela um calendário de semeadura e cadastro estaduais.
- **Algodão (bicudo):** **só existe regra estadual**, em MT, BA, GO, TO, SP, PI e provavelmente MS, MG e MA (não confirmado). As datas mudam por região, e a regra costuma ser alterada no meio da safra (prorrogações e revogações).
- **Milho (cigarrinha / enfezamento):** **não encontrei** vazio sanitário nem calendário obrigatório, nem federal nem estadual. A CIDASC (SC) diz explicitamente que não há legislação específica. O MAPA trata o tema só como manejo integrado.
- **Trigo e outras culturas:** não encontrei vazio sanitário vigente.

**Onde está mais difícil**

- **BA, MG e PI:** são as normas estaduais mais difíceis de achar. O Diário Oficial não tem busca aberta boa e os sites dos órgãos não listam a legislação de forma estável. Na BA, a norma do algodão (Portaria ADAB 77/2025) consta como **revogada em 24/11/2026**, e não achei o texto da norma nova.
- **Algodão em geral:** as regras são diferentes por estado, estão divididas em regiões e municípios, e mudam com frequência por prorrogação.
- **Sites que bloqueiam acesso automatizado:** o portal do DOU (in.gov.br) recusou a busca automatizada (“Request Rejected”). Para a parte federal, o caminho é o INLABS (ver `fontes.md`).

**Recomendação para o MVP**

1. **Entra no MVP: soja nas 22 UFs, a partir da portaria federal anual.** É uma fonte só, tem tabela estruturada e lista de municípios por região, e muda uma vez por ano (entre abril e maio). Dá a cobertura nacional de vazio e calendário da soja com pouco trabalho.
2. **Entra no MVP: vazio federal do feijão (DF, GO e MG).** É uma portaria só e estável, e a lista de municípios é curta.
3. **MVP+ (com revisão humana): regras complementares de soja** nas 5 UFs onde a fonte estadual é mais fácil de acompanhar: **GO, MT, RO, MA e SC**, além do PR, que só usa a norma federal mais a regra de exceção. Os campos são prazo de cadastro, declaração e excepcionalidades.
4. **Fase 2: algodão** em MT, GO, BA, TO e SP. Fica depois do MVP porque é só estadual, é regionalizado e muda no meio da safra.
5. **Fora por ora:** milho (não há regra) e as UFs sem soja no anexo federal.

---

## 2. Norma federal: Programa Nacional de Controle da Ferrugem Asiática da Soja (PNCFS)

### 2.1 Norma-base (permanente)

**Portaria SDA/MAPA nº 1.124, de 25/6/2024** (DOU de 2/7/2024, Ed. 125, Seção 1, p. 4). Institui o PNCFS e **revogou a Portaria SDA nº 865/2023**, que por sua vez havia revogado a Portaria SDA nº 306/2021.

Pontos que importam para a API:

| Artigo | Regra |
|---|---|
| Art. 3º, parágrafo único | Órgão estadual ou distrital pode normatizar de forma complementar. |
| Art. 4º | Cabe ao órgão estadual o **cadastro de produtores** e a fiscalização do vazio e do calendário. |
| Art. 6º, § 3º | Vazio de **no mínimo 90 dias** sem a cultura e sem plantas voluntárias. |
| Arts. 6º, § 4º, e 7º, § 4º | Estados podem propor vazio e calendário **até 31 de janeiro do ano-safra**. |
| Art. 7º, § 1º | Calendário: **data inicial** = a partir dela é permitida plântula emergida; **data final** = último dia de semeadura. |
| Art. 8º | A SDA publica **anualmente, em ato normativo**, os períodos nacionais. |
| Art. 9º | Os períodos podem ser **regionalizados dentro da UF**. |
| Art. 10 | Cultivo excepcional pode ser autorizado pelo órgão estadual ou pela SDA, com finalidades aprovadas. |
| Art. 11 | **Proibida soja em sucessão à soja** na mesma área e no mesmo ano agrícola, inclusive em cultivo excepcional. |

Link: cópia da Portaria 1.124/2024 publicada pela ADAPAR e pela Agrodefesa. As URLs estão nas Fontes.

### 2.2 Norma anual (safra 2026/2027)

**Portaria SDA/MAPA nº 1.579, de 9/4/2026**, publicada no **DOU de 10/4/2026, Ed. 68, Seção 1, p. 4**, em vigor na data da publicação.
DOU: https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654

Quadro transcrito do anexo, a partir da cópia do DOU hospedada pela Embrapa e conferida com a cópia da ABRASEM:

| UF | Vazio sanitário | Calendário de semeadura | Regiões |
|---|---|---|---|
| AC | 22/06/2026 a 20/09/2026 | 21/09/2026 a 08/01/2027 | — |
| AL | 01/01/2027 a 01/04/2027 | 02/04/2027 a 10/07/2027 | — |
| AP | 01/12/2026 a 28/02/2027 | 01/03/2027 a 08/06/2027 | — |
| AM | 10/06/2026 a 10/09/2026 | 11/09/2026 a 09/01/2027 | — |
| BA | I: 26/06 a 07/10/2026 · II: 14/06 a 14/09/2026 · III: 14/12/2026 a 14/03/2027 · IV: 01/08 a 31/10/2026 | I: 08/10 a 31/12/2026 · II: 15/09/2026 a 15/01/2027 · III: 15/03 a 30/06/2027 · IV: 01/11/2026 a 28/02/2027 | I = Oeste/Chapada (Barreiras, LEM, São Desidério…); II = Baixo Sul/Extremo Sul; III = Nordeste/São Francisco (Juazeiro…); IV = Irecê |
| CE | 03/11/2026 a 31/01/2027 | 01/02/2027 a 31/05/2027 | — |
| DF | 01/07/2026 a 30/09/2026 | 01/10/2026 a 08/01/2027 | — |
| GO | 27/06/2026 a 24/09/2026 | 25/09/2026 a 02/01/2027 | — |
| MA | I: 03/07 a 30/09/2026 · II: 03/08 a 31/10/2026 · III: 02/09 a 30/11/2026 | I: 01/10/2026 a 28/01/2027 · II: 01/11/2026 a 28/02/2027 · III: 01/12/2026 a 30/03/2027 | I = Balsas e vizinhos; II = Imperatriz/Grajaú…; III = demais (São Luís, Caxias, Chapadinha…) |
| MG | 01/07/2026 a 30/09/2026 | 01/10/2026 a 08/01/2027 | — |
| MT | 08/06/2026 a 06/09/2026 | 07/09/2026 a 07/01/2027 | — |
| MS | 15/06/2026 a 15/09/2026 | 16/09/2026 a 31/12/2026 | — |
| PA | I: 15/06 a 15/09/2026 · II: 01/08 a 31/10/2026 · III: 15/08 a 15/11/2026 | I: 16/09/2026 a 14/01/2027 · II: 01/11/2026 a 28/02/2027 · III: 16/11/2026 a 14/03/2027 | I = Sul/Sudeste (Redenção, Marabá, Novo Progresso…); II = Nordeste (Paragominas…); III = Oeste/Marajó (Santarém…) |
| PR | I: 21/06 a 19/09/2026 · II: 02/06 a 31/08/2026 · III: 12/06 a 10/09/2026 | I: 20/09/2026 a 20/01/2027 · II: 01/09 a 31/12/2026 · III: 11/09/2026 a 10/01/2027 | I = Sul/Leste/Campos Gerais/Litoral; II = Norte/Noroeste/Centro-Oeste/Oeste; III = Sudoeste |
| PI | I: 01/09 a 30/11/2026 · II: 01/08 a 31/10/2026 · III: 01/07 a 29/09/2026 | I: 01/12/2026 a 20/03/2027 · II: 01/11/2026 a 18/02/2027 · III: 30/09/2026 a 27/01/2027 | I = Norte; II = Centro (Teresina, Picos…); III = Sul/cerrados (Uruçuí, Bom Jesus…) |
| RJ | 15/06/2026 a 28/09/2026 | 29/09/2026 a 06/01/2027 | — |
| RS | 03/07/2026 a 30/09/2026 | 01/10/2026 a 28/01/2027 | — |
| RO | 10/06/2026 a 10/09/2026 | 11/09/2026 a 09/01/2027 | — |
| RR | 19/12/2026 a 18/03/2027 | 19/03/2027 a 26/06/2027 | — |
| SC | I: 04/07 a 12/10/2026 · II: 13/06 a 21/09/2026 | I: 13/10/2026 a 10/02/2027 · II: 22/09/2026 a 22/01/2027 | I = Sul (46 municípios na portaria; a página da CIDASC fala em 44, divergência a conferir); II = demais municípios |
| SP | I: 01/06 a 31/08/2026 · II: 12/06 a 12/09/2026 · III: 15/06 a 15/09/2026 | I: 01/09 a 29/12/2026 · II: 13/09/2026 a 10/01/2027 · III: 16/09 a 24/12/2026 | I = Sul/Sudoeste (Sorocaba, Itapeva, Avaré…); II = Centro/Norte/Leste; III = Oeste (Presidente Prudente, Marília, Araçatuba…) |
| TO | 01/07/2026 a 30/09/2026 | 01/10/2026 a 15/01/2027 | — |

As listas completas de municípios de cada região estão nas notas de rodapé 1 a 21 do anexo. Os nomes das regiões na tabela são só um resumo. A API deve usar a lista da portaria, convertida para código IBGE.

**Armadilhas para o modelo de dados**

- **A “safra 2026/2027” não cabe no ano civil.** Em AL, AP, CE e RR, e também na região III da BA, o vazio e a semeadura ocorrem em **2027**. Por isso cada registro precisa guardar a data completa (`AAAA-MM-DD`), nunca só dia e mês.
- **As listas de municípios vêm como texto livre**, com grafias erradas e variantes (“taetê” cortado, “PauD'Arco”, “SerraAzul”, “Itú”, distritos de Altamira-PA). É preciso normalizar para código IBGE e **revisar à mão**.
- **No PA, a portaria tem uma inconsistência.** A região I inclui os distritos “Cachoeira da Serra e Castelo de Sonhos” de Altamira, e a região III exclui “Cachoeira **Grande** e Castelo de Sonhos”. Isso quebra a granularidade por município e precisa de nota.
- **Uma linha de calendário pode valer para várias UFs**, mas o registro da API deve ser por UF e região.
- **Retificações:** o MAPA pode alterar a portaria anual (Art. 8º, parágrafo único, da 1.124). O histórico tem de guardar cada versão.

### 2.3 Feijão: vazio federal

**Portaria SDA/MAPA nº 1.107, de 8/5/2024** (DOU de 10/5/2024, Ed. 90, Seção 1, p. 9), em vigor desde 3/6/2024. Institui vazio de no mínimo 30 dias para o feijoeiro comum contra a mosca-branca:

- **DF:** todo o território, de 20/9 a 20/10.
- **GO:** 57 municípios listados (Cristalina, Luziânia, Formosa…), de 20/9 a 20/10.
- **MG:** Buritis, Cabeceira Grande, Formoso, Guarda-Mor, Paracatu e Unaí, de 20/9 a 20/10.
- Estados podem propor mudança até 31/12 do ano anterior (Art. 1º, § 2º) e definir calendário com data-limite de semeadura (§ 7º).
- Não localizei alteração posterior. A norma é **tratada como vigente até onde verifiquei**, mas isso deve ser revalidado a cada safra.

DOU: https://www.in.gov.br/en/web/dou/-/portaria-sda/mapa-n-1.107-de-8-de-maio-de-2024-559068052

### 2.4 Algodão, milho e trigo: âmbito federal

- **Algodão:** não encontrei portaria federal de vazio. As regras são estaduais, nos programas estaduais de controle do bicudo.
- **Milho:** a página do MAPA sobre enfezamentos não traz vazio nem calendário obrigatório. Recomenda apenas manejo integrado.
- **Trigo:** nada encontrado.

---

## 3. Tabela por UF

Legenda da coluna **Automação** (detectar mudança + extrair a regra):

- **fácil:** página oficial estável com a lista de normas e PDFs, ou portal de legislação pesquisável.
- **médio:** Diário Oficial estadual em PDF com data previsível, ou notícias no site do órgão.
- **difícil:** sem página de legislação, PDFs soltos e Diário Oficial sem busca útil.

Datas de soja: ver §2.2. Na coluna **Norma estadual**, “só federal” significa que não achei norma estadual de soja vigente.

| UF | Órgão | Culturas com regra | Norma estadual vigente (nº / data / link) | Cadastro e outras regras | Formato da fonte | Automação |
|---|---|---|---|---|---|---|
| **MT** | INDEA-MT + SEDEC | Soja; algodão | Soja: **IN Conjunta INDEA/SEDEC nº 1, de 30/8/2023** (DOE-MT de 31/8/2023), com arts. 3º e 5º alterados pela **IN Conjunta SEDEC/INDEA nº 1, de 24/4/2026** (datas iguais às federais). Algodão: **IN Conjunta nº 3/2024/SEDEC/INDEA-MT**. Vazio: Região I de 1/10 a 30/11 e Região II de 15/10 a 14/12; semeadura: I de 1/12 a 28/2 e II de 15/12 a 28/2; destruição de restos até 30/9 (I) e 14/10 (II). | Soja: cadastro ou atualização da unidade de produção **até 15/2** em sistema do INDEA; proibida soja sobre soja (art. 4º). O número da IN de maio de 2026 citada pela imprensa **não foi confirmado**. | DOE-MT (IOMAT, PDF) + site do INDEA + imprensa | médio |
| **PR** | ADAPAR | Soja | Só federal para as datas. **Portaria ADAPAR nº 024, de 12/1/2026**: ampliação do prazo de semeadura **só para semente**, safra 2025/26, já expirada. | Exceção com comunicação 5 dias antes. Cadastro obrigatório de área: **não confirmado**. | Site da ADAPAR (notícias + PDFs assinados); DIOE-PR | médio |
| **RS** | SEAPI (Departamento de Defesa Vegetal) | Soja | Só federal. A SEAPI divulga as datas e mantém o programa “Monitora Ferrugem”. | Cadastro: **não confirmado**. | Site da SEAPI (notícias) | médio |
| **GO** | AGRODEFESA | Soja; feijão; algodão | Soja: **IN AGRODEFESA nº 06, de 5/8/2024**. Feijão: **IN AGRODEFESA nº 03, de 13/6/2024** (calendário de 21/10 a 30/6, vazio de 20/9 a 20/10 em 57 municípios, tiguera eliminada em até 10 dias). Algodão: **IN AGRODEFESA nº 5/2025** (DOE-GO de 26/8/2025). Na safra 2025/26: vazio R1 de 15/9 a 25/11, R2 de 20/9 a 30/11, R3 de 10/9 a 19/11; R4 não confirmado. As datas de algodão para 2026/27 **não foram confirmadas**. | Soja: cadastro no **SIDAGO** até 15 dias após o fim do calendário (**17/1/2027**), com taxa; tiguera eliminada em até 30 dias. Feijão: cadastro em até 15 dias após o fim da semeadura. Algodão: cadastro em até 30 dias após a semeadura. Atenção: a página “Programa de Soja” ainda cita a Portaria federal 1.111/2024, que está desatualizada. | Portal **legisla.casacivil.go.gov.br** (busca por ato) + páginas de programa | **fácil** |
| **MS** | IAGRO | Soja | Norma estadual de soja: **não confirmada**. | Declaração da área plantada é obrigatória e só pela internet. Na safra 2024/25, o prazo foi 10/1/2025, com multa de 100 UFERMS (imprensa). O prazo de 2026/27 **não foi confirmado**. Algodão: **não confirmado**. | Site da IAGRO/SEMADESC; DOE-MS | médio |
| **MG** | IMA (+ SEAPA) | Soja; feijão | Soja: **Resolução SEAPA nº 1.393/2015** e **Portaria IMA nº 1.503/2015** (citadas pelo governo de MG; vigência atual **não confirmada**). Pedido de exceção até 15/4 (Portaria IMA nº 2.090/2021). Feijão: vazio federal (§2.3); cadastro pela Portaria nº 2.324/2024 (órgão emissor não confirmado). | Soja: **declaração de conformidade com o vazio até 31/7**, só no site do IMA. Algodão: **não confirmado**. | Site do IMA e Agência Minas; Diário Oficial “Minas Gerais” | difícil |
| **BA** | ADAB | Soja; algodão | Soja: **Portaria ADAB nº 40, de 20/5/2026** (citada pela circular da AIBA; texto no DOE-BA **não confirmado**). Vazio na região I de 26/6 a 7/10 e semeadura de 8/10 a 31/12, iguais às federais. Há semeadura antecipada excepcional de 25/9 a 7/10/2026, que dependia de portaria específica (**não confirmada**). Algodão: **Portaria ADAB nº 77, de 5/9/2025**: vazio R-I de 20/9 a 20/11, R-II de 1/9 a 30/10; plantio R-I de 21/11 a 10/2; destruição de restos até 19/9 (R-I). Consta como **revogada pela Portaria ADAB nº 105, de 24/11/2026** (fonte: LegisWeb; texto **não confirmado**). | Cadastro: **não confirmado**. A ADAB costuma **prorrogar** o vazio do algodão (prorrogações em 2025; Portaria 15/2026 para algodão irrigado). | DOE-BA; site da SEAGRI/ADAB (notícias) | difícil |
| **SP** | CDA / Defesa Agropecuária (SAA-SP) | Soja; algodão | Soja: **Resolução SAA nº 87/2024** (citada pela imprensa; texto **não confirmado**). Algodão: **Resolução SAA nº 30/2024** (2 regiões; a imprensa cita vazio a partir de 1/8; texto **não confirmado**). | Soja: cadastro obrigatório da área até **15 dias após o fim do calendário**. Algodão: cadastro no GEDAVE e informação da data de plantio (a imprensa cita a Res. SAA 45/2022, possivelmente substituída). | DOE-SP; site da Defesa Agropecuária | médio |
| **SC** | CIDASC (+ SAPE) | Soja | **Portaria SAPE nº 66, de 27/11/2025**: cultivo excepcional (pesquisa, semente, grão por intempérie, vitrine). Datas: só federais. | “Cadastro de soja” em formulário eletrônico (Conecta CIDASC); prazo **não confirmado**. A CIDASC diz que **não há legislação** para a cigarrinha do milho. | **Página “Culturas” da CIDASC** com links aos PDFs e ao DOE-SC | **fácil** |
| **TO** | ADAPEC | Soja; algodão | Soja: só federal (norma estadual **não confirmada**). Algodão: **IN ADAPEC nº 02, de 19/2/2026**, com vazio de **20/9 a 10/12** em todo o estado (segundo a imprensa local); as novas datas de plantio **não foram confirmadas**. | Cadastro anual de soja e algodão existe (área cadastrada citada pela ADAPEC); prazo **não confirmado**. | DOE-TO; site da ADAPEC | médio |
| **MA** | AGED-MA | Soja | **Portaria AGED nº 1.059, de 13/5/2026** (DOE-MA de 25/5/2026; revoga a Portaria 610/2025). Repete as 3 regiões federais. | Cadastro anual da propriedade e da unidade de produção até **15 dias após o fim do calendário da região**; proibida soja sobre soja; exceções pedidas 60 dias antes; fechamento da lavoura com mais de 3% de infecção (texto via LegisWeb). Algodão: **não confirmado**. | DOE-MA | médio |
| **PI** | ADAPI | Soja; algodão | Soja: só federal (norma estadual **não confirmada**). Algodão: **Portaria ADAPI nº 27, de 10/4/2026** (DOE-PI de 16/4/2026): restringe o trânsito de caroço de algodão e traz medidas contra bicudo e tiguera. | Cadastro: **não confirmado**. | DOE-PI (PDF em pi.gov.br) | difícil |
| **PA** | ADEPARÁ | Soja | **Portaria ADEPARÁ nº 5.177, de 10/9/2025**: institui o Programa Estadual (PECFS), com cadastro de área, calendário e declaração de cumprimento do vazio. Norma específica de 2026 **não confirmada**. | Cadastro obrigatório; prazo de 2026/27 **não confirmado**. | Pasta de documentos estaduais no site da ADEPARÁ; IOEPA (PDF) | médio |
| **RO** | IDARON | Soja | **IN nº 4/2026/IDARON-PROCFAS** (DOE-RO nº 81, de 29/4/2026). Repete as datas federais. | Cadastro do imóvel (Portaria nº 5/2024/IDARON-COTEC) e **cadastro do cultivo de 11/9/2026 a 30/1/2027** no SIAFRO, com polígonos KML/KMZ; responsável técnico obrigatório; soja sobre soja proibida (multa de 100 UPF). | DOE-RO + PDF no portal rondonia.ro.gov.br | médio |
| **DF** | SEAGRI-DF | Soja; feijão | Só federal: soja (1.579/2026) e feijão (1.107/2024, todo o DF). Norma distrital **não confirmada**. | Cadastro: **não confirmado**. | Agência Brasília (notícias); DODF | médio |
| AC | IDAF-AC | Soja | Só federal | não confirmado | — | médio |
| AL | ADEAL | Soja | Só federal (o vazio cai em 2027) | não confirmado | — | difícil |
| AM | ADAF | Soja | Só federal | não confirmado | — | médio |
| AP | DIAGRO | Soja | Só federal (o vazio cai entre dez/2026 e fev/2027) | não confirmado | — | difícil |
| CE | ADAGRI | Soja | Só federal (o vazio cai entre nov/2026 e jan/2027) | não confirmado | — | difícil |
| RJ | Defesa Agropecuária / SEAPPA-RJ | Soja | Só federal | não confirmado | — | difícil |
| RR | ADERR | Soja | Só federal (o vazio cai entre dez/2026 e mar/2027) | não confirmado | — | difícil |
| ES | IDAF-ES | — | Fora do anexo da 1.579/2026 | — | — | — |
| PB | Defesa Agropecuária da PB (SEDAP) | — | Fora do anexo da 1.579/2026 | — | — | — |
| PE | ADAGRO | — | Fora do anexo da 1.579/2026 | — | — | — |
| RN | IDIARN | — | Fora do anexo da 1.579/2026 | — | — | — |
| SE | EMDAGRO | — | Fora do anexo da 1.579/2026 | — | — | — |

Nas UFs de menor produção, os nomes dos órgãos são os usuais da defesa agropecuária estadual. **Não pesquisei a fundo** se essas UFs têm norma complementar, porque a prioridade da issue são as 15 maiores.

**Frequência de mudança, pelo que observei**

- **Soja federal:** 1 vez por ano (portaria de abril ou maio). Em 2026/27, só a BA mudou de verdade (passou a ter 4 regiões).
- **Soja estadual:** 1 vez por ano, logo depois da federal (MT em abril e maio, RO em abril, MA e BA em maio), mais portarias pontuais de exceção (PR em janeiro, SC em novembro).
- **Algodão:** muda **várias vezes por safra**. Há prorrogação de vazio por atraso de colheita (BA em 2025), prorrogação de plantio (BA em fevereiro de 2026) e revogação ou substituição (BA em novembro de 2026, TO em fevereiro de 2026).
- **Feijão federal:** estável desde 2024.

**Dados abertos e API:** **nenhum** órgão estadual nem o MAPA publica essas regras em formato estruturado (CSV ou API). Tudo está em PDF, em HTML de notícia ou no Diário Oficial. O valor do projeto está justamente em estruturar isso.

---

## 4. Formato proposto para uma “regra estadual” na API

Uma regra = **um período (ou prazo) × uma cultura × uma área (UF ou região) × uma norma**. Regras federais e estaduais usam o mesmo formato, e o campo `esfera` diferencia as duas.

| Campo | Tipo | Exemplo | Observação |
|---|---|---|---|
| `id` | string | `soja-vazio-PR-II-2026-2027` | Estável entre coletas. |
| `esfera` | enum | `federal` \| `estadual` \| `distrital` | |
| `uf` | string | `PR` | |
| `orgao` | string | `MAPA/SDA`, `ADAPAR` | Quem publicou a norma. |
| `orgao_fiscalizador` | string | `ADAPAR` | Quem fiscaliza (pela 1.124, é sempre o estadual). |
| `cultura` | string | `soja`, `feijao`, `algodao` | Mesmo vocabulário do ZARC. |
| `praga_alvo` | string | `Phakopsora pachyrhizi` | |
| `tipo_regra` | enum | `vazio_sanitario`, `calendario_semeadura`, `prazo_cadastro`, `declaracao_conformidade`, `destruicao_restos`, `proibicao_sucessao`, `excepcionalidade`, `restricao_transito` | |
| `inicio` / `fim` | date | `2026-06-02` / `2026-08-31` | Sempre a data completa. Pode ser `null` em proibição permanente (soja sobre soja). |
| `regiao_nome` | string | `Região II` | Como aparece na norma. |
| `municipios_ibge` | int[] \| `"todos"` | `[4113700, …]` | Lista normalizada. |
| `municipios_texto_original` | string | trecho literal | Para auditoria da conversão. |
| `excecoes_area` | string | “exceto distritos X e Y” | Casos abaixo do nível de município (PA, BA). |
| `descricao` | string | “Proibido manter plantas vivas de soja…” | Texto curto e neutro. |
| `norma` | objeto | `{tipo:"Portaria", numero:"1.579", orgao:"SDA/MAPA", data_assinatura:"2026-04-09", data_publicacao:"2026-04-10", veiculo:"DOU Seção 1, ed. 68, p. 4", artigo:"Anexo"}` | |
| `link_oficial` | url | DOU ou Diário Oficial estadual | Obrigatório. |
| `link_copia` | url[] | cópia no site do órgão | Opcional, para quando o oficial sair do ar. |
| `normas_relacionadas` | objeto[] | base (1.124/2024), revoga (610/2025) | Permite montar o histórico. |
| `vigencia` | objeto | `{status:"vigente"\|"revogada"\|"expirada"\|"suspensa", revogada_por:null}` | |
| `safra` | string | `2026/2027` | Sem a safra, a regra é permanente. |
| `coletado_em` | datetime | `2026-12-02T10:00:00-03:00` | |
| `revisado_por` / `revisado_em` | string / date | | Revisão humana obrigatória para publicar. |
| `confianca` | enum | `oficial_verificado` \| `oficial_nao_conferido` \| `fonte_secundaria` | O que não for `oficial_verificado` **não sai** no endpoint público (regra do CLAUDE.md). |
| `hash_fonte` | string | sha256 do PDF ou HTML | Para detectar mudança. |

Exemplo:

```json
{
  "id": "soja-vazio-PR-II-2026-2027",
  "esfera": "federal",
  "uf": "PR",
  "orgao": "MAPA/SDA",
  "orgao_fiscalizador": "ADAPAR",
  "cultura": "soja",
  "praga_alvo": "Phakopsora pachyrhizi",
  "tipo_regra": "vazio_sanitario",
  "inicio": "2026-06-02",
  "fim": "2026-08-31",
  "regiao_nome": "Região II",
  "municipios_ibge": ["…"],
  "norma": {
    "tipo": "Portaria", "numero": "1.579", "orgao": "SDA/MAPA",
    "data_assinatura": "2026-04-09", "data_publicacao": "2026-04-10",
    "veiculo": "DOU, Seção 1, Ed. 68, p. 4"
  },
  "link_oficial": "https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654",
  "vigencia": {"status": "vigente", "revogada_por": null},
  "safra": "2026/2027",
  "coletado_em": "2026-12-02",
  "confianca": "oficial_verificado"
}
```

**Endpoints sugeridos**, para discutir com o arquiteto: `GET /v1/estados/{UF}/regras?cultura=&safra=&tipo=`, `GET /v1/municipios/{ibge}/regras?data=2026-10-15`, que responde “o que vale neste município nesta data”, e `GET /v1/novidades?tipo=regra_estadual`.

---

## 5. Estratégia de atualização e revisão humana

### 5.1 Como detectar mudanças

| Fonte | Método | Viabilidade |
|---|---|---|
| **DOU (federal)** | INLABS (ver `fontes.md`), filtrando órgão “Secretaria de Defesa Agropecuária” e termos como “vazio sanitário”, “calendário de semeadura”, “ferrugem”, “bicudo”, “feijoeiro”. O portal in.gov.br **bloqueou** busca automatizada no teste. | Alta (via INLABS) |
| **GO**: legisla.casacivil.go.gov.br | Consulta periódica por órgão AGRODEFESA; o portal tem URL por ato. | Alta |
| **SC**: página “Culturas” da CIDASC | Hash da página + diff da lista de links de PDF. | Alta |
| **MT, MA, RO, PA, PI, TO, MS, SP, DF**: Diário Oficial estadual | Baixar o PDF diário e buscar texto pelo nome do órgão (INDEA, AGED, IDARON, ADEPARÁ, ADAPI, ADAPEC, IAGRO, “Defesa Agropecuária”, SEAGRI). A viabilidade depende de cada DOE ter URL previsível; isso ainda **precisa ser testado** UF por UF. | Média |
| **PR, RS, MG, BA**: sites dos órgãos | Monitorar as páginas de notícias e programas (hash + palavras-chave). Não achei RSS confirmado em nenhum órgão. | Média/baixa |
| **Agregadores** (LegisWeb, NormasBrasil) | Servem **só como alerta manual**. Não são fonte oficial e é preciso respeitar os termos de uso. **Não raspar.** | — |
| **Calendário de gatilhos** | Lembretes fixos: portaria federal de soja (abril e maio), normas estaduais de soja (abril a junho), algodão (agosto a novembro e fevereiro), feijão (setembro). Também perto de cada fim de calendário, quando saem as prorrogações. | Alta |

### 5.2 Fluxo proposto

1. **Coleta** (job agendado): baixa a fonte e calcula o hash. Se o hash mudou, abre um item de revisão, por exemplo uma issue no GitHub com o rótulo `regra-estadual`.
2. **Extração assistida por IA:** gera um rascunho dos registros no formato do §4, com o trecho literal da norma em cada campo.
3. **Revisão humana** (obrigatória): confere número, data, datas, municípios e status de vigência contra o PDF oficial. Só depois disso `confianca = oficial_verificado`.
4. **Publicação:** a nova versão entra no histórico por safra (a versão anterior fica como `revogada` ou `expirada`) e gera um item no feed `/novidades`.
5. **Validações automáticas** antes de publicar:
   - vazio da soja com ≥ 90 dias (Portaria 1.124, Art. 6º, § 3º) e feijão com ≥ 30 dias (Portaria 1.107);
   - vazio e calendário da mesma região não podem se sobrepor;
   - todos os municípios precisam ter código IBGE;
   - se a data estadual divergir da federal para a mesma UF, a publicação é **bloqueada** até revisão. A lei federal prevalece; a divergência pode ser uma exceção legítima ou um erro.

### 5.3 Aviso obrigatório na API

A API **informa a regra pública com a fonte**. Ela não substitui a consulta ao órgão estadual nem o responsável técnico. Cultivos excepcionais autorizados individualmente **não** aparecem.

---

## 6. Pendências (para a próxima rodada)

- Achar o texto oficial de: Resolução SAA-SP 87/2024 e 30/2024; Portaria ADAB 40/2026 e 105/2026; norma vigente do IMA para soja; prazo de declaração de soja da IAGRO para 2026/27; IN ADAPEC 02/2026 (datas de plantio); número da IN conjunta de MT de maio de 2026.
- Confirmar se PR, RS, TO, PI e DF têm cadastro obrigatório de soja e com que prazo.
- Algodão em MS, MG e MA: confirmar se existe norma e qual é.
- Testar UF por UF se o Diário Oficial tem URL previsível e texto extraível (pré-requisito para automação “média”).

---

## Fontes

**Federais**
- Portaria SDA/MAPA nº 1.579/2026 (DOU): https://www.in.gov.br/web/dou/-/portaria-sda/mapa-n-1.579-de-9-de-abril-de-2026-698696654
- Cópia da 1.579/2026 (Embrapa): https://www.embrapa.br/documents/1355202/1529289/20-+PORTARIA+SDA_MAPA+N%C2%BA+1579+DE+9+DE+ABRIL+DE+2026.pdf/030865a3-fcf0-a8e3-8047-797aac35c2bb
- Cópia da 1.579/2026 (ABRASEM): https://www.abrasem.com.br/wp-content/uploads/2025/10/Portaria-SDA-n-1.579-DE-9-DE-ABRIL-DE-2026-Estabelece-os-periodos-de-vazio-sanitario-e-de-calendario-de-semeadura-de-soja-em-nivel-nacional.pdf
- Cópia da 1.579/2026 (CIDASC): https://www.cidasc.sc.gov.br/defesasanitariavegetal/files/2026/05/PORTARIA-SDA_MAPA-No-1.579-DE-9-DE-ABRIL-DE-2026.pdf
- Portaria SDA/MAPA nº 1.124/2024 (cópia da ADAPAR): https://www.adapar.pr.gov.br/sites/adapar/files/documento/2024-07/portaria_n_1.124_de_25_junho_2024.pdf
- Portaria SDA/MAPA nº 1.124/2024 (MAPA): https://www.gov.br/agricultura/pt-br/assuntos/sanidade-animal-e-vegetal/sanidade-vegetal/arquivos-prevencao/PORTARIA_SDA_MAPA_NA___1.124__DE_25_DE_JUNHO_DE_2024___PNCFS.pdf
- Portaria SDA/MAPA nº 865/2023 (revogada): https://www.gov.br/agricultura/pt-br/assuntos/sanidade-animal-e-vegetal/sanidade-vegetal/arquivos-prevencao/PORTARIASDA_MAPAN865DE2DEAGOSTODE2023.pdf
- Portaria SDA/MAPA nº 1.107/2024, feijão (DOU): https://www.in.gov.br/en/web/dou/-/portaria-sda/mapa-n-1.107-de-8-de-maio-de-2024-559068052
- Cópia da 1.107/2024 (Agrodefesa): https://goias.gov.br/agrodefesa/wp-content/uploads/sites/49/2016/07/PORTARIA-SDA_MAPA-No-1.107-DE-8-DE-MAIO-DE-2024.pdf
- MAPA, enfezamentos do milho: https://www.gov.br/agricultura/pt-br/assuntos/sanidade-animal-e-vegetal/sanidade-vegetal/enfezamentos-do-milho

**Estaduais (oficiais)**
- GO, Programa de Soja: https://goias.gov.br/agrodefesa/programa-de-soja/
- GO, IN AGRODEFESA 06/2024: https://legisla.casacivil.go.gov.br/pesquisa_ato_infralegal/agrodefesa/18550
- GO, Programa de Feijão / IN 03/2024: https://goias.gov.br/agrodefesa/programa-de-feijao/ · https://legisla.casacivil.go.gov.br/pesquisa_ato_infralegal/agrodefesa/18546
- GO, algodão (IN 5/2025): https://goias.gov.br/agrodefesa/agrodefesa-atualiza-normas-do-programa-estadual-de-prevencao-e-controle-do-bicudo-do-algodoeiro-em-goias/ · https://goias.gov.br/agrodefesa/com-fim-do-vazio-sanitario-calendario-de-semeadura-do-algodao-comeca-em-tres-regioes-de-goias/
- PR, ADAPAR (soja 2026/27): https://www.adapar.pr.gov.br/Noticia/Periodos-do-vazio-sanitario-da-Soja-para-safra-de-20262027-comecam-em-junho
- PR, Portaria ADAPAR 024/2026: https://www.parana.pr.gov.br/sites/default/arquivos_restritos/files/documento/2026-01/portaria_adapar_024.pdf
- SC, CIDASC Culturas: https://www.cidasc.sc.gov.br/defesasanitariavegetal/culturas/
- SC, Portaria SAPE 66/2025: https://www.cidasc.sc.gov.br/defesasanitariavegetal/files/2025/12/Portaria-SAPE-n-66-2025-Soja-excepcionalidades.pdf
- RO, IN 4/2026/IDARON: https://rondonia.ro.gov.br/wp-content/uploads/2026/06/SEI_71685192_Instrucao_Normativa_4.pdf
- PA, Portaria ADEPARÁ 5.177/2025: https://adepara.pa.gov.br/sites/default/files/DDIV-DOCUMENTOS/DDIV-DOCUMENTOS_ESTADUAIS/PORTARIA_N5177-2025_ADEPARA_DE_10-09-2025-FERRUGEM_ASIATICA_DA_SOJA.pdf
- PI, Portaria ADAPI 27/2026 (no DOE-PI): https://www.pi.gov.br/wp-content/uploads/2026/04/Portaria-No-27-de-10-de-abril-de-2026.pdf
- MG, declaração de conformidade da soja: https://www.mg.gov.br/agricultura/noticias/sojicultores-tem-ate-31-de-julho-para-declarar-conformidade-com-o-vazio-sanitario-em-minas-gerais
- MG, feijão: https://www.mg.gov.br/agricultura/noticias/feijao-mineiro-medida-sanitaria-protege-lavouras-e-impulsiona-economia-do-setor-em-minas
- BA, ADAB (prorrogação do algodão em 2025): https://www.ba.gov.br/seagri/noticias/2025-09/1000116/adab-prorroga-inicio-do-vazio-sanitario-em-regioes-produtoras-de-algodao
- DF, SEAGRI (soja 2026): https://agenciabrasilia.df.gov.br/w/alerta-aos-produtores-vazio-sanitario-da-soja-comeca-em-julho-no-df

**Secundárias (usar só como pista; exigem conferência no oficial)**
- LegisWeb, IN Conjunta INDEA/SEDEC 1/2023 (MT): https://www.legisweb.com.br/legislacao/?id=460054
- LegisWeb, Portaria AGED 1.059/2026 (MA): https://www.legisweb.com.br/legislacao/?id=496278
- LegisWeb, Portaria ADAB 77/2025 (BA): https://www.legisweb.com.br/legislacao/?id=483198
- AIBA, circular sobre a Portaria ADAB 40/2026: https://aiba.org.br/wp-content/uploads/2026/06/circular-30-2026-06-22.pdf
- Revista Cultivar, algodão MT 2026/27: https://www.revistacultivar.com.br/noticias/mato-grosso-mantem-vazio-sanitario-do-algodao-para-2026-27
- Revista Cultivar, soja 2026/27: https://revistacultivar.com.br/noticias/ministerio-da-agricultura-define-vazio-sanitario-da-soja-2026-27
- CNA, MT soja 2026: https://cnabrasil.org.br/noticias/calendario-da-soja-em-mt-mantem-vazio-sanitario-de-junho-a-setembro-para-2026
- Conexão Tocantins, IN ADAPEC 02/2026: https://conexaoto.com.br/2026/02/24/adapec-estabelece-novas-regras-fitossanitarias-para-o-cultivo-de-algodao-no-tocantins
- Revista Cultivar, SP soja (Res. SAA 87/2024): https://revistacultivar.com.br/noticias/vazio-sanitario-da-soja-inicia-no-dia-1o-de-junho-em-sao-paulo
- Revista Cultivar, MS declaração de soja: https://www.revistacultivar.com.br/noticias/area-plantada-de-soja-deve-ser-declarada-ate-janeiro-em-ms
