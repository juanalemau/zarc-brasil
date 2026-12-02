# zarc-brasil

API **pública e gratuita** com o calendário do **ZARC** (Zoneamento Agrícola de Risco Climático) de todo o Brasil — por município, cultura, tipo de solo, ciclo e safra — mais as **regras estaduais** (vazio sanitário, calendário de semeadura) e um feed de **novidades**.

> Status: 🧭 fase de concepção. Nada para consumir ainda.

## Por quê

Os dados do ZARC são públicos (MAPA, portal de dados abertos), mas estão espalhados em CSVs grandes e portarias em PDF. As regras estaduais não têm fonte única. Este projeto junta tudo, com histórico por safra, numa API aberta para devs e para quem trabalha no agro.

## Fontes oficiais

- [Tábua de risco do ZARC — dados abertos MAPA](https://dados.agricultura.gov.br/dataset/tabua-de-risco-zoneamento-agricola-de-risco-climatico) (CC-BY)
- [Portarias do ZARC por estado e safra — MAPA](https://www.gov.br/agricultura/pt-br/assuntos/riscos-seguro/programa-nacional-de-zoneamento-agricola-de-risco-climatico)
- Normas das agências estaduais de defesa agropecuária (a mapear)

Os dados pertencem às fontes oficiais e são citados em cada resposta. Este projeto **não substitui** a consulta à portaria oficial para crédito rural, Proagro ou seguro.

## Documentação do projeto

- [Visão e arquitetura inicial](docs/visao.md)
- [Decisões](docs/decisoes.md)
- [Pesquisa de mercado e concorrentes](docs/pesquisa/)

## Licença

Código: [MIT](LICENSE). Dados derivados: [CC BY 4.0](LICENSE-DADOS.md), com atribuição às fontes oficiais. Créditos: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
