# E5: conferencia da historia dos clubes (parcial, Serie A, parada para a Partida 2D)

Status: **nada em `dados_clubes.py` foi alterado ainda.** Esta nota guarda o que 5 leituras da Wikipedia pt
(2026-12-02, via subagentes `web-fetch`, 4 clubes cada) apuraram, para retomar sem refazer. A regra dura da
tarefa: so corrigir com **fonte verificavel citada na PR (antes/depois com link)**; na duvida, nao mudar. Os
relatorios dizem quais trechos vieram "verbatim" e quais de resumo do modelo; so o verbatim serve de fonte.
A carreira comeca em 2026 e o arquivo vai "ate a temporada 2025": **titulos de 2026 que a Wikipedia ja lista
nao entram** (Flamengo Brasileirao 2026, Palmeiras Libertadores 2026, Corinthians Supercopa 2026, Vitoria
Copa do Nordeste 2026...).

## Sem divergencia (fundacao, cidade, titulos e anos conferem)
Sao Paulo, Fluminense, Santos, Red Bull Bragantino (Paulista=1 e o de 1990; Serie B 1989 e 2019), Vasco
(quase tudo por resumo: reler), Sport (1987 e reconhecido: "sete titulos com chancela da CBD/CBF ... 1987"),
Internacional, Fortaleza (CdN 2019/2022/2024 e Serie B 2018), Juventude (pagina nao abriu: URL certa e
"Esporte Clube Juventude" ou similar; **nao conferido**).

## Divergencias claras ate 2025 (candidatas a correcao; reconferir a fonte antes de editar)
| Clube | Campo | Nosso | Fonte | Fonte (URL) |
|---|---|---|---|---|
| Ceara | Copa do Nordeste | 2015, 2020 | 2015, 2020 e **2023** ("o tricampeonato da Copa do Nordeste, conquistados em 2015, 2020 e 2023") | https://pt.wikipedia.org/wiki/Cear%C3%A1_Sporting_Club |
| Mirassol | titulos nacionais | nenhum | Serie C **2022**, Serie D **2020** (secao Titulos, texto literal) | https://pt.wikipedia.org/wiki/Mirassol_Futebol_Clube |

## Estadual ausente (hoje `None`): a pagina traz a contagem (confirmar que e "ate 2025", ver o ultimo ano da lista)
Atletico-MG **50** Mineiro (literal; lista 1915-2025), Bahia **52** Baiano (literal), Fortaleza **47** (intro),
Ceara **47** (intro e tabela), Sport **44** (literal; a lista de anos tem 46: conflito na pagina), Vitoria **30**
(literal; a pagina se contradiz em 1966 e na decada de 90: duvida). Mirassol: so A3 1997 (sem A1).

## Duvidas (NAO mudar sem fonte melhor)
- Estadual com 2026 ou criterio: Palmeiras 26 x 27 ("vinte e sete conquistas ... mais dois titulos extra"),
  Cruzeiro 38 x 39 (a lista do corpo vai ate 2026), Gremio 43 x 44 (conferir se o 44o e 2026), Flamengo 39 x 40
  (1979-I e 1979-II contados separados), Inter 46 (intro diz 45, tabelas 46).
- Atletico-MG Brasileirao 1937: a pagina liga o 1937 a "Copa dos Campeoes de 1937 (FBF)"; **abrir a referencia
  e o site da CBF** antes de decidir se sai.
- Botafogo fundacao: 1894 (Regatas), 1904 (Futebol), 1942 (fusao): ambigua. Cruzeiro: 1921 (Palestra) x 1942.
- Fora do escopo: capacidade/estadio (mexe na economia: so relatar), forca/overall.

## Falta
1. Juventude (URL certa), Vasco (reler verbatim), Serie B (20 clubes), e as duvidas acima com fonte primaria (CBF).
2. Decidir o criterio do estadual (ate 2025) e a lista de competicoes (Serie D existe em `titulos`?).
3. Editar `dados_clubes.py` so com a tabela antes/depois e o link na PR; testes em `testes/`; save antigo abre
   (a historia vem do arquivo, nao do save).
