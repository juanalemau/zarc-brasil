# dados/curados/

Dicionários pequenos, versionados no Git (o histórico do Git é o histórico do dicionário) e publicados pela API.

| Arquivo | Conteúdo | Como é feito |
|---|---|---|
| `municipios.csv` | 5.571 municípios do IBGE + 2 áreas não municipais do RS que aparecem na tábua (`4300001`, `4300002`) | gerado: `python -m zarc_pipeline.dicionarios` (API de Localidades do IBGE) |
| `municipio_grafias.csv` | grafias da tábua diferentes do nome oficial do IBGE (acentos, nomes antigos, municípios renomeados, erros de codificação) | gerado a partir das tábuas |
| `decendios.csv` | os 36 decêndios do ano (`dec1` = 01–10/jan … `dec36` = 21–31/dez) | gerado |
| `codigos.csv` | significado de cada código (solo, ciclo, clima, manejo, nível de manejo, risco), com `certeza` (`oficial` / `inferido`) e `fonte` | **curado à mão**, validado pelo `especialista-agro` |
| `codigos_observados.csv` | todos os valores de código vistos nas 12 tábuas | gerado; um teste garante que `codigos.csv` cobre tudo |
| `culturas.csv` | as 98 culturas com `cultura_id` estável (slug que nunca muda), `grupo` para busca ampla, `tipo_safra` e `na_api` (soja e milhos no MVP) | **curado à mão** |
| `cultura_safra.csv` | equivalência: cada `safra` + `cod_cultura` + nome original da tábua → `cultura_id`, com o manejo/clima que estava só no nome (`Trigo Irrigado` → `trigo` + `irrigado`), `certeza` e `fonte` | **curado à mão**; renomeações iguais às da [agrobr](https://github.com/bruno-portfolio/agrobr) (MIT) |
| `culturas_observadas.csv` | todas as combinações safra + código + nome vistas nas 12 tábuas | gerado; um teste garante que `cultura_safra.csv` cobre tudo |

`certeza = inferido` quer dizer: não há documento primário confirmando (o dicionário de dados oficial sumiu do portal em 24/11/2026). A API devolve a certeza junto do rótulo.

Para regenerar (precisa das tábuas baixadas pela coleta):

```
cd pipeline
uv run python -m zarc_pipeline.coleta --estado ~/.local/share/zarc-brasil/estado --downloads ~/.local/share/zarc-brasil/dl
uv run python -m zarc_pipeline.dicionarios --saida ../dados/curados --tabuas ~/.local/share/zarc-brasil/dl
```

### Quando o MAPA publicar uma safra nova

O teste `test_toda_cultura_vista_nas_tabuas_tem_equivalencia` falha e lista as combinações novas. Para cada uma, acrescente uma linha em `cultura_safra.csv`:

- **mesmo nome de antes** → mesmo `cultura_id`, `certeza = oficial`, `fonte = nome na tábua de risco do MAPA`;
- **nome novo para uma cultura que já existe** (mesmo `Cod_Cultura`, ou manejo/clima que saiu do nome) → `cultura_id` antigo, `certeza = inferido`, explicando a renomeação na `fonte`;
- **cultura nova** → nova linha em `culturas.csv` também. O `cultura_id` nunca muda depois de publicado.

Nas tábuas até 2023/24 as colunas de manejo e clima vêm vazias: o manejo só aparece no nome (`Trigo Irrigado`), por isso o `manejo_implicito`.
