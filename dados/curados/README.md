# dados/curados/

Dicionários pequenos, versionados no Git (o histórico do Git é o histórico do dicionário) e publicados pela API.

| Arquivo | Conteúdo | Como é feito |
|---|---|---|
| `municipios.csv` | 5.571 municípios do IBGE + 2 áreas não municipais do RS que aparecem na tábua (`4300001`, `4300002`) | gerado: `python -m zarc_pipeline.dicionarios` (API de Localidades do IBGE) |
| `municipio_grafias.csv` | grafias da tábua diferentes do nome oficial do IBGE (acentos, nomes antigos, municípios renomeados, erros de codificação) | gerado a partir das tábuas |
| `decendios.csv` | os 36 decêndios do ano (`dec1` = 01–10/jan … `dec36` = 21–31/dez) | gerado |
| `codigos.csv` | significado de cada código (solo, ciclo, clima, manejo, nível de manejo, risco), com `certeza` (`oficial` / `inferido`) e `fonte` | **curado à mão**, validado pelo `especialista-agro` |
| `codigos_observados.csv` | todos os valores de código vistos nas 12 tábuas | gerado; um teste garante que `codigos.csv` cobre tudo |

`certeza = inferido` quer dizer: não há documento primário confirmando (o dicionário de dados oficial sumiu do portal em 24/11/2026). A API devolve a certeza junto do rótulo.

Para regenerar (precisa das tábuas baixadas pela coleta):

```
cd pipeline
uv run python -m zarc_pipeline.coleta --estado ~/.local/share/zarc-brasil/estado --downloads ~/.local/share/zarc-brasil/dl
uv run python -m zarc_pipeline.dicionarios --saida ../dados/curados --tabuas ~/.local/share/zarc-brasil/dl
```
