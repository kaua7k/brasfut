# E5: conferencia da historia dos clubes (`dados_clubes.py`)

Regra dura: so corrige numero com **fonte verificavel**; na duvida, nao muda. Escopo: fundacao, cidade, apelido,
titulos nacionais/continentais e estadual, **ate a temporada 2025** (a carreira comeca em 2026: titulos de 2026 ficam
de fora). Fora do escopo: forca/overall/economia, capacidade/estadio.

Fonte: o **wikitexto** (`action=raw`) das paginas da Wikipedia pt, lido literalmente em 2026-12-02 (nada de resumo).
O ano de cada titulo vem da tabela de campeoes da competicao; o numero do estadual vem da tabela "por clube" do
campeonato estadual (contagem e lista de anos conferem entre si).

## O que mudou (so acrescimos; nenhum numero existente estava errado)
| Clube | Campo | Antes | Depois | Fonte |
|---|---|---|---|---|
| Ceara | Copa do Nordeste | 2015, 2020 | 2015, 2020, **2023** | [CdN, tabela "Por clube": 3 (2015, 2020 e 2023)](https://pt.wikipedia.org/wiki/Copa_do_Nordeste_de_Futebol) |
| Sport | Copa do Nordeste | nenhum | **1994, 2000, 2014** | idem: Sport 3 (1994, 2000 e 2014) |
| Sampaio Correa | CdN / Serie B / C / D | nenhum | 2018 / 1972 / 1997 / 2012 | CdN, [Serie B](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_-_S%C3%A9rie_B), [C](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_-_S%C3%A9rie_C), [D](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_-_S%C3%A9rie_D) |
| America-RN | CdN / Serie D | nenhum | 1998 / 2022 | CdN, Serie D |
| Santa Cruz | CdN / Serie C | nenhum | 2016 / 2013 | CdN, Serie C |
| Mirassol | Serie C / Serie D | nenhum | 2022 / 2020 | Serie C (tabela de campeoes), Serie D |
| Vila Nova | Serie C | nenhum | 1996, 2015, 2020 | Serie C |
| Atletico-GO | Serie B / Serie C | nenhum | 2016 / 1990, 2008 | Serie B, Serie C |
| Joinville | Serie B / Serie C | nenhum | 2014 / 2011 | Serie B, Serie C |
| Chapecoense | Serie B | nenhum | 2020 | Serie B |
| Londrina | Serie B | nenhum | 1980 | Serie B |
| Portuguesa | Serie B | nenhum | 2011 | Serie B |
| Ituano | Serie C | nenhum | 2003, 2021 | Serie C |
| ABC, Amazonas, America-MG, Avai, CSA, Criciuma, Nautico, Operario-PR, Ponte Preta, Red Bull Bragantino, Remo, Volta Redonda | Serie C | nenhum | ABC 2010; Amazonas 2023; America-MG 2009; Avai 1998; CSA 2017; Criciuma 2006; Nautico 2019; Operario-PR 2018; Ponte Preta 2025; RB Bragantino 2007; Remo 2005; Volta Redonda 2024 | Serie C |
| Operario-PR, Botafogo-PB, Botafogo-SP, Volta Redonda | Serie D | nenhum | 2017; 2013; 2015; 2016 | Serie D |
| Sao Paulo | Copa Conmebol / Supercopa Libertadores | nenhum | 1994 / 1993 | [Copa CONMEBOL de 1994](https://pt.wikipedia.org/wiki/Copa_CONMEBOL_de_1994), [Supercopa Sul-Americana](https://pt.wikipedia.org/wiki/Supercopa_Sul-Americana) |
| Flamengo | Copa Mercosul / Copa dos Campeoes | nenhum | 1999 / 2001 | [Copa Mercosul](https://pt.wikipedia.org/wiki/Copa_Mercosul), [Copa dos Campeoes (CBF)](https://pt.wikipedia.org/wiki/Copa_dos_Campe%C3%B5es_(CBF)) |
| Palmeiras | Copa dos Campeoes | nenhum | 2000 | Copa dos Campeoes (CBF) |

### Estadual (antes `None`, a tela nao mostrava)
| Clube | Depois | Fonte |
|---|---|---|
| Atletico-MG | Mineiro **50** | [Campeonato Mineiro](https://pt.wikipedia.org/wiki/Campeonato_Mineiro_de_Futebol_Masculino): 50 anos listados, ultimo 2025; a pagina diz "dados atualizados ate" o Modulo I de 2025 |
| Bahia | Baiano **51** | [Campeonato Baiano](https://pt.wikipedia.org/wiki/Campeonato_Baiano_de_Futebol_Masculino): tabela diz 52, a lista de anos termina em 2025 e **2026**; ate 2025 sao 51 |
| Vitoria | Baiano **30** | idem: 30, lista termina em 2024 (a pagina lista tambem o 1999 para Bahia e Vitoria) |
| Ceara | Cearense **47** | [Campeonato Cearense](https://pt.wikipedia.org/wiki/Campeonato_Cearense_de_Futebol_Masculino): 47, ultimo 2025 |
| Fortaleza | Cearense **46** | idem: tabela diz 47, a lista termina em 2026; ate 2025 sao 46 |
| Sport | Pernambucano **45** | [Campeonato Pernambucano](https://pt.wikipedia.org/wiki/Campeonato_Pernambucano_de_Futebol_Masculino): tabela diz 46, a lista termina em 2026; ate 2025 sao 45 |

## Conferido e sem divergencia
- Fundacao e cidade dos **58** clubes do arquivo (infobox e texto de cada clube): batem. Botafogo (1894/1904/1942) e Cruzeiro (1921/1942) sao
  ambiguos na propria fonte: **nao mudados**.
- Titulos de Brasileirao A (Taca Brasil e Robertao contam, como a CBF unificou), Copa do Brasil, Libertadores, Sul-Americana, Recopa,
  Supercopa do Brasil, Copa Conmebol, Copa Mercosul, Copa dos Campeoes, Supercopa Libertadores, Serie B/C/D e Copa do Nordeste:
  todos conferem com a tabela de campeoes (so os acrescimos acima faltavam).
- Estadual do Rio (Flamengo 39, Fluminense 33, Vasco 24, Botafogo 21): batem (Flamengo 40 na fonte com 2026 = 39 ate 2025).
- Estadual mineiro do Cruzeiro: 39 na fonte, a lista termina em 2026 (o titulo de 2026 e do Cruzeiro); ate 2025 sao **38**, como ja estava. Resolve a duvida 38 x 39.
- Cearense do Ceara (47): a fonte conta os torneios da Liga Metropolitana de 1915 a 1919 (ato da FCF citado na pagina); so a era da federacao seriam 42. Mantido o criterio da fonte.

## Armadilhas evitadas (nome parecido, clube diferente)
- **Serie B 1971, "Villa Nova"**: e o Villa Nova de Nova Lima (MG), nao o Vila Nova de Goiania. Nao entrou.
- **Serie D 2018 e 2023, "Ferroviario"**: e o Ferroviario-CE, nao a Ferroviaria de Araraquara. Nao entrou.
- **Serie C 1994, "Gremio Esportivo Novorizontino"**: o Novorizontino de hoje diz na propria pagina que foi fundado em 2010; titulo
  do clube anterior. Nao entrou (na duvida, nao muda).

## Nao mudado por duvida / nao conferido
- Estadual com criterio ou ano: Palmeiras 26 x 27, Gremio 43 x 44, Inter 46 x 45 (Paulista e Gaucho nao foram
  relidos nesta rodada).
- Atletico-MG Brasileirao 1937 (Torneio dos Campeoes da FBF, reconhecido pela CBF em 2023): a pagina o lista como titulo; mantido.
- Mundial de Clubes: nao relido linha a linha. Apelidos: nao conferidos.
- Titulos de 2026 que a Wikipedia ja lista (Flamengo Brasileirao e Palmeiras Libertadores 2026, Vitoria Copa do Nordeste 2026, Novorizontino
  Serie B 2026, entre outros) **nao entram**: a carreira comeca em 2026.
