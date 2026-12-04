# Mundo 2027: temporada inicial e composição das séries

**Data**: 2026-12-03 · **Decisão do Kauã**: a carreira nova começa em **2027**, depois do acesso e do descenso de 2026 · **Código**: `brasfut.py`
(`TEMPORADA_INICIAL`, `CLUBES_A` a `CLUBES_D`, `classificados_2027`), `dados_clubes.py` (`CLASSIFICADOS_2027`, títulos de 2026) · **Testes**: `testes/test_mundo_2027.py`.
Só carreira nova: save aberto não muda.

## 1. Fontes (CBF, ge e oGol; sem Wikipédia truncada para a composição)

| Dado | Fonte |
|---|---|
| Série A 2026: tabela final (38 rodadas, encerrada em 02/12/2026); rebaixados Botafogo, Internacional, Remo e Chapecoense | [oGol, edição 210277](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277) |
| Série B 2026: tabela final e play-offs de acesso (Fortaleza 2 x 1 Criciúma e Vila Nova 3 x 1 Atlético-GO no agregado); rebaixados Avaí, Londrina, América-MG e Ponte Preta | [oGol, edição 210278](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278): 1º Novorizontino 73, 2º Juventude 71, 3º Vila Nova 66, 4º Fortaleza 65, 5º Criciúma 62; 17º a 20º Avaí 43, Londrina 35, América-MG 29, Ponte Preta 15 |
| Série C 2026: campeão Maringá (final em 24/10/2026); acessos Maringá, Ferroviária, Santa Cruz e Inter de Limeira; rebaixados Itabaiana e Confiança (só 2: a C passa a 24 clubes em 2027); os 6 acessos da D (ABC, ASA, Gama, Goiatuba, Nacional-AM, Uberlândia) | [CBF, 24/10/2026](https://www.cbf.com.br/futebol-brasileiro/noticias/campeonato-brasileiro-serie-c/a/titulo-do-maringa-encerra-ultima-serie-c-com-20-clubes); os 24 da C 2027 em [ABC do ABC, 14/11/2026](https://abcdoabc.com.br/serie-c-2027-tem-todos-os-times-definidos) |
| Série D 2026: final Uberlândia 3 x 1 ASA (13/09/2026); playoffs de acesso Goiatuba e Nacional-AM | [oGol, edição 212952](https://www.ogol.com.br/edicao/brasileirao-serie-d-2026/212952) |
| Libertadores e Sul-Americana 2027 (vagas brasileiras) | Wikipédia en, [Libertadores 2027](https://en.wikipedia.org/wiki/2027_Copa_Libertadores) e [Sul-Americana 2027](https://en.wikipedia.org/wiki/2027_Copa_Sudamericana) (páginas de 03/12/2026; **conferir no ge/CBF depois de 06/12**); Libertadores 2026: campeão Palmeiras (1 x 0 no Estudiantes, 28/11/2026) |
| Porte: Ranking Nacional de Clubes da CBF 2026 | [release da CBF](https://www.cbf.com.br/a-cbf/noticias/informes-cbf/a/cbf-divulga-ranking-nacional-de-clubes-e-de-federacoes-do-futebol-masculino-para-2026) (top 5 e 10º); tabela completa em [Campeões do Futebol](https://www.campeoesdofutebol.com.br/ranking-oficial-de-clubes-da-cbf-para-2026.html), cujas posições 1 a 45 batem com a [Itatiaia](https://www.itatiaia.com.br/esportes/futebol/futebol-nacional/cbf-divulga-ranking-nacional-de-clubes-e-federacoes-para-2026-veja-lista/) |

## 2. Composição de 2027

- **Série A (20)** = A 2026 sem os rebaixados + os 4 acessos da B: Flamengo, Corinthians, Palmeiras, Atlético-MG, São Paulo, Fluminense, Bahia, Athletico-PR, Vasco, Cruzeiro, Grêmio, Fortaleza, Santos, Bragantino, Juventude, Vitória, Coritiba, Mirassol, Vila Nova, Novorizontino. **Fortaleza venceu o Criciúma** (oGol), então o Criciúma fica na B.
- **Série B (20)** = os 4 rebaixados da A (Botafogo, Internacional, Remo, Chapecoense) + os 12 que ficaram (Ceará, Sport, Atlético-GO, Botafogo-SP, CRB, Criciúma, Cuiabá, Goiás, Náutico, Operário-PR, São Bernardo, Athletic) + os 4 acessos da C (Maringá, Ferroviária, Santa Cruz, Inter de Limeira).
- **Série C (20 dos 24 reais)**: a C de 2027 tem 24 clubes (os 14 que ficaram, os 4 rebaixados da B e os 6 acessos da D) e o jogo é fixo em 20 por série. **Regra: ficam os 20 de melhor posição no ranking da CBF 2026**; saem os 4 de pior posição, os de menor porte: Uberlândia (143º), Goiatuba (146º), Nacional-AM (185º) e Gama (217º). Ficam ABC, América-MG, Anápolis, ASA, Avaí, Amazonas, Barra, Botafogo-PB, Brusque, Caxias, Figueirense, Floresta, Guarani, Ituano, Londrina, Maranhão, Paysandu, Ponte Preta, Volta Redonda e Ypiranga.
- **Série D (20)**: a D real tem 96 clubes e o jogo usa 20: os 2 rebaixados da C (Confiança, Itabaiana) + os clubes do jogo que estão na lista da D 2026 e não subiram (CSA, Sampaio Corrêa, Tombense, Retrô, Portuguesa, América-RN, Brasil de Pelotas, São José-RS, Marcílio Dias, Nova Iguaçu, Águia de Marabá, Sergipe, Altos, Aparecidense, Treze, Ferroviário, Cascavel, Porto Velho). Saem do jogo **Joinville e Central** (os 2 de pior ranking entre os candidatos) e **Campinense e Boavista** (não aparecem na lista de 96 da D 2026 da Wikipédia pt: conferir na CBF).
- **Clubes que não existiam no jogo** (dados mínimos e elenco gerado; estádio e capacidade conferidos em `docs/estadios-2027.md`): Inter de Limeira (SP, B), ASA (AL, C), Barra (SC, C) e Maranhão (MA, C). O Mosaico preenche o elenco real de A e B (inclui o Inter de Limeira).

## 3. Libertadores, Sul-Americana e Copa do Brasil de 2027

`dados_clubes.CLASSIFICADOS_2027` (lido por `classificados_2027` no mundo novo; antes a Libertadores era "os 8 de maior reputação"):

- **Libertadores (8 vagas do Brasil)**: Palmeiras (campeão da Libertadores 2026), Flamengo (campeão da A), Cruzeiro, Fluminense, Bahia, **Grêmio (vaga da Copa do Brasil)**, Athletico-PR e Santos (fase preliminar).
- **Sul-Americana**: Bragantino, Vasco, Atlético-MG, São Paulo, Corinthians e Coritiba (as 6 vagas) + Vitória e Mirassol (14º e 15º da A 2026), que completam as 8 do jogo.
- **Copa do Brasil**: a final de 06/12/2026 (Grêmio x Palmeiras) dá vaga aos **dois finalistas** (campeão direto nos grupos, vice na fase preliminar; [Folha Vitória](https://www.folhavitoria.com.br/esportes/libertadores-2027-quem-ja-garantiu-vaga-e-quem-ainda-tem-chances-de-classificacao/), [Olympics.com](https://www.olympics.com/pt/noticias/copa-libertadores-2027-times-classificados)). O Grêmio está na Libertadores de qualquer jeito e o Palmeiras já entrou como campeão de 2026, então a lista não depende do resultado.
- **Copa do Brasil 2027**: 64 times como antes (A + B + C + 4 da D); a real foi ampliada para 126 clubes em 2026, e a de 2026 só termina em 06/12 (título pendente, fora da `HISTORIA`).

## 4. Reputação pelo ranking CBF 2026

`reputacao` passa a ser número interno (a tela de escolha mostra a força do elenco na etapa 2). Os 80 clubes recebem **os mesmos valores de antes, redistribuídos na ordem de pontos do ranking CBF 2026**: a distribuição e a escala da economia (caixa, receita, nível do elenco gerado) não mudam, só quem ocupa cada degrau. O ranking mede porte competitivo, não torcida nem receita, e premia copas (Corinthians é o 2º, Palmeiras o 3º).

| Série 2027 | Clube | UF | Reputação antes | Reputação depois | Série no jogo antigo |
|---|---|---|---|---|---|
| A | Flamengo | RJ | 92 | 92 | A |
| A | Corinthians | SP | 85 | 91 | A |
| A | Palmeiras | SP | 91 | 86 | A |
| A | Atletico-MG | MG | 83 | 85 | A |
| A | Sao Paulo | SP | 85 | 85 | A |
| A | Fluminense | RJ | 81 | 83 | A |
| A | Bahia | BA | 79 | 82 | A |
| A | Athletico-PR | PR | 72 | 82 | B |
| A | Vasco da Gama | RJ | 78 | 81 | A |
| A | Cruzeiro | MG | 82 | 79 | A |
| A | Gremio | RS | 82 | 78 | A |
| A | Fortaleza | CE | 76 | 77 | A |
| A | Santos | SP | 77 | 72 | A |
| A | Red Bull Bragantino | SP | 72 | 72 | A |
| A | Juventude | RS | 63 | 70 | A |
| A | Vitoria | BA | 67 | 66 | A |
| A | Coritiba | PR | 66 | 61 | B |
| A | Mirassol | SP | 61 | 55 | A |
| A | Vila Nova | GO | 52 | 54 | B |
| A | Novorizontino | SP | 51 | 52 | B |
| B | Botafogo | RJ | 86 | 82 | A |
| B | Internacional | RS | 82 | 76 | A |
| B | Atletico-GO | GO | 60 | 69 | B |
| B | Ceara | CE | 70 | 63 | A |
| B | Cuiaba | MT | 58 | 62 | B |
| B | Goias | GO | 62 | 61 | B |
| B | Sport | PE | 69 | 60 | A |
| B | CRB | AL | 52 | 58 | B |
| B | Criciuma | SC | 56 | 56 | B |
| B | Operario-PR | PR | 48 | 54 | B |
| B | Chapecoense | SC | 55 | 52 | B |
| B | Botafogo-SP | SP | 46 | 51 | B |
| B | Remo | PA | 53 | 47 | B |
| B | Nautico | PE | 48 | 43 | C |
| B | Athletic | MG | 43 | 39 | B |
| B | Ferroviaria | SP | 46 | 38 | B |
| B | Sao Bernardo | SP | 39 | 36 | C |
| B | Maringa | PR | 35 | 36 | C |
| B | Inter de Limeira | SP | – | 29 | novo (dados mínimos) |
| B | Santa Cruz | PE | 40 | 26 | D |
| C | America-MG | MG | 61 | 67 | B |
| C | Avai | SC | 54 | 53 | B |
| C | Brusque | SC | 38 | 48 | C |
| C | Paysandu | PA | 54 | 48 | B |
| C | Ponte Preta | SP | 47 | 47 | C |
| C | Amazonas | AM | 47 | 46 | B |
| C | Ituano | SP | 40 | 46 | C |
| C | Volta Redonda | RJ | 44 | 44 | B |
| C | Guarani | SP | 46 | 43 | C |
| C | ABC | RN | 44 | 42 | C |
| C | Londrina | PR | 42 | 41 | C |
| C | Ypiranga | RS | 36 | 40 | C |
| C | Botafogo-PB | PB | 39 | 39 | C |
| C | Caxias | RS | 33 | 36 | D |
| C | Figueirense | SC | 43 | 35 | C |
| C | Floresta | CE | 34 | 34 | C |
| C | Anapolis | GO | 32 | 30 | C |
| C | ASA | AL | – | 30 | novo (dados mínimos) |
| C | Maranhao | MA | – | 27 | novo (dados mínimos) |
| C | Barra | SC | – | 26 | novo (dados mínimos) |
| D | CSA | AL | 42 | 46 | C |
| D | Tombense | MG | 36 | 44 | C |
| D | Sampaio Correa | MA | 41 | 42 | C |
| D | Retro | PE | 34 | 40 | C |
| D | Confianca | SE | 37 | 38 | C |
| D | Aparecidense | GO | 24 | 37 | D |
| D | Ferroviario | CE | 31 | 34 | D |
| D | America-RN | RN | 36 | 33 | D |
| D | Sao Jose-RS | RS | 30 | 33 | D |
| D | Altos | PI | 25 | 33 | D |
| D | Nova Iguacu | RJ | 29 | 32 | D |
| D | Brasil de Pelotas | RS | 31 | 31 | D |
| D | Aguia de Maraba | PA | 27 | 31 | D |
| D | Cascavel | PR | 29 | 30 | D |
| D | Porto Velho | RO | 23 | 29 | D |
| D | Sergipe | SE | 26 | 28 | D |
| D | Itabaiana | SE | 33 | 27 | C |
| D | Treze | PB | 30 | 25 | D |
| D | Marcilio Dias | SC | 27 | 24 | D |
| D | Portuguesa | SP | 38 | 23 | D |


## 5. Títulos de 2026 na ficha do clube

`HISTORIA` passa a ir até 2026: Flamengo (Brasileirão, 9º título), Palmeiras (Libertadores, 4º) e Novorizontino (Série B). Maringá (Série C) não tem entrada em `HISTORIA`. Copa do Brasil e estaduais de 2026 ficam fora (final em 06/12; estaduais sem fonte conferida). Saíram as entradas de Joinville e Campinense (clubes que deixam o jogo).

## 6. Gates

<!--GATES-->

## 7. O que fica para a etapa 2 e limites

- **Etapa 2, feita (moral inicial da B e da C):** `SITUACAO_2026` cobre a A, a B e a C de 2026 (posição e forma, oGol 210278 e 210279), cada clube medido contra os 20 da sua série: acessos abrem em alta (Novorizontino +10, Juventude +4; Maringá +7, Santa Cruz +7, Ferroviária +5 e Inter de Limeira +5), rebaixados em baixa (Ponte Preta e América-MG -6; Itabaiana -6 e Confiança -9; os da A, como já era). A D fica sem moral (96 clubes, sem fonte por clube). Detalhes, convenção da C e tabela antes/depois em `docs/situacao-inicial.md`.
- **Etapa 2, aberta:** caixa pela receita real, limite conhecido registrado em `docs/situacao-inicial.md` (a EY só publica receita de 7 dos 20 clubes; decisão de não mexer na escala, que sustenta as metas da E4).
- Elencos reais de A e B (40 clubes) são do Mosaico; C e D seguem gerados.
- Estaduais: o jogo tem 80 clubes e a composição por UF mudou (Bahia, com 2 clubes, continua sem campeonato próprio).
- Estádio e capacidade de Inter de Limeira, ASA, Barra e Maranhão: conferidos em `docs/estadios-2027.md` (eram estimativas).
