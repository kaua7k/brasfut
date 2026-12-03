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
  dois números deslocados). Clube sem dado (séries B a D, Europa, resto do mundo) fica como era. Save antigo nunca passa por aqui.

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Classificação final do Brasileirão Série A 2026 (38 rodadas, encerrado em 02/12/2026), campeão e rebaixados | [oGol, edição 210277](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277) e infobox da [Wikipédia (en)](https://en.wikipedia.org/wiki/2026_Campeonato_Brasileiro_S%C3%A9rie_A) e da [Wikipédia (pt)](https://pt.wikipedia.org/wiki/Campeonato_Brasileiro_de_Futebol_de_2026_-_S%C3%A9rie_A) |
| Forma: resultado das últimas 5 rodadas (34 a 38), do mais antigo ao mais novo | oGol, calendário, páginas [7](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=7) e [8](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277/calendario?fase_in=0&equipa=0&estado=&filtro=&op=calendario&page=8) |
| Dívida líquida e receita 2025 (R$ mi) | [Times Brasil / CNBC, dados da EY, 22/11/2026](https://timesbrasil.com.br/brasil/clubes-brasileiros-acumulam-r-143-bilhoes-em-dividas-alta-de-46-em-cinco-anos-veja-os-mais-endividados/) |
| Conferência da ordem de grandeza (não entram na conta) | [O Sul / Sports Value, dívida operacional, 30/11/2026](https://www.osul.com.br/atletico-mg-lidera-o-ranking-dos-clubes-mais-endividados-do-brasil-em-2026-veja-a-lista/) e [CNN Brasil, passivo, 07/10/2026](https://www.cnnbrasil.com.br/esportes/futebol/veja-lista-dos-clubes-mais-endividados-do-futebol-brasileiro/) |

As três fontes de dívida usam métricas diferentes (líquida, operacional, passivo total) e discordam entre si (o Cruzeiro é 3º em dívida operacional e
15º em dívida líquida). A conta usa **só a dívida líquida da EY**, a mais completa (20 clubes, com receita para 7). Clube que não está na Série A
real de 2026 (Fortaleza, Ceará, Sport, Juventude) só recebe o caixa; sem número na fonte (Athletico-PR, Coritiba, Remo, Chapecoense) só recebe a moral.

## 3. A conta

**Moral** (pontos somados à moral de cada jogador, limitado a ±10):

`0,35 × (ordem pela reputação no jogo − posição final) + 0,30 × (10,5 − posição final) + 0,40 × (pontos das últimas 5 rodadas − 7,5)`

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

## 4. Antes e depois (média de 3 sementes, mundo novo)

Moral média do elenco profissional e caixa de abertura (R$ milhões do jogo). "Antes" é o mesmo mundo sem a regra.

| Clube | Pos. | Forma (r34-38) | Dívida líq. (R$ mi) | Receita (R$ mi) | Moral antes | Moral depois | Caixa antes (mi) | Caixa depois (mi) |
|---|---|---|---|---|---|---|---|---|
| Flamengo | 1 | VVEEE | 473 | 2089 | 68.6 | 71.6 | 33.8 | 44.0 |
| Palmeiras | 2 | VDEDE | 1150 | 1766 | 67.2 | 69.2 | 33.2 | 33.2 |
| Cruzeiro | 3 | VVVVV | 335 | 678 | 67.8 | 74.8 | 27.7 | 27.7 |
| Fluminense | 4 | VVVDD | 824 | - | 68.1 | 73.1 | 26.8 | 16.1 |
| Bahia | 5 | DEDVV | 168 | 571 | 67.8 | 71.8 | 25.2 | 32.8 |
| Athletico-PR | 6 | DDVDE | - | - | 67.4 | 70.4 | 9.5 | 9.5 |
| Santos | 7 | DVDVV | 890 | - | 67.3 | 71.3 | 24.4 | 14.7 |
| Red Bull Bragantino | 8 | VDVDV | 422 | - | 67.1 | 70.1 | 21.5 | 21.5 |
| Vasco da Gama | 9 | VVDVV | 665 | - | 66.6 | 69.6 | 24.8 | 24.8 |
| Atletico-MG | 10 | DEEDD | 2288 | 768 | 68.1 | 65.1 | 28.1 | 9.8 |
| Sao Paulo | 11 | EDEVE | 858 | - | 68.5 | 65.5 | 29.5 | 17.7 |
| Corinthians | 12 | EVEVV | 1538 | 971 | 68.2 | 67.2 | 28.9 | 17.3 |
| Coritiba | 13 | DDVEE | - | - | 66.3 | 66.3 | 8.2 | 8.2 |
| Vitoria | 14 | DVVDD | 351 | - | 67.7 | 66.7 | 18.4 | 18.4 |
| Mirassol | 15 | VEDVD | 0 | - | 66.9 | 66.9 | 16.9 | 27.1 |
| Gremio | 16 | DEVDV | 733 | - | 66.8 | 61.8 | 26.9 | 16.2 |
| Botafogo | 17 | VDEDD | 2003 | 1410 | 68.6 | 60.6 | 29.4 | 17.7 |
| Internacional | 18 | VDDVD | 929 | - | 66.5 | 59.5 | 27.4 | 16.5 |
| Remo | 19 | DVDDD | - | - | 67.3 | 63.3 | 6.1 | 6.1 |
| Chapecoense | 20 | DDDVE | - | - | 68.6 | 63.6 | 6.0 | 6.0 |
| Ceara | - | - | 161 | - | 66.7 | 66.7 | 20.2 | 26.3 |
| Fortaleza | - | - | 226 | - | 66.7 | 66.7 | 23.4 | 30.5 |
| Juventude | - | - | 0 | - | 66.5 | 66.5 | 18.0 | 28.8 |
| Sport | - | - | 380 | - | 67.1 | 67.1 | 19.9 | 19.9 |

**Santos, "realista, com carinho"**: abre com moral de boa fase (+4: 7º, vaga na pré-Libertadores (fase preliminar), 3 vitórias nas últimas 5) **sem virar o mais rico nem
o mais forte**: caixa de R$ 14,7 mi (o 19º entre os 20 da A do jogo, só o Atlético-MG abre com menos; o Flamengo abre com R$ 44 mi), reputação e overall idênticos aos de antes (a moral pesa 5%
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
5. **Série A do jogo não é a de 2026** (Fortaleza, Ceará, Sport e Juventude lá; Athletico-PR, Coritiba, Remo e Chapecoense na B do jogo): ver
   `docs/elencos-br-2026-12.md`, seção 7. A regra usa o nome do clube, então vale para onde ele estiver.
6. **Séries B, C e D** não têm dado de fase nem de dívida: ficam como eram. Atualizar é editar `SITUACAO_2026` (campos `pos`, `forma`, `liq`, `rec`).
7. **A receita da EY é a total, não a recorrente**: a do Botafogo (R$ 1,41 bi) inclui R$ 746 mi de venda de jogador e a do Palmeiras (R$ 1,77 bi) R$ 653 mi. Com a receita
   recorrente a razão dívida/receita do Botafogo iria a ~2,0 a 3,0 (faixa crítica, ×0,35) e a do Palmeiras subiria de faixa. Foi mantida a receita publicada pela fonte, sem estimar a parte recorrente.
