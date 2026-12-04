# Situação inicial dos clubes brasileiros: moral e caixa pela realidade de dezembro de 2026

**Data**: 2026-12-03 · **Pedido**: Kauã (**só carreira nova**; o save atual não muda) · **Código**: `dados_clubes.SITUACAO_2026` (fatos) e
`brasfut.aplicar_situacao_inicial` (a conta, chamada no fim de `criar_mundo`, depois dos elencos) · **Testes**: `testes/test_situacao_inicial.py`.

## 1. O que muda

Antes, a moral de cada jogador nascia sorteada (55 a 80) e o caixa de abertura vinha só de `reputação² × 3800 × múltiplo da série` mais um
sorteio pequeno: nenhum dado por clube. Agora, para os clubes brasileiros com dado:

- **Moral**: o elenco (profissionais e base) abre com a moral deslocada de -10 a +10 pontos conforme a fase real. Boa fase e clube acima do que a
  reputação pedia abrem com moral alta; rebaixado ou abaixo da reputação abre com moral baixa. A moral de **quem joga** volta à média de 65 em ~10 jogos
  (12% por jogo); reserva que não entra em campo mantém o deslocamento até jogar. É um começo de carreira com clima, não uma regra permanente.
- **Caixa**: multiplicado pela dívida líquida real do clube (sem dívida ×1,6; baixa ×1,3; média ×1,0; alta ×0,6; crítica ×0,35).
- **Não muda**: overall, potencial, reputação, receita, folha, nem a ordem do sorteio (a mesma semente gera o mesmo mundo de antes, só com esses
  dois números deslocados). Clube sem dado (série D, Europa, resto do mundo) fica como era. Save antigo nunca passa por aqui.

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Classificação final do Brasileirão Série A 2026 (38 rodadas, encerrado em 02/12/2026), campeão e rebaixados | [oGol, edição 210277](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277) e infobox da [Wikipédia (en)](https://en.wikipedia.org/wiki/2026_Campeonato_Brasileiro_S%C3%A9rie_A) e da [Wikipédia (pt)](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_de_2026_-_S%C3%A9rie_A) |
| Série B 2026: tabela final (20 clubes) e forma das rodadas 34 a 38 de cada um (50 jogos, conferidos jogo a jogo); acessos Novorizontino, Juventude, Vila Nova e Fortaleza, descenso de Avaí, Londrina, América-MG e Ponte Preta | [oGol, edição 210278](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278) e calendário, páginas [7](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=7) e [8](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=8); posições e placares de amostra conferidos na [Wikipédia (en)](https://en.wikipedia.org/wiki/2026_Campeonato_Brasileiro_S%C3%A9rie_B) e na [Wikipédia (pt)](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_de_2026_-_S%C3%A9rie_B) |
| Série C 2026: tabela da 1ª fase (20 clubes, 19 rodadas), 2ª fase e final (Maringá campeão, 3 x 2 no agregado), classificação geral e forma das rodadas 15 a 19 de cada clube (50 jogos); acessos Maringá, Ferroviária, Santa Cruz e Inter de Limeira, descenso de Itabaiana e Confiança | [oGol, edição 210279](https://www.ogol.com.br/edicao/brasileirao-serie-c-2026/210279) e calendário (páginas 2 a 4); tabela da 1ª fase, classificação geral e 10 placares de amostra conferidos na [Wikipédia (pt)](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_de_2026_-_S%C3%A9rie_C) |
| Forma da A: resultado das últimas 5 rodadas (34 a 38), do mais antigo ao mais novo | oGol, calendário, páginas [7](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=7) e [8](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=8) |
| Dívida líquida e receita 2025 (R$ mi) | [Times Brasil / CNBC, dados da EY, 22/11/2026](https://timesbrasil.com.br/brasil/clubes-brasileiros-acumulam-r-143-bilhoes-em-dividas-alta-de-46-em-cinco-anos-veja-os-mais-endividados/) |
| Conferência da ordem de grandeza (não entram na conta) | [O Sul / Sports Value, dívida operacional, 30/11/2026](https://www.osul.com.br/atletico-mg-lidera-o-ranking-dos-clubes-mais-endividados-do-brasil-em-2026-veja-a-lista/) e [CNN Brasil, passivo, 07/10/2026](https://www.cnnbrasil.com.br/esportes/futebol/veja-lista-dos-clubes-mais-endividados-do-futebol-brasileiro/) |

As três fontes de dívida usam métricas diferentes (líquida, operacional, passivo total) e discordam entre si (o Cruzeiro é 3º em dívida operacional e
15º em dívida líquida). A conta usa **só a dívida líquida da EY**, a mais completa (20 clubes, com receita para 7). Fortaleza, Ceará, Sport e
Juventude (B em 2026) recebem moral pela B e caixa pela dívida; sem número de dívida na fonte (Athletico-PR, Coritiba, Remo, Chapecoense e os da B sem dívida publicada) só recebe a moral.
**Série C, convenção de posição e forma** (a C não tem uma tabela só: 1ª fase em grupo único de 20 clubes, 2ª fase com os 8 melhores e final): `pos` é a classificação geral (1º a 4º pela 2ª fase e pela final: Maringá, Ferroviária, Santa Cruz e Inter de Limeira; 5º a 8º os eliminados na 2ª fase, na ordem Brusque, Botafogo-PB, Floresta e Paysandu, a mesma da Wikipédia; 9º a 20º a ordem da 1ª fase) e `forma` são as rodadas 15 a 19 da 1ª fase, a única janela que todos os 20 clubes têm em comum. Quem jogou a 2ª fase entra, portanto, com a forma de agosto. **Série D fica de fora**: 96 clubes em vários grupos e nenhuma fonte por clube; os clubes que vieram da D (ABC, ASA e os da D 2027 que já estavam lá) não ganham moral.

## 3. A conta

**Moral** (pontos somados à moral de cada jogador, limitado a ±10):

`0,35 × (ordem pela reputação entre os 20 da mesma série de 2026 − posição final) + 0,30 × (10,5 − posição final) + 0,40 × (pontos das últimas 5 rodadas − 7,5)`

- 1º termo: **rendeu acima ou abaixo do que a reputação pedia** (o Santos é o 13º em reputação e foi 7º: +6; o Botafogo é o 3º e foi 17º: -14).
- 2º termo: a posição absoluta (líder +9,5; lanterna -9,5).
- 3º termo: a fase recente (vitória 3, empate 1; 5 vitórias = +7,5).

**Caixa**: multiplicador pela razão dívida líquida / receita (onde a EY publica a receita: Flamengo, Palmeiras, Botafogo, Corinthians, Atlético-MG,
Cruzeiro, Bahia) ou pelo valor da dívida em R$ mi (nos demais):

| Dívida líquida | Razão dívida/receita | Sem receita na fonte | Caixa |
|---|---|---|---|
| zero (Mirassol, Juventude) | | | ×1,6 |
| baixa | < 0,35 | < R$ 250 mi | ×1,3 |
| média | 0,35 a 1,0 | 250 a 700 | ×1,0 |
| alta | 1,0 a 2,0 | ≥ 700 | ×0,6 |
| crítica | ≥ 2,0 (só o Atlético-MG, 3,0) | não existe sem receita | ×0,35 |

Os números reais são em reais de verdade e a escala do jogo é outra (a receita do jogo para o Flamengo é R$ 248 mi por ano, contra R$ 2,09 bi
real): **só a razão e a posição relativa passam para o jogo**. Constantes e faixas em `brasfut.py` (`MORAL_INICIAL_*`, `CAIXA_*`).

## 4. Antes e depois (média de 3 sementes, mundo 2027)

Moral média do elenco profissional e caixa de abertura (R$ milhões do jogo), sementes 11, 23 e 77, mundo de 2027 (os rebaixados já na B, os acessos na A). "Antes" é o mesmo mundo sem a regra. A tabela inclui os 60 clubes da A, da B e da C de 2026, na ordem da tabela de 2026 de cada série; "Série 2027" mostra para onde foram.

| Serie 2026 | Pos. | Clube | Serie 2027 | Forma (r34-38) | Divida liq. (R$ mi) | Moral antes | Moral depois | Caixa antes (mi) | Caixa depois (mi) |
|---|---|---|---|---|---|---|---|---|---|
| A | 1 | Flamengo | A | VVEEE | 473 | 67.3 | 70.3 | 34.1 | 44.3 |
| A | 2 | Palmeiras | A | VDEDE | 1150 | 68.5 | 70.5 | 29.3 | 29.3 |
| A | 3 | Cruzeiro | A | VVVVV | 335 | 66.9 | 74.9 | 25.9 | 25.9 |
| A | 4 | Fluminense | A | VVVDD | 824 | 68.4 | 71.4 | 28.0 | 16.8 |
| A | 5 | Bahia | A | DEDVV | 168 | 66.3 | 68.3 | 27.5 | 35.8 |
| A | 6 | Athletico-PR | A | DDVDE | - | 68.3 | 69.3 | 27.1 | 27.1 |
| A | 7 | Santos | A | DVDVV | 890 | 68.2 | 72.2 | 21.2 | 12.7 |
| A | 8 | Red Bull Bragantino | A | VDVDV | 422 | 67.4 | 71.4 | 20.8 | 20.8 |
| A | 9 | Vasco da Gama | A | VVDVV | 665 | 68.6 | 71.6 | 27.0 | 27.0 |
| A | 10 | Atletico-MG | A | DEEDD | 2288 | 68.3 | 64.3 | 30.0 | 10.5 |
| A | 11 | Sao Paulo | A | EDEVE | 858 | 68.0 | 65.0 | 29.3 | 17.6 |
| A | 12 | Corinthians | A | EVEVV | 1538 | 68.6 | 65.6 | 33.0 | 19.8 |
| A | 13 | Coritiba | A | DDVEE | - | 68.7 | 68.7 | 15.5 | 15.5 |
| A | 14 | Vitoria | A | DVVDD | 351 | 68.5 | 67.5 | 18.1 | 18.1 |
| A | 15 | Mirassol | A | VEDVD | 0 | 66.9 | 66.9 | 12.4 | 19.9 |
| A | 16 | Gremio | A | DEVDV | 733 | 67.3 | 64.3 | 24.9 | 14.9 |
| A | 17 | Botafogo | B | VDEDD | 2003 | 68.5 | 62.5 | 11.9 | 7.2 |
| A | 18 | Internacional | B | VDDVD | 929 | 67.8 | 62.8 | 10.4 | 6.2 |
| A | 19 | Remo | B | DVDDD | - | 66.0 | 62.0 | 4.9 | 4.9 |
| A | 20 | Chapecoense | B | DDDVE | - | 67.0 | 62.0 | 5.5 | 5.5 |
| B | 1 | Novorizontino | A | EVVVV | - | 68.8 | 78.8 | 12.9 | 12.9 |
| B | 2 | Juventude | A | EVEVV | 0 | 64.0 | 68.0 | 21.3 | 34.1 |
| B | 3 | Vila Nova | A | EDEVD | - | 68.1 | 72.1 | 11.9 | 11.9 |
| B | 4 | Fortaleza | A | VEEDV | 226 | 66.5 | 67.5 | 24.2 | 31.4 |
| B | 5 | Criciuma | B | VDVDD | - | 67.2 | 70.2 | 6.3 | 6.3 |
| B | 6 | Atletico-GO | B | EDEVV | - | 68.2 | 68.2 | 9.3 | 9.3 |
| B | 7 | CRB | B | DVDVE | - | 66.3 | 68.3 | 6.7 | 6.7 |
| B | 8 | Goias | B | EVVVD | - | 67.7 | 68.7 | 8.0 | 8.0 |
| B | 9 | Sport | B | DVEDV | 380 | 67.7 | 67.7 | 6.9 | 6.9 |
| B | 10 | Operario-PR | B | DVDVV | - | 68.3 | 69.3 | 7.0 | 7.0 |
| B | 11 | Sao Bernardo | B | DVVDE | - | 66.2 | 69.2 | 3.4 | 3.4 |
| B | 12 | Botafogo-SP | B | VVEVD | - | 66.5 | 68.5 | 5.1 | 5.1 |
| B | 13 | Athletic | B | EDVDE | - | 67.2 | 67.2 | 4.5 | 4.5 |
| B | 14 | Cuiaba | B | DDDDD | - | 66.1 | 59.1 | 8.1 | 8.1 |
| B | 15 | Nautico | B | EDVDD | - | 68.2 | 66.2 | 4.7 | 4.7 |
| B | 16 | Ceara | B | EDDDE | 161 | 67.5 | 59.5 | 7.6 | 9.9 |
| B | 17 | Avai | C | EDDVV | - | 66.4 | 62.4 | 3.0 | 3.0 |
| B | 18 | Londrina | C | VDDDV | - | 67.4 | 64.4 | 2.3 | 2.3 |
| B | 19 | America-MG | C | VVVVD | - | 66.9 | 60.9 | 4.6 | 4.6 |
| B | 20 | Ponte Preta | C | EEDDD | - | 68.9 | 62.9 | 3.4 | 3.4 |
| C | 1 | Maringa | B | EDEVV | - | 68.1 | 75.1 | 3.8 | 3.8 |
| C | 2 | Ferroviaria | B | EEVDV | - | 67.5 | 72.5 | 4.0 | 4.0 |
| C | 3 | Santa Cruz | B | DEDVE | - | 68.0 | 75.0 | 2.9 | 2.9 |
| C | 4 | Inter de Limeira | B | DVDEE | - | 66.7 | 71.7 | 3.6 | 3.6 |
| C | 5 | Brusque | C | VDVEE | - | 68.3 | 68.3 | 3.6 | 3.6 |
| C | 6 | Botafogo-PB | C | VEEVV | - | 67.7 | 70.7 | 2.7 | 2.7 |
| C | 7 | Floresta | C | EDVVV | - | 67.4 | 71.4 | 1.6 | 1.6 |
| C | 8 | Paysandu | C | DVDVD | - | 67.1 | 65.1 | 3.2 | 3.2 |
| C | 9 | Ypiranga | C | VVEVE | - | 67.7 | 68.7 | 2.7 | 2.7 |
| C | 10 | Guarani | C | VDEDE | - | 67.0 | 65.0 | 2.9 | 2.9 |
| C | 11 | Figueirense | C | VEVEV | - | 66.9 | 68.9 | 3.1 | 3.1 |
| C | 12 | Maranhao | C | EVVVD | - | 67.1 | 69.1 | 1.2 | 1.2 |
| C | 13 | Amazonas | C | VVEEE | - | 66.7 | 62.7 | 3.5 | 3.5 |
| C | 14 | Caxias | C | DVDDE | - | 66.4 | 63.4 | 2.4 | 2.4 |
| C | 15 | Ituano | C | DVDDD | - | 67.2 | 60.2 | 3.1 | 3.1 |
| C | 16 | Volta Redonda | C | DDVDD | - | 67.4 | 60.4 | 2.7 | 2.7 |
| C | 17 | Barra | C | DDVDV | - | 68.9 | 66.9 | 1.7 | 1.7 |
| C | 18 | Anapolis | C | VVDVE | - | 67.6 | 65.6 | 2.2 | 2.2 |
| C | 19 | Itabaiana | D | EDDDD | - | 68.5 | 62.5 | 2.5 | 2.5 |
| C | 20 | Confianca | D | EDEDD | - | 66.2 | 57.2 | 1.6 | 1.6 |


**Santos, "realista, com carinho"**: abre com moral de boa fase (+4: 7º, vaga na pré-Libertadores (fase preliminar), 3 vitórias nas últimas 5) **sem virar o mais rico nem
o mais forte**: caixa de R$ 12,7 mi (o 18º entre os 20 da A de 2027; só o Atlético-MG e o Vila Nova abrem com menos; o Flamengo abre com R$ 44 mi), reputação e overall idênticos aos de antes (a moral pesa 5%
do rendimento em campo: ±0,5% na força).

## 5. Gates (nada pode regredir as metas da E4)

Mundo novo, 12 anos, `testes/variantes_economia.py --variante base` (a regra E4 já está no motor) nas sementes 77, 1127, 23 e 37, na `main` 8abda91 (já
com os elencos novos) contra esta branch. Média das 4 sementes no ano 12:

| | antes | depois |
|---|---|---|
| folha/receita A / B / C / D | 0,321 / 0,385 / 0,352 / 0,376 | 0,290 / 0,374 / 0,363 / 0,370 |
| clubes brasileiros no vermelho no ano 12 | 0 em 4 sementes | 0 em 4 sementes |
| salário médio da A sobre o da Europa | 0,52 | 0,47 |
| caixa médio da A / B / C / D (R$ mi) | 148 / 78 / 48 / 36 | 138 / 72 / 50 / 36 |
| overall médio A / B / C / D | 71,6 / 64,4 / 56,0 / 52,8 | 70,9 / 63,7 / 57,3 / 53,1 |
| gols por jogo (carreira longa) / mandante | 2,683 / 0,419 | 2,688 / 0,418 |

- **`balanceamento.py`** (3 sementes x 45 semanas): gols por jogo **2,828 → 2,839** (faixa 2,4 a 2,9); casa / empate / fora 42,9 / 28,2 / 28,9% → 42,9 / 28,0 / 29,1%.
- **A variação entre sementes (±0,03 a 0,05 na folha/receita, ±1 no overall) é maior que a diferença entre antes e depois**: uma rodada anterior, em
  2 sementes, mostrou um B de 0,427 numa semente; com 4 sementes a média do B é 0,374 (antes 0,385), então era ruído de trajetória, não efeito.
- **Suíte**: 651 testes verdes (5 ignorados), incluindo os 15 novos.
- **Save antigo abre**: a regra não grava campo novo e `migrar` não a reaplica (`test_situacao_inicial.TestSaveAberto`).

## 6. Limites e pontos para o Kauã

1. **Corinthians não abre com moral baixa**: pelos dados terminou em 12º (47 pontos) com 3 vitórias nas últimas 5, então abre com -1 de moral (e caixa 17,3 mi,
   a dívida líquida é de R$ 1,5 bi). Se o Kauã quiser "clima ruim" explícito, o caminho é um campo opcional `clima` por clube com a justificativa citada; não foi criado
   sem fonte.
2. **SAFs não aparecem ricas nos dados**: Botafogo e Atlético-MG (SAFs) têm as maiores dívidas líquidas; o Cruzeiro tem dívida líquida baixa (R$ 335 mi) mas operacional alta
   (R$ 1,15 bi). A conta segue a dívida líquida da EY; não há campo "aporte do dono" na fonte.
3. **Carreira com clube endividado fica mais apertada**: o clube do jogador também recebe o caixa (o Atlético-MG abre com R$ 9,8 mi contra R$ 28 mi antes; o Santos, com R$ 14,7 mi contra R$ 24 mi, por dívida líquida de R$ 890 mi sem receita na fonte). O orçamento e
   a receita são os mesmos; o que muda é o colchão inicial. Na dificuldade "Difícil" (caixa ×0,75) o multiplicador empilha: o Atlético-MG abre com ~R$ 7 mi.
4. **A receita do jogo não segue a real** (Flamengo R$ 248 mi contra Cruzeiro R$ 201 mi no jogo; R$ 2,09 bi contra R$ 678 mi na vida real): não foi mexida, porque é o que
   sustenta as metas da E4. É uma rodada própria se o Kauã quiser.
5. **A série de 2027 não é a de 2026** (#128: rebaixados na B, acessos na A): a regra usa o nome do clube e a série de 2026 de onde vem a posição, então vale para onde ele estiver.
   O caixa de abertura vem da série de 2027 (rep² × 3800 × múltiplo da série), por isso os rebaixados já abrem pobres (Botafogo R$ 7,2 mi, Internacional R$ 6,2 mi) e os acessos não ficam ricos na A (Novorizontino R$ 12,9 mi, Vila Nova R$ 11,9 mi).
6. **A e a B têm fase de campeonato; a C também, com a convenção da seção 2.** Dívida só para Fortaleza, Ceará, Sport e Juventude: os demais clubes da B e da C ficam sem ajuste de caixa. **D** não tem dado nenhum: fica como era. Atualizar é editar `SITUACAO_2026` (campos `serie`, `pos`, `forma`, `liq`, `rec`).
8. **Homônimo: Athletic.** O mundo tem dois clubes com esse nome, o Athletic-MG (B, reputação 39, caixa de abertura R$ 4,5 mi) e o Athletic Club da Espanha (reputação 85, R$ 67,8 mi). A regra só toca clubes brasileiros (`brasileiro(c)`), então o espanhol não é afetado; uma versão anterior desta tabela agrupava os dois por nome e mostrava R$ 36 mi para o Athletic-MG, o que era erro da tabela, não do jogo.
7. **A receita da EY é a total, não a recorrente**: a do Botafogo (R$ 1,41 bi) inclui R$ 746 mi de venda de jogador e a do Palmeiras (R$ 1,77 bi) R$ 653 mi. Com a receita
   recorrente a razão dívida/receita do Botafogo iria a ~2,0 a 3,0 (faixa crítica, ×0,35) e a do Palmeiras subiria de faixa. Foi mantida a receita publicada pela fonte, sem estimar a parte recorrente.
9. **Cobertura da receita da EY**: a fonte lista 20 clubes e publica receita de só 7 (Flamengo, Palmeiras, Corinthians, Atlético-MG, Botafogo, Cruzeiro e Bahia); os outros 13 entram pelo valor da dívida em R$ mi (Mirassol e Juventude, sem dívida). A receita do Botafogo (R$ 1,41 bi) inclui R$ 746 mi de venda de jogador. **Limite conhecido, decisão de 04/12/2026:** não completar a receita por outra fonte e não mexer na escala da receita do jogo, porque as metas da E4 dependem dela; o caixa de abertura segue a dívida, não a receita.
