# Elencos brasileiros: overall pela realidade de dezembro de 2026 (Série A)

**Data**: 2026-12-03 · **Pedido**: Kauã (carreira nova; o save atual não muda) · **Exemplo dele**: Gabriel Bontempo, do Santos, com
overall 58 e já jogador de seleção.

## 1. O que mudou

Os elencos dos **20 clubes da Série A do jogo** (`ELENCOS_EMBUTIDOS`, em `brasfut.py`) foram refeitos a partir do **plantel atual de cada
clube** e de um modelo que transforma valor de mercado, idade e posição em overall, calibrado com as **notas oficiais do EA SPORTS FC 27**.
Quem saiu sai, quem chegou entra (de 0 a 28 entradas por clube; o Santos perdeu 5 e ganhou 8), e o overall de quem ficou foi recalculado.

- **Bontempo**: 58 (potencial 72) → **76 (potencial 82 na carreira nova; 94 no elenco embutido por causa do desconto da E4, ver seção 5)**: 21 anos, valor de €12 mi, 3.780 minutos e 53 jogos em 2026
  (28 titularidades em 33 jogos da A, nota 7,16 no FotMob), convocado à seleção ([ogol](https://www.ogol.com.br/jogador/gabriel-bontempo/872695): 3 amistosos; [Wikipédia](https://pt.wikipedia.org/wiki/Gabriel_Bontempo): 4 jogos). Na primeira passada (só valor de mercado) ele tinha ficado em 69; a conta do desempenho dá 71 e a decisão do Kauã é 76.
- **Santos**, "realista, com carinho": o XI vai de 73,4 para 74,6 (4º da liga, atrás de Flamengo, Palmeiras e Cruzeiro; Neymar 84, o melhor da liga; o plantel é o 9º em valor: €115 mi); a seção 5 refaz o elenco jogador a jogador pelo desempenho em 2026.
  Neymar de 86 para **84** por decisão do Kauã (a conta do desempenho dá 78: 2ª maior nota da Série A, 7,80; €8 mi e 34 anos seguravam a escala de mercado em 78); a base sobe (Ananias 48 → 62, Vinicius Lira 45 → 61).
- **A média da liga não infla**: o XI médio da Série A vai de **72,76 para 72,84**. O que muda é a distribuição: os clubes grandes perdem ~2
  pontos de XI (o topo do jogo passa a ser 80, não 86) e os pequenos ganham 2 a 4.
- **Balanceamento** (`testes/balanceamento.py`, 3 seeds x 45 semanas, antes → depois): gols por jogo **2,839 → 2,828** (faixa 2,4 a 2,9),
  casa 43,0% → 42,9%, empate 27,8% → 28,2%, fora 29,2% → 28,9%.

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Plantel atual (quem está no clube), idade, posição, valor de mercado | Transfermarkt, página *Plantel detalhado* de cada clube na temporada 2026 (link de cada clube nas tabelas abaixo) |
| Jogos e minutos em 2026 (escolher quem fica no elenco; Bontempo, Neymar...) | Transfermarkt, *Desempenho* de cada clube (`leistungsdaten`, temporada 2026) |
| Escala de overall (calibragem) | [EA SPORTS FC 27, ratings oficiais](https://www.ea.com/games/ea-sports-fc/ratings) (API pública `drop-api.ea.com`): nota de 26 clubes da **Liga Profesional argentina**, casada com o Transfermarkt por data de nascimento e nome (315 jogadores) |
| Seleção e jogos pelo Santos (Bontempo) | [Wikipédia](https://pt.wikipedia.org/wiki/Gabriel_Bontempo), com fontes do ge e da CBF |

**Por que a Argentina?** O EA FC 27 não traz os jogadores dos clubes brasileiros (Neymar, Hulk e Arrascaeta não existem na base).
A liga argentina tem mercado e nível parecidos e nota para quase todo mundo: é o melhor espelho verificável. Conferido também que **a escala do
jogo é a do EA**: Haaland 91, Yamal 89, Vinícius Jr. 89 e Raphinha 87 nos elencos europeus do jogo.

## 3. Método

`overall = 66,48 + 1,95·ln(v) + 0,25·ln(v)² + 2,05·min(max(idade−27, 0), 3) − 2,09·max(23−idade, 0) − 0,49·goleiro`,
com `v` o valor em € mi (mínimo 0,05), arredondado e limitado a 40 e 90. Ajustado por mínimos quadrados nos 315 argentinos: **R² 0,61, erro
quadrático médio de 3,5 pontos** (média do EA na amostra: 67,9).

- **Jovens**: o mercado paga pelo potencial, então o valor superestima a nota (−2,1 por ano abaixo de 23). O **potencial** (`pot`) vem da idade
  (+12 aos 17 e 18, +10 aos 19, +8, +7, +5 e +4 aos 20 a 23) mais até 4 pontos pelo valor alto.
  **Atenção:** o `pot` do elenco embutido é o "de mercado"; ao criar o mundo, `potencial_br` (E4, `POT_DESCONTO_BR` = 12) desconta 12 pontos do potencial de todo jovem de clube brasileiro (sem ficar abaixo do overall). Por isso, na carreira nova, Bontempo sai com potencial 69 (= overall) e não 78; o desconto vale para todos os jovens e não faz parte deste PR.
- **Veteranos**: o valor cai com a idade mais do que a nota, então ganham até 6 pontos (limitado: sem teto, um jogador de 39 anos e €0,15 mi virava 74).
- **Minutos não entram na nota.** Testado nos 294 argentinos com minutos: depois do valor e da idade, os minutos não explicam a nota
  (coeficiente −0,50 ponto por 1.000 minutos, ou −1,5 por 3.000; titulares jovens têm resíduo de −3,6). Por isso, na escala geral, o Bontempo (titular) ficaria em 69. **Só o Santos foi refeito com o desempenho individual (seção 5)**; nos outros clubes os minutos servem só para escolher
  quem fica no elenco (quem jogou em 2026, valor de pelo menos €0,3 mi ou até 20 anos; teto de 34; ao menos 3 goleiros).
- **Posição**: a do Transfermarkt (lateral e ala → LAT, volante → VOL, meia → MEI, ponta, segundo atacante e centroavante → ATA); quem já estava no
  jogo como volante ou atacante e o Transfermarkt chama de meia **fica com a posição do jogo** (Neymar continua atacante). **Nome**: o do jogo para quem já estava, o do Transfermarkt sem acento para quem chegou.
- **Quem é quem**: o jogador do jogo só casa com o do Transfermarkt se o nome bate e a idade difere até 2 anos (goleiro só com goleiro), para não juntar xarás.
- **Idade**: a de hoje (dezembro de 2026).
- Reproduzir: `python ferramentas/atualizar_elencos_br.py --baixar` e depois `--gerar` (só biblioteca padrão; o cache fica em `ferramentas/cache/`, fora do git).

## 4. Força dos clubes da Série A, antes e depois

Mundo novo, 3 seeds (11, 23, 37), `forcas_de` do XI que a IA escalaria (`auto_escalar`). *Elenco* = média de todos os jogadores; *XI* = média do XI.

| Clube | Valor do plantel (€ mi) | Elenco antes → depois | XI antes → depois | Ataque / defesa depois |
|---|---|---|---|---|
| [Flamengo](https://www.transfermarkt.com.br/flamengo-rio-de-janeiro/kader/verein/614/saison_id/2025) | 211 | 72,5 → 73,1 | 79,5 → **77,3** (-2,2) | 71,4 / 70,7 |
| [Palmeiras](https://www.transfermarkt.com.br/se-palmeiras-sao-paulo/kader/verein/1023/saison_id/2025) | 219 | 72,8 → 70,8 | 77,5 → **75,5** (-1,9) | 69,9 / 68,7 |
| [Cruzeiro](https://www.transfermarkt.com.br/ec-cruzeiro-belo-horizonte/kader/verein/609/saison_id/2025) | 186 | 67,1 → 70,0 | 76,0 → **74,9** (-1,1) | 69,8 / 67,8 |
| [Santos](https://www.transfermarkt.com.br/fc-santos/kader/verein/221/saison_id/2025) | 115 | 64,5 → 69,1 | 73,4 → **74,6** (+1,2) | 70,3 / 67,0 |
| [Vasco da Gama](https://www.transfermarkt.com.br/vasco-da-gama-rio-de-janeiro/kader/verein/978/saison_id/2025) | 150 | 70,8 → 69,8 | 73,5 → **73,7** (+0,2) | 67,2 / 67,9 |
| [Atletico-MG](https://www.transfermarkt.com.br/clube-atletico-mineiro/kader/verein/330/saison_id/2025) | 112 | 65,9 → 68,7 | 74,8 → **73,6** (-1,2) | 67,9 / 67,1 |
| [Fluminense](https://www.transfermarkt.com.br/fluminense-rio-de-janeiro/kader/verein/2462/saison_id/2025) | 121 | 69,7 → 69,2 | 75,9 → **73,6** (-2,4) | 68,4 / 67,2 |
| [Botafogo](https://www.transfermarkt.com.br/botafogo-rio-de-janeiro/kader/verein/537/saison_id/2025) | 128 | 65,2 → 68,0 | 72,7 → **73,5** (+0,8) | 67,5 / 67,6 |
| [Corinthians](https://www.transfermarkt.com.br/corinthians-sao-paulo/kader/verein/199/saison_id/2025) | 154 | 66,5 → 69,6 | 75,4 → **73,2** (-2,2) | 68,7 / 66,7 |
| [Sao Paulo](https://www.transfermarkt.com.br/fc-sao-paulo/kader/verein/585/saison_id/2025) | 82 | 65,6 → 68,7 | 75,4 → **73,1** (-2,3) | 67,6 / 66,6 |
| [Gremio](https://www.transfermarkt.com.br/gremio-porto-alegre/kader/verein/210/saison_id/2025) | 78 | 65,8 → 67,8 | 73,1 → **73,1** (-0,0) | 67,8 / 66,4 |
| [Bahia](https://www.transfermarkt.com.br/esporte-clube-bahia/kader/verein/10010/saison_id/2025) | 120 | 65,4 → 67,8 | 73,7 → **73,0** (-0,8) | 66,9 / 66,7 |
| [Internacional](https://www.transfermarkt.com.br/sc-internacional-porto-alegre/kader/verein/6600/saison_id/2025) | 72 | 68,8 → 68,6 | 74,2 → **72,8** (-1,4) | 66,9 / 66,3 |
| [Mirassol](https://www.transfermarkt.com.br/mirassol-futebol-clube-sp-/kader/verein/3876/saison_id/2025) | 30 | 63,9 → 70,0 | 67,4 → **71,8** (+4,4) | 65,7 / 65,5 |
| [Red Bull Bragantino](https://www.transfermarkt.com.br/red-bull-bragantino/kader/verein/8793/saison_id/2025) | 101 | 66,0 → 67,9 | 71,6 → **71,6** (+0,1) | 65,5 / 66,1 |
| [Vitoria](https://www.transfermarkt.com.br/esporte-clube-vitoria/kader/verein/2125/saison_id/2025) | 49 | 65,0 → 68,4 | 68,7 → **71,5** (+2,8) | 66,9 / 65,2 |
| [Juventude](https://www.transfermarkt.com.br/esporte-clube-juventude/kader/verein/10492/saison_id/2025) | 16 | 64,1 → 67,7 | 65,9 → **70,5** (+4,6) | 64,4 / 64,6 |
| [Fortaleza](https://www.transfermarkt.com.br/fortaleza-ec/kader/verein/10870/saison_id/2025) | 30 | 67,1 → 67,4 | 70,0 → **70,5** (+0,4) | 64,7 / 64,6 |
| [Ceara](https://www.transfermarkt.com.br/ceara-sporting-club/kader/verein/2029/saison_id/2025) | 14 | 66,2 → 66,2 | 68,8 → **69,9** (+1,2) | 64,4 / 64,1 |
| [Sport](https://www.transfermarkt.com.br/sport-club-do-recife/kader/verein/8718/saison_id/2025) | 21 | 64,0 → 66,5 | 67,7 → **69,7** (+2,0) | 65,7 / 62,7 |
| **Liga A (média)** | | 66,84 → 68,77 | **72,76 → 72,84** | 67,31 / 66,49 |

## 5. Santos (primeiro), jogador a jogador, pelo desempenho em 2026

Refeito numa segunda passada (`fix/dados-santos-desempenho`) depois que o Kauã apontou incoerências no resultado da primeira: o overall por valor de
mercado deixava o Bontempo (titular, convocado) em 69 e o Lima (98 minutos) em 74. **Agora, para cada jogador do Santos, o overall mistura o mercado
com o que ele fez em campo em 2026**, sem extrapolar: só entram números que estão nas fontes.

### 5.1 Fontes e o que cada uma dá

| Fonte | O que usei | Observação |
|---|---|---|
| [FotMob](https://www.fotmob.com/teams/8514/squad/santos), página de cada jogador | Série A: titularidades, jogos, minutos, **nota média** (FotMob/Opta); por competição: jogos, gols, assistências e nota; lesões | A **nota é do FotMob** (o Sofascore bloqueia acesso automático, HTTP 403, e não foi usado). A titularidade/minutos da Série A somam todos os clubes de 2026 (quem veio no meio do ano está marcado com `*`) |
| [ogol](https://www.ogol.com.br/equipe/santos), página de cada jogador | Jogos, minutos, gols e assistências **por competição**; jogos de seleção; resultado dos 38 jogos do Santos na Série A (datas) | Soma os clubes do ano; não traz titularidade nem nota por temporada |
| [Transfermarkt](https://www.transfermarkt.com.br/fc-santos/kader/verein/221/saison_id/2025) | Jogos, gols, assistências e minutos **só pelo Santos** (todas as competições) | Usado para os totais do clube; falta para alguns da base |

Colunas da tabela: **Série A** = titularidades/jogos · minutos (`*` = jogos só pelo Santos, titularidades do FotMob incluem o clube anterior; `~` = minutos estimados
pela média de minutos por jogo no Santos; `n/d` = o FotMob não informa titularidade de goleiro); **Santos 2026** = totais do Transfermarkt em todas as competições;
**Nota** = FotMob na Série A / no ano; **Overall** = jogo original → resultado da primeira passada (#124) → agora.

### 5.2 A conta (por jogador, sem sorteio)

1. **Mercado (base)** = o overall da primeira passada: valor do Transfermarkt e idade, calibrado no EA FC 27.
2. **Nota**: FotMob na Série A (8 jogos ou mais pelo Santos; senão a do ano). Linear `73 + 9 × (nota − 7,00)`; para atacantes e meias com nota 7,00 ou mais vale o maior entre a reta e o **percentil da nota entre os atacantes e meias da liga** (92 jogadores com 900' ou mais) convertido no overall que o jogo dá a esse percentil.
3. **Gols + assistências (só ATA e MEI)**: percentil da liga (atacantes e meias, 900' ou mais na A) de **G+A por 90'** (média entre o da Série A pelo Santos e o da temporada inteira) e de **G+A total na A**, convertido no overall do jogo para esse percentil; média dos dois. O percentil por 90' é encolhido para 50% com poucos minutos (÷ 900' na A, ÷ 1.500' na temporada).
4. **Desempenho** = para ATA/MEI, 50% nota + 50% G+A; para os demais, a nota.
5. **Peso do desempenho** = `(0,65 − 0,15 × pct_valor) × min(1, minutos no Santos / 2.000)`, em que `pct_valor` é a posição do jogador no valor de mercado do elenco (0 a 1): **quanto mais caro, mais o mercado pesa**. Final = `(1 − peso) × mercado + peso × desempenho + participação`.
6. **Participação** (21 anos ou mais, base 62 ou mais): `p` = minutos na Série A pelo Santos / (90 × jogos da Série A que o Santos disputou depois da chegada ou antes da lesão). Ajuste `−8 × (1 − p/0,5)` se `p < 0,5` (quem não joga cai até 8) e `+2 × (p − 0,5)/0,5` se acima. **A queda diminui até 60% para quem decide gol** (G+A por 90' no percentil 50 ou mais) **e até 70% para quem o mercado valoriza** (top metade do elenco em valor). Lesão e período fora entram aqui (Brazão 26 jogos possíveis, até 17/09; Diógenes 12; quem chegou em 2026 conta a partir da chegada).
7. **Piso**: atacante ou meia com G+A/90' acima do percentil 70 e valor acima do percentil 70 do elenco não fica abaixo do mercado (hoje só o Rollheiser: 73).
8. **Potencial** (menos de 24 anos) = o anterior + metade da variação do overall, nunca abaixo do overall; a E4 desconta 12 na criação do mundo (`potencial_br`: `max(overall, pot − 12)`).
   **Decisões do Kauã**: Rollheiser **75** (a conta dá 73: valor de €11 mi, nota mediana, 9 titularidades em 32 jogos; ele é o 3º do time em G+A), Neymar **84** (a conta dá 78, o teto da liga é 80) e Bontempo **76 com potencial 82 na carreira nova** (a conta dá 71; o dado embutido leva pot **94** porque 94 − 12 = 82; só o dado dele muda, a regra e os outros jogadores não).
9. Quem o FotMob e o ogol não põem mais no Santos sai do elenco (**Alexis Duarte**: 1 jogo e 90' em 2026 no Transfermarkt; o ogol o dá no Libertad e o FotMob não o lista).

### 5.3 Tabela

| Jogador | Pos | Original | Base (#124) | Série A: tit/jogos | Min | G+A (ano, Santos) | Nota | Seleção (ogol) | **FINAL** | Por quê | Conta | Fontes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Neymar Jr | ATA | 86 | 78 | A 18/19 · ano 31 | A 1563 · ano 2457 | 12G+9A (SA 14) | 7,80 (A) · 7,69 (ano) FotMob | – | **84** | 12G+9A em 31 jogos (2.457'): melhor nota do time (7,79 na A, 18 titularidades em 19 jogos); jogou só 19 dos 38 jogos da A (o FotMob não registra lesão atual, o motivo não está nas fontes). Nota alta com minutos médios: a fórmula dava 79, a comparação com a liga 80 (a 2ª nota da Série A); **decisão do Kauã: 84** (craque, acima do teto de 80 da liga). 78 → 84. | decisão do Kauã (fórmula: 78) · mercado €8,0 mi → base 78 · desempenho 79,1 (nota 7,79 + G+A→78,0) · peso 0,51 · participação -0.1 | [ogol](https://www.ogol.com.br/jogador/neymar/54814) · [FotMob](https://www.fotmob.com/players/19533/neymar) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/68290) |
| Gabriel Barbosa | ATA | 76 | 76 | A 27/30 · ano 53 | A 2353 · ano 4048 | 26G+12A (SA 21) | 7,48 (A) · 7,31 (ano) FotMob | – | **79** | Artilheiro: 16G+5A na A (26G+12A em 53 jogos, 4.048'), 27 titularidades em 30 jogos, 4ª nota da liga (7,46); G+A por 90 e total no top 1% da liga (escala do jogo: 79-80). 76 → 79. | mercado €4,0 mi → base 76 · desempenho 79,8 (nota 7,46 + G+A→79,5) · peso 0,54 · participação +0.8 | [ogol](https://www.ogol.com.br/jogador/gabriel-barbosa/75171) · [FotMob](https://www.fotmob.com/players/450848/gabriel-barbosa) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/244275) |
| Everton | ATA | 71 | 77 | A n/d/11 · ano 11 | A ~859 · ano 859 | 3G+1A (SA 4) | 7,08 (A) · 7,08 (ano) FotMob | – | **77** | Chegou do Flamengo em 09/09: 11 jogos da A em 13 possíveis (15 titularidades combinadas), 3G+1A em 859', nota 7,08. Mantém 77 (o rendimento confirma o nome). 77 → 77. | mercado €6,0 mi → base 77 · desempenho 72,4 (nota 7,08 + G+A→71,0) · peso 0,23 · participação +0.9 | [ogol](https://www.ogol.com.br/jogador/everton-cebolinha/392484) · [FotMob](https://www.fotmob.com/players/528348/everton) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/321239) |
| Gabriel Bontempo | MEI | 58 | 69 | A 28/33 · ano 53 | A 2320 · ano 3780 | 6G+5A (SA 4) | 7,20 (A) · 7,25 (ano) FotMob | 3 amist. · 136' (0G 1A) | **76** | Titular absoluto: 28 titularidades em 33 jogos da A, 53 jogos e 3.780' no ano, 6G+5A, nota 7,16 na A (a melhor entre os meias do time); convocado à seleção em nov/2026. O valor de mercado (€ 12 mi, 21 anos) o segurava em 69; a fórmula dá 73 e a comparação com a liga 73–74; **decisão do Kauã: 76, potencial 82 na carreira nova** (pot 94 no embutido: a E4 desconta 12). 69 → 76. | decisão do Kauã (fórmula: 71) · mercado €12,0 mi → base 69 · desempenho 71,7 (nota 7,16 + G+A→69,0) · peso 0,5 · participação +0.7 | [ogol](https://www.ogol.com.br/jogador/gabriel-bontempo/872695) · [FotMob](https://www.fotmob.com/players/1712138/gabriel-bontempo) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1089958) |
| Philippe Coutinho | MEI | 76 | 75 | A n/d/11 · ano 11 | A ~551 · ano 551 | 2G+1A (SA 3) | 7,09 (A) · 7,09 (ano) FotMob | – | **75** | Chegou em 14/09: 11 jogos da A em 12 possíveis, mas só 551' no total (50' por jogo, 10 titularidades combinadas), 2G+1A, nota 7,09. Fica em 75: rende, mas entra pouco tempo. 75 → 75. | mercado €2,5 mi → base 75 · desempenho 71,9 (nota 7,09 + G+A→70,0) · peso 0,15 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/philippe-coutinho/74412) · [FotMob](https://www.fotmob.com/players/184536/philippe-coutinho) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/80444) |
| Rollheiser | ATA | 74 | 73 | A 9/32 · ano 56 | A 1019 · ano 2388 | 6G+6A (SA 8) | 6,97 (A) · 6,95 (ano) FotMob | – | **75** | Entra bastante (32 jogos na A, 56 no ano) mas começou só 9 (1.019' na A, 30% do possível); 6G+6A, nota 6,95. Decisão do Kauã: 75 (a conta dava 73). 73 → 75. | decisão do Kauã (fórmula: 73) · mercado €11,0 mi → base 73 · desempenho 73,0 (nota 6,95 + G+A→73,5) · peso 0,51 · participação -0.0 · PISO=mercado | [ogol](https://www.ogol.com.br/jogador/benjamin-rollheiser/556004) · [FotMob](https://www.fotmob.com/players/1073365/benjamin-rollheiser) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/491704) |
| Rodinei | LAT | 70 | 72 | A 13/13 · ano 15 | A 1049 · ano 1267 | 0G+1A (SA 1) | 7,03 (A) · 6,97 (ano) FotMob | – | **74** | Chegou em 02/09: 13 jogos da A em 14 possíveis, todos titular (1.049'), nota 7,02. 72 → 74. | mercado €0,8 mi → base 72 · desempenho 73,2 (nota 7,02) · peso 0,38 · participação +1.3 | [ogol](https://www.ogol.com.br/jogador/rodinei/199960) · [FotMob](https://www.fotmob.com/players/400256/rodinei) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/185966) |
| Gabriel Brazao | GOL | 73 | 72 | A n/d/24 · ano 50 | A 2160 · ano 4500 | 0G+0A (SA 0) | 6,82 (A) · 6,94 (ano) FotMob | – | **73** | Titular do gol em 50 de ~56 jogos (4.500'), 24 dos 26 jogos da A até lesionar o ombro (17/09, fora a temporada). Nota 6,80 na A, 63 gols sofridos: regular, não excepcional. Sobe 1 pela regularidade; o período fora não pesa contra, mas não há jogo recente a favor. 72 → 73. | mercado €12,0 mi → base 72 · desempenho 71,2 (nota 6,8) · peso 0,5 · participação +1.7 | [ogol](https://www.ogol.com.br/jogador/gabriel-brazao/547789) · [FotMob](https://www.fotmob.com/players/982426/gabriel-brazao) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/371247) |
| Lucas Verissimo | ZAG | 72 | 76 | A 19/19 · ano 31 | A 1703 · ano 2616 | 0G+1A (SA 1) | 6,78 (A) · 6,80 (ano) FotMob | – | **73** | Chegou em março: 19 jogos da A em 34 possíveis (19 titular, 1.703'), nota 6,76 (abaixo da média do zagueiro do time). 76 → 73. | mercado €4,0 mi → base 76 · desempenho 70,8 (nota 6,76) · peso 0,54 · participação +0.2 | [ogol](https://www.ogol.com.br/jogador/lucas-verissimo/491981) · [FotMob](https://www.fotmob.com/players/699694/lucas-verissimo) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/411662) |
| Luan Peres | ZAG | 71 | 72 | A 28/32 · ano 49 | A 2586 · ano 3908 | 2G+0A (SA 2) | 6,94 (A) · 6,97 (ano) FotMob | – | **73** | Zagueiro mais utilizado: 32 jogos na A (28 titular, 2.586'), 49 no ano (3.908'), 2 gols, nota 6,92. 72 → 73. | mercado €0,7 mi → base 72 · desempenho 72,3 (nota 6,92) · peso 0,62 · participação +1.0 | [ogol](https://www.ogol.com.br/jogador/luan-peres/362994) · [FotMob](https://www.fotmob.com/players/763386/luan-peres) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/347913) |
| Escobar | LAT | 68 | 70 | A 23/25 · ano 47 | A 2148 · ano 3945 | 0G+2A (SA 2) | 7,07 (A) · 7,11 (ano) FotMob | – | **73** | 25 jogos na A (23 titular, 2.148'), 47 no ano (3.945'), 2 assistências, nota 7,05. 70 → 73. | mercado €0,8 mi → base 70 · desempenho 73,5 (nota 7,05) · peso 0,6 · participação +0.5 | [ogol](https://www.ogol.com.br/jogador/gonzalo-escobar/513361) · [FotMob](https://www.fotmob.com/players/751010/gonzalo-escobar) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/440377) |
| Arthur | MEI | 73 | 75 | A n/d/9 · ano 11 | A ~508 · ano 621 | 0G+1A (SA 0) | 7,00 (A) · 7,01 (ano) FotMob | – | **73** | Chegou do Grêmio em 31/08: 9 jogos pelo Santos na A (≈510' de ~1.260'), nota 7,00. Participação de 40% e nota na média:. 75 → 73. | mercado €3,5 mi → base 75 · desempenho 67,8 (nota 7,0 + G+A→62,5) · peso 0,17 · participação -1.2 | [ogol](https://www.ogol.com.br/jogador/arthur-melo/434526) · [FotMob](https://www.fotmob.com/players/654044/arthur) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/362842) |
| Willian Arao | ZAG | 69 | 72 | A 22/28 · ano 50 | A 1865 · ano 3553 | 4G+0A (SA 2) | 7,02 (A) · 6,89 (ano) FotMob | – | **73** | 28 jogos na A (22 titular), 50 no ano (3.553'), 4G, nota 6,95; 34 anos. 72 → 73. | mercado €0,8 mi → base 72 · desempenho 72,5 (nota 6,95) · peso 0,6 · participação +0.2 | [ogol](https://www.ogol.com.br/jogador/willian-arao/137652) · [FotMob](https://www.fotmob.com/players/305713/willian-arao) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/210747) |
| Igor Vinicius | LAT | 70 | 72 | A 20/23 · ano 42 | A 1805 · ano 3025 | 0G+5A (SA 1) | 6,96 (A) · 7,03 (ano) FotMob | – | **72** | 23 jogos na A (20 titular, 1.805'), 42 no ano, 5 assistências, nota 6,95. Mantém 72. 72 → 72. | mercado €2,0 mi → base 72 · desempenho 72,5 (nota 6,95) · peso 0,56 · participação +0.1 | [ogol](https://www.ogol.com.br/jogador/igor-vinicius/511072) · [FotMob](https://www.fotmob.com/players/916348/igor-vinicius) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/552240) |
| Christian Oliva | VOL | 70 | 73 | A 18/29 · ano 45 | A 1721 · ano 2932 | 3G+3A (SA 4) | 6,75 (A) · 6,91 (ano) FotMob | – | **72** | 29 jogos na A (18 titular, 1.721'), 45 no ano; 3G+3A, nota 6,74. 73 → 72. | mercado €1,4 mi → base 73 · desempenho 70,7 (nota 6,74) · peso 0,59 · participação +0.2 | [ogol](https://www.ogol.com.br/jogador/christian-oliva/624471) · [FotMob](https://www.fotmob.com/players/925841/christian-oliva) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/563812) |
| Barreal | ATA | 71 | 71 | A 22/29 · ano 50 | A 1827 · ano 3177 | 6G+2A (SA 7) | 7,08 (A) · 7,05 (ano) FotMob | – | **72** | 29 jogos na A (22 titular, 1.827'), 6G+2A no ano (3.177'), nota 7,06; lesão na coxa registrada em 03/11, retorno incerto. 71 → 72. | mercado €7,0 mi → base 71 · desempenho 72,5 (nota 7,06 + G+A→71,5) · peso 0,52 · participação +0.1 | [ogol](https://www.ogol.com.br/jogador/alvaro-barreal/658089) · [FotMob](https://www.fotmob.com/players/959915/alvaro-barreal) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/613873) |
| Diogenes | GOL | 58 | 63 | A n/d/14 · ano 15 | A 1260 · ano 1350 | 0G+0A (SA 0) | 7,27 (A) · 7,30 (ano) FotMob | – | **70** | Assumiu o gol quando o Brazão se lesionou: 14 jogos da A (1.260'; 12 jogos da A depois da lesão do Brazão em 17/09), nota 7,28 (melhor entre os goleiros do elenco). Sobe 7, mas continua abaixo do Brazão: só 15 jogos no ano. 63 → 70. | mercado €0,2 mi → base 63 · desempenho 75,5 (nota 7,28) · peso 0,43 · participação +2.0 | [ogol](https://www.ogol.com.br/jogador/diogenes/679227) · [FotMob](https://www.fotmob.com/players/1272356/diogenes) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/907359) |
| Joao Schmidt | VOL | 70 | 72 | A 11/18 · ano 34 | A 1024 · ano 1976 | 0G+0A (SA 0) | 7,00 (A) · 6,85 (ano) FotMob | – | **69** | 18 jogos na A (11 titular, 1.024'), nota 6,99, 33 anos: 30% do possível. 72 → 69. | mercado €0,7 mi → base 72 · desempenho 72,9 (nota 6,99) · peso 0,61 · participação -3.2 | [ogol](https://www.ogol.com.br/jogador/joao-schmidt/137350) · [FotMob](https://www.fotmob.com/players/345905/joao-schmidt) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/198859) |
| Gabriel Menino | LAT | 72 | 71 | A 5/14 · ano 26 | A 600 · ano 1276 | 4G+1A (SA 1) | 6,75 (A) · 6,92 (ano) FotMob | – | **69** | 14 jogos na A (5 titular, 600'), 26 no ano; 4G no ano (3 fora da A), nota 6,76. 71 → 69. | mercado €7,0 mi → base 71 · desempenho 70,8 (nota 6,76) · peso 0,33 · participação -2.4 | [ogol](https://www.ogol.com.br/jogador/gabriel-menino/648804) · [FotMob](https://www.fotmob.com/players/1137671/gabriel-menino) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/608216) |
| Gustavinho | VOL | 58 | 64 | A 23/25 · ano 36 | A 1801 · ano 2468 | 0G+0A (SA 0) | 6,94 (A) · 6,86 (ano) FotMob | – | **69** | 21 anos, 25 jogos e 1.800' na A (23 titularidades), 36 jogos / 2.468' no ano, nota 6,87. Sobe 5 (64 → 69): é titular do meio (23 titularidades em 25 jogos da A) e o valor de mercado o deixava em 64. 64 → 69. | mercado €2,0 mi → base 64 · desempenho 71,8 (nota 6,87) · peso 0,56 · participação +0.4 | [ogol](https://www.ogol.com.br/jogador/gustavo-henrique/865390) · [FotMob](https://www.fotmob.com/players/1744831/gustavo-henrique) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1101124) |
| Moises | ATA | 70 | 74 | A 4/13 · ano 21 | A 369 · ano 692 | 3G+1A (SA 3) | 6,56 (A) · 6,46 (ano) FotMob | – | **69** | 13 jogos na A, 4 titularidades, 369' (11% do possível), nota 6,56. 74 → 69. | mercado €2,0 mi → base 74 · desempenho 69,8 (nota 6,56 + G+A→70,5) · peso 0,2 · participação -4.1 | [ogol](https://www.ogol.com.br/jogador/moises/695780) · [FotMob](https://www.fotmob.com/players/1172406/moises) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/788361) |
| Rony | ATA | 73 | 75 | A 13/31 · ano 49 | A 1422 · ano 2143 | 5G+1A (SA 1) | 6,60 (A) · 6,69 (ano) FotMob | – | **69** | 31 jogos na A, mas só 13 como titular (1.425'), 1G na A (5G+1A no ano), nota 6,58, a pior entre os atacantes que mais jogaram. 75 → 69. | mercado €3,0 mi → base 75 · desempenho 66,4 (nota 6,58 + G+A→63,5) · peso 0,55 · participação -1.1 | [ogol](https://www.ogol.com.br/jogador/rony/414844) · [FotMob](https://www.fotmob.com/players/796732/rony) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/371009) |
| Lima | MEI | 70 | 74 | A n/d/5 · ano 6 | A ~83 · ano 100 | 0G+0A (SA 0) | 6,18 (A) · 6,18 (ano) FotMob | – | **68** | Chegou em 04/09 e jogou 5 jogos da A, 98' de ~1.260' possíveis (8%), nota 6,18. Quem não joga cai:. 74 → 68. | mercado €2,0 mi → base 74 · desempenho 64,3 (nota 6,18 + G+A→63,0) · peso 0,03 · participação -6.2 | [ogol](https://www.ogol.com.br/jogador/lima/444125) · [FotMob](https://www.fotmob.com/players/671606/lima) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/387611) |
| Joao Paulo | GOL | 72 | 74 | A n/d/2 · ano 0 | A 92 · ano 0 | 0G+0A (SA 0) | 5,56 (A) · 5,16 (ano) FotMob | – | **67** | Perdeu o lugar: 2 jogos da A (90'), nota 5,16, 8 jogos no ano (6 deles de outro clube, Baiano). Cai 8. 74 → 67. | mercado €2,0 mi → base 74 · desempenho 56,4 (nota 5,16) · peso 0,03 · participação -6.8 | [ogol](https://www.ogol.com.br/jogador/joao-paulo/374184) · [FotMob](https://www.fotmob.com/players/535896/joao-paulo) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/275412) |
| Thaciano | MEI | 72 | 73 | A 7/21 · ano 38 | A 684 · ano 1291 | 5G+1A (SA 2) | 6,44 (A) · 6,46 (ano) FotMob | – | **67** | 21 jogos na A, 7 titularidades, 684': 20% do possível, nota 6,44, a pior entre quem jogou mais de 500'. 73 → 67. | mercado €1,0 mi → base 73 · desempenho 68,7 (nota 6,44 + G+A→69,5) · peso 0,38 · participação -4.8 | [ogol](https://www.ogol.com.br/jogador/thaciano/357989) · [FotMob](https://www.fotmob.com/players/687496/thaciano) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/392487) |
| Miguelito | MEI | 62 | 68 | A 6/11 · ano 26 | A 482 · ano 1086 | 2G+3A (SA 3) | 6,89 (A) · 6,80 (ano) FotMob | 6 amist. · 518' (0G 0A) | **66** | 22 anos, 11 jogos na A (482'), 26 no ano; 2G+4A, nota 6,84; seleção da Bolívia (6 amistosos). Participação de 14%:. 68 → 66. | mercado €5,0 mi → base 68 · desempenho 71,0 (nota 6,84 + G+A→70,5) · peso 0,29 · participação -2.6 | [ogol](https://www.ogol.com.br/jogador/miguelito/999773) · [FotMob](https://www.fotmob.com/players/1312459/miguelito) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1063811) |
| Vinicius Lira | LAT | 45 | 61 | A 4/5 · ano 11 | A 353 · ano 703 | 0G+0A (SA 0) | 6,38 (A) · 6,70 (ano) FotMob | – | **63** | Lesão de ligamento cruzado (março): jogou 5 jogos da A até lá (353', nota 6,36), 11 no ano; fora o resto da temporada. A lesão não derruba o nível;. 61 → 63. | mercado €4,0 mi → base 61 · desempenho 70,3 (nota 6,7) · peso 0,19 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/vinicius-lira/941516) · [FotMob](https://www.fotmob.com/players/1733364/vinicius-lira) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1253844) |
| Joao Ananias | ZAG | 48 | 62 | A 4/7 · ano 0 | A 425 · ano 0 | 0G+0A (SA 0) | 6,64 (A) · 6,84 (ano) FotMob | – | **62** | 19 anos, 7 jogos na A (4 titular, 425'), 14 no ano, nota 6,84; também joga o Sub-20 (8 jogos). Mantém 62. 62 → 62. | mercado €0 mi → base 62 · desempenho 71,6 (nota 6,84) · peso 0,0 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/pepe-fermino/941505) · [FotMob](https://www.fotmob.com/players/1797982/joao-ananias) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1005585) |
| Caballero | ATA | 68 | 66 | A 4/9 · ano 15 | A 256 · ano 552 | 0G+0A (SA 0) | 6,52 (A) · 6,59 (ano) FotMob | 5 amist. · 139' (3G 0A) | **59** | Voltou do empréstimo (Portsmouth) em jul/26: 15 jogos pelo Santos no ano, 552', 0 gol; só entra do banco. Seleção do Paraguai (5 amistosos, 3 gols). 66 → 59. | mercado €1,0 mi → base 66 · desempenho 65,9 (nota 6,59 + G+A→62,5) · peso 0,16 · participação -6.8 | [ogol](https://www.ogol.com.br/jogador/gustavo-caballero/729670) · [FotMob](https://www.fotmob.com/players/1347933/gustavo-caballero) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/891672) |
| Mateus Xavier | ATA | – | 57 | A 0/1 · ano 5 | A 4 · ano 41 | 0G+0A (SA 0) | – (A) · 6,16 (ano) FotMob | – | **57** | 19 anos, quase só Sub-20 (17 jogos, 5G no Brasileiro Sub-20, 1.264') e 1 jogo / 4' na A. Mantém 57. 57 → 57. | mercado €0,4 mi → base 57 · desempenho 64,2 (nota 6,16 + G+A→63,0) · peso 0,01 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/mateus-xavier/1042221) · [FotMob](https://www.fotmob.com/players/1657067/mateus-xavier) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1220141) |
| Joao Alencar | ZAG | 47 | 54 | A 6/7 · ano 7 | A 416 · ano 416 | 0G+0A (SA 0) | 6,88 (A) · 6,88 (ano) FotMob | – | **56** | 19 anos, 7 jogos na A (6 titular, 416'), nota 6,88; lesão de ligamento cruzado (retorno ago/2027). 54 → 56. | mercado €0 mi → base 54 · desempenho 71,9 (nota 6,88) · peso 0,13 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/joao-alencar/914308) · [FotMob](https://www.fotmob.com/players/1763623/joao-alencar) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1117807) |
| Pepe Fermino | MEI | – | 54 | A n/d/None · ano 0 | A 0 · ano 0 | 0G+0A (SA 0) | – (A) · – (ano) FotMob | – | **54** | 19 anos, sem jogo profissional em 2026 (Sub-20: 7 jogos, 420'). Mantém 54. 54 → 54. | mercado €0 mi → base 54 · peso 0,0 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/pepe-fermino/941505) · [FotMob](https://www.fotmob.com/players/1927463/pepe-fermino) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1005585) |
| Nadson | ATA | 44 | 54 | A 0/1 · ano 2 | A 26 · ano 29 | 0G+0A (SA 0) | 6,93 (A) · 6,97 (ano) FotMob | – | **54** | 17 anos, na base: 10G em 32 jogos (Sub-17 e Sub-20), 1 jogo / 26' na A. Mantém 54. 54 → 54. | mercado €1,0 mi → base 54 · desempenho 67,9 (nota 6,97 + G+A→63,0) · peso 0,01 · participação +0.0 | [ogol](https://www.ogol.com.br/jogador/nadson/1047757) · [FotMob](https://www.fotmob.com/players/1931723/nadson) · [TM](https://www.transfermarkt.com.br/x/profil/spieler/1355386) |

### 5.4 Onde as fontes divergem, e qual usei

- **Bontempo**: jogos no ano **53** nas três fontes (FotMob 53, ogol 53 + 3 de seleção, Transfermarkt 53); minutos 3.780' (TM) e 3.781' (ogol); assistências **5** nas três; gols **6** (Transfermarkt e FotMob) contra **5** (ogol: 0 na Série A, o FotMob põe 1). Usei 6, que dois de três
  dão e que o FotMob detalha por competição; a diferença é de um gol e não muda o overall. Os "40 a 51 jogos" e "4 a 5 gols" que circularam não aparecem em nenhuma dessas páginas (o ogol e o FotMob contam 53 no clube; a Wikipédia dá 90 jogos pelo Santos na **carreira**).
  **Seleção**: o ogol registra 3 amistosos pela seleção (136', 1 assistência, novembro/2026) e a Wikipédia diz 4 jogos; usei só o fato da convocação, não a contagem.
- **Caballero**: o FotMob conta 5 jogos pelo Santos em 2026 (só depois de voltar do Portsmouth em julho); Transfermarkt e ogol contam **15** (552'), somando o início do ano. Usei 15/552'.
- **Barbosa**: assistências 12 (Transfermarkt e ogol) contra 11 (FotMob). Usei 12 (sem efeito na nota).
- **Escobar** (gols: TM 0, FotMob e ogol 1), **Miguelito** (assistências: TM 3, FotMob e ogol 4): usei o valor que duas fontes dão.
- **Brazão**: "50 jogos, 4.500', todos titular" bate nas três fontes (Transfermarkt, FotMob, ogol), mas **na Série A foram 24 dos 38** (2.160'): ficou fora por lesão no ombro (registrada em 17/09; "fora a temporada") e o Diógenes assumiu o gol (14 jogos da A, nota 7,28).
- **João Paulo e Ananias**: o Transfermarkt não traz jogos pelo Santos (0); usei ogol (2 jogos, 90' na Série A) e FotMob (14 jogos do Ananias, nota 6,84).
- **Rodinei e Lucas Veríssimo**: a página do ogol não traz o resumo de 2026; usei Transfermarkt e FotMob, que coincidem.

### 5.5 Resultado e limites

- Mudança em relação à #124 (jogadores com 3 pontos ou mais): **sobem** Diogenes (+7), Bontempo (+7), Neymar Jr (+6), Gustavinho (+5), Escobar (+3), Barbosa (+3); **caem** Joao Paulo (-7), Caballero (-7), Lima (-6), Thaciano (-6), Rony (-6), Moises (-5), Lucas Verissimo (-3), Joao Schmidt (-3). Neymar e Bontempo são decisão do Kauã.
- **Santos continua "realista, com carinho"**: XI médio **74,0 → 74,6** (4º da liga, atrás de Flamengo 77,3, Palmeiras 75,5 e Cruzeiro 74,9; foi 7º na tabela real). Melhor jogador da liga: Neymar 84 (os demais topos ficam em 80); a média da liga A quase não muda (XI 72,84 → 72,87).
- Limites: a nota do FotMob não é normalizada por posição (goleiros e zagueiros tendem a nota menor); titularidade de goleiros não existe no FotMob; para quem veio no meio de 2026 os minutos na Série A pelo Santos são estimados (marcados com `~`); só o Santos foi refeito assim, os outros 19 clubes seguem pela escala de valor de mercado da primeira passada. A população de comparação dos percentis (atacantes e meias da Série A com 900' ou mais) são os 92 que casam com o elenco do jogo pelo nome; o G+A por 90' da temporada inteira inclui Paulista e Sul-Americana e é comparado com a Série A. **Reprodutibilidade**: os overalls do Santos foram levantados com FotMob/ogol/Transfermarkt e **não** saem de `ferramentas/atualizar_elencos_br.py --gerar`, que regeneraria o Santos pela escala de mercado (e desfaria esta seção); se a ferramenta for rodada de novo, reaplicar a seção 5.

## 6. Maiores movimentos por clube

Os 5 maiores aumentos e as 3 maiores quedas de overall entre quem já estava no jogo, mais os 3 melhores que chegaram; ao lado, quem saiu.

### Atletico-MG ([plantel no Transfermarkt](https://www.transfermarkt.com.br/clube-atletico-mineiro/kader/verein/330/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Pascini](https://www.transfermarkt.com.br/x/profil/spieler/1355484) | LAT | 18 | 2,5 | 43 → **58** (pot 70) | 1283' |  |
| [Vitao](https://www.transfermarkt.com.br/x/profil/spieler/1355486) | ZAG | 18 | 1,5 | 44 → **57** (pot 69) | 1668' |  |
| [Cisse](https://www.transfermarkt.com.br/x/profil/spieler/1410674) | VOL | 19 | 2,5 | 48 → **60** (pot 70) | 1374' |  |
| [Caua Soares](https://www.transfermarkt.com.br/x/profil/spieler/1365061) | ATA | 18 | 1,5 | 46 → **57** (pot 69) | 377' |  |
| [Indio](https://www.transfermarkt.com.br/x/profil/spieler/1339551) | MEI | 18 | 0,0 | 42 → **52** (pot 64) | 50' |  |
| [Everson](https://www.transfermarkt.com.br/x/profil/spieler/106032) | GOL | 36 | 0,9 | 76 → **72** | 4860' |  |
| [Gustavo Scarpa](https://www.transfermarkt.com.br/x/profil/spieler/330085) | MEI | 32 | 4,5 | 80 → **76** | 1356' |  |
| [Kevin Castano](https://www.transfermarkt.com.br/x/profil/spieler/857948) | VOL | 26 | 5,0 | 74 → **70** | 1336' |  |

Saíram: ninguém. Elenco: 31 jogadores.

### Bahia ([plantel no Transfermarkt](https://www.transfermarkt.com.br/esporte-clube-bahia/kader/verein/10010/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Dell](https://www.transfermarkt.com.br/x/profil/spieler/1328021) | ATA | 18 | 4,0 | 50 → **59** (pot 71) | 606' |  |
| [Ruan Pablo](https://www.transfermarkt.com.br/x/profil/spieler/1220614) | ATA | 18 | 8,0 | 52 → **61** (pot 74) | 326' |  |
| [David Martins](https://www.transfermarkt.com.br/x/profil/spieler/1255012) | MEI | 19 | 1,0 | 50 → **58** (pot 68) | 373' |  |
| [Luiz Gustavo](https://www.transfermarkt.com.br/x/profil/spieler/1220468) | ZAG | 20 | 0,6 | 52 → **59** (pot 67) | 450' |  |
| [Ze Guilherme](https://www.transfermarkt.com.br/x/profil/spieler/1084816) | LAT | 21 | 0,4 | 55 → **61** (pot 68) | 663' |  |
| [Caio Alexandre](https://www.transfermarkt.com.br/x/profil/spieler/727751) | VOL | 27 | 7,0 | 77 → **71** | 1483' |  |
| [Marcos Victor](https://www.transfermarkt.com.br/x/profil/spieler/980463) | ZAG | 24 | 0,5 | 70 → **65** | 1088' |  |
| [Erick Pulga](https://www.transfermarkt.com.br/x/profil/spieler/936544) | ATA | 26 | 13,0 | 77 → **73** | 3133' |  |
| [Cristian Olivera](https://www.transfermarkt.com.br/x/profil/spieler/657746) | ATA | 24 | 5,0 | – → **70** | 2415' | chegou |
| [Leo Vieira](https://www.transfermarkt.com.br/x/profil/spieler/67144) | GOL | 36 | 0,2 | – → **70** | 945' | chegou |
| [Lautaro Lopez](https://www.transfermarkt.com.br/x/profil/spieler/1036450) | VOL | 21 | 0,4 | – → **61** (pot 68) | – | chegou |

Saíram: Lautaro Lopez (60), Iago Borduchi (68), Fredi Lippert (52), Caio Suassuna (48), Kike Olivera (68), Kaue Furquim (45), Leo Vieira (50). Elenco: 32 jogadores.

### Botafogo ([plantel no Transfermarkt](https://www.transfermarkt.com.br/botafogo-rio-de-janeiro/kader/verein/537/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Kadir](https://www.transfermarkt.com.br/x/profil/spieler/1464878) | ATA | 19 | 2,0 | 50 → **60** (pot 70) | 856' |  |
| [Gabriel Justino](https://www.transfermarkt.com.br/x/profil/spieler/1127043) | ZAG | 20 | 1,5 | 53 → **61** (pot 69) | 1953' |  |
| [Cristhian Loor](https://www.transfermarkt.com.br/x/profil/spieler/1074501) | GOL | 20 | 0,3 | 50 → **58** (pot 66) | – |  |
| [Domingos Andrade](https://www.transfermarkt.com.br/x/profil/spieler/666541) | MEI | 23 | 1,5 | 60 → **67** (pot 71) | 170' |  |
| [Huguinho](https://www.transfermarkt.com.br/x/profil/spieler/1364573) | VOL | 19 | 3,0 | 55 → **61** (pot 71) | 1696' |  |
| [Mateo Ponte](https://www.transfermarkt.com.br/x/profil/spieler/856047) | LAT | 23 | 3,0 | 72 → **69** (pot 73) | 1596' |  |
| [Arthur Cabral](https://www.transfermarkt.com.br/x/profil/spieler/390638) | ATA | 28 | 9,0 | 76 → **74** | 3163' |  |
| [Ferraresi](https://www.transfermarkt.com.br/x/profil/spieler/466336) | ZAG | 28 | 5,0 | 74 → **72** | 2989' |  |
| [Paulinho](https://www.transfermarkt.com.br/x/profil/spieler/520492) | LAT | 31 | 0,4 | – → **71** | 217' | chegou |
| [Lucas Villalba](https://www.transfermarkt.com.br/x/profil/spieler/874844) | ATA | 25 | 1,5 | – → **67** | 1154' | chegou |
| [Danilo](https://www.transfermarkt.com.br/x/profil/spieler/519731) | ATA | 27 | 1,5 | – → **67** | 574' | chegou |

Saíram: Cuiabano (72), Danilo Pereira (54), Lucas Emanuel (69), Newton (68). Elenco: 34 jogadores.

### Ceara ([plantel no Transfermarkt](https://www.transfermarkt.com.br/ceara-sporting-club/kader/verein/2029/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Lucca](https://www.transfermarkt.com.br/x/profil/spieler/982549) | ATA | 23 | 0,6 | 60 → **66** (pot 70) | 1990' |  |
| [Eder](https://www.transfermarkt.com.br/x/profil/spieler/375690) | ZAG | 31 | 0,2 | 66 → **70** | 3691' |  |
| [Rafael Ramos](https://www.transfermarkt.com.br/x/profil/spieler/290388) | LAT | 31 | 0,3 | 69 → **71** | 2092' |  |
| [Richardson](https://www.transfermarkt.com.br/x/profil/spieler/145573) | VOL | 35 | 0,1 | 68 → **69** | 1510' |  |
| [Lucas Mugni](https://www.transfermarkt.com.br/x/profil/spieler/148231) | MEI | 34 | 0,1 | 70 → **70** | 453' |  |
| [Richard](https://www.transfermarkt.com.br/x/profil/spieler/159893) | GOL | 35 | 0,1 | 70 → **69** | 3767' |  |
| [Luizao](https://www.transfermarkt.com.br/x/profil/spieler/381032) | ZAG | 34 | 0,4 | – → **71** | 3399' | chegou |
| [Bryan Borges](https://www.transfermarkt.com.br/x/profil/spieler/524568) | LAT | 30 | 0,3 | – → **71** | 1089' | chegou |
| [Savio](https://www.transfermarkt.com.br/x/profil/spieler/607093) | LAT | 31 | 0,3 | – → **71** | 685' | chegou |

Saíram: Keiller (68), Bruno Ferreira (62), Matheus Bahia (68), Nicolas (66), Fabiano (64), Marllon (68), Gabriel Lacerda (69), Willian Machado (67), Marcos Victor (66), Fernando Sobral (69), Dieguinho (67), Matheus Andrade (64)…. Elenco: 30 jogadores.

### Corinthians ([plantel no Transfermarkt](https://www.transfermarkt.com.br/corinthians-sao-paulo/kader/verein/199/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Andre](https://www.transfermarkt.com.br/x/profil/spieler/1221818) | MEI | 20 | 16,0 | 54 → **68** (pot 79) | 2967' |  |
| [Dieguinho](https://www.transfermarkt.com.br/x/profil/spieler/1257132) | MEI | 19 | 5,0 | 50 → **62** (pot 73) | 771' |  |
| [Kaio Cesar](https://www.transfermarkt.com.br/x/profil/spieler/766258) | ATA | 22 | 5,0 | 58 → **68** (pot 74) | 2440' |  |
| [Kaue](https://www.transfermarkt.com.br/x/profil/spieler/1005653) | GOL | 22 | 1,0 | 55 → **64** (pot 69) | 450' |  |
| [Joao Pedro](https://www.transfermarkt.com.br/x/profil/spieler/1005650) | ZAG | 22 | 4,0 | 62 → **68** (pot 73) | 810' |  |
| [Hugo Souza](https://www.transfermarkt.com.br/x/profil/spieler/574901) | GOL | 27 | 12,0 | 79 → **72** | 5130' |  |
| [Matheus Pereira](https://www.transfermarkt.com.br/x/profil/spieler/323934) | MEI | 28 | 1,5 | 76 → **69** | 1227' |  |
| [Yuri Alberto](https://www.transfermarkt.com.br/x/profil/spieler/489893) | ATA | 25 | 23,0 | 80 → **75** | 3061' |  |
| [Leo Mana](https://www.transfermarkt.com.br/x/profil/spieler/838387) | LAT | 22 | 0,5 | – → **63** (pot 68) | – | chegou |
| [Bahia](https://www.transfermarkt.com.br/x/profil/spieler/1004739) | MEI | 20 | 0,0 | – → **57** (pot 65) | 45' | chegou |

Saíram: Joao Vitor (45), Luiz Gustavo (55), Gui Amorim (46). Elenco: 33 jogadores.

### Cruzeiro ([plantel no Transfermarkt](https://www.transfermarkt.com.br/ec-cruzeiro-belo-horizonte/kader/verein/609/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Otavio](https://www.transfermarkt.com.br/x/profil/spieler/997947) | GOL | 20 | 10,0 | 50 → **66** (pot 76) | 3465' |  |
| [Jonathan Jesus](https://www.transfermarkt.com.br/x/profil/spieler/1083207) | ZAG | 22 | 12,0 | 60 → **71** (pot 78) | 3517' |  |
| [Kaua Moraes](https://www.transfermarkt.com.br/x/profil/spieler/1388409) | LAT | 20 | 3,0 | 52 → **63** (pot 71) | 1027' |  |
| [Kaique Kenji](https://www.transfermarkt.com.br/x/profil/spieler/1253814) | ATA | 20 | 3,0 | 52 → **63** (pot 71) | 856' |  |
| [Felipe Morais](https://www.transfermarkt.com.br/x/profil/spieler/1360820) | VOL | 18 | 2,0 | 48 → **57** (pot 69) | 458' |  |
| [Cassio](https://www.transfermarkt.com.br/x/profil/spieler/50144) | GOL | 39 | 0,2 | 77 → **70** | 1250' |  |
| [Gabriel Pec](https://www.transfermarkt.com.br/x/profil/spieler/703321) | ATA | 25 | 7,0 | 77 → **71** | 62' |  |
| [Luis Sinisterra](https://www.transfermarkt.com.br/x/profil/spieler/512385) | ATA | 27 | 11,0 | 77 → **73** | 513' |  |
| [Lucas Romero](https://www.transfermarkt.com.br/x/profil/spieler/242201) | VOL | 32 | 2,5 | – → **75** | 3393' | chegou |
| [Lucas Villalba](https://www.transfermarkt.com.br/x/profil/spieler/240913) | LAT | 32 | 1,7 | – → **74** | 2205' | chegou |
| [Luciano Rodriguez](https://www.transfermarkt.com.br/x/profil/spieler/856143) | ATA | 23 | 9,0 | – → **72** (pot 78) | 129' | chegou |

Saíram: Lucas Villalba (71), Lucas Romero (68), Christian (62). Elenco: 32 jogadores.

### Flamengo ([plantel no Transfermarkt](https://www.transfermarkt.com.br/flamengo-rio-de-janeiro/kader/verein/614/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Andrew](https://www.transfermarkt.com.br/x/profil/spieler/610417) | GOL | 25 | 5,0 | 58 → **70** | 630' |  |
| [Evertton Araujo](https://www.transfermarkt.com.br/x/profil/spieler/931007) | VOL | 23 | 14,0 | 62 → **73** (pot 79) | 2159' |  |
| [Joaquin Freitas](https://www.transfermarkt.com.br/x/profil/spieler/1324003) | ATA | 20 | 2,0 | 52 → **62** (pot 70) | 170' |  |
| [Dyogo Alves](https://www.transfermarkt.com.br/x/profil/spieler/1082543) | GOL | 22 | 0,4 | 55 → **62** (pot 67) | 19' |  |
| [Anthony Valencia](https://www.transfermarkt.com.br/x/profil/spieler/974374) | ATA | 23 | 1,8 | 63 → **68** (pot 72) | 38' |  |
| [Emerson Royal](https://www.transfermarkt.com.br/x/profil/spieler/476344) | LAT | 27 | 5,0 | 76 → **70** | 2995' |  |
| [De Arrascaeta](https://www.transfermarkt.com.br/x/profil/spieler/248410) | MEI | 32 | 14,0 | 85 → **80** | 2912' |  |
| [Gonzalo Plata](https://www.transfermarkt.com.br/x/profil/spieler/592735) | ATA | 26 | 9,0 | 77 → **72** | 2357' |  |
| [Joao Souza](https://www.transfermarkt.com.br/x/profil/spieler/1193868) | ZAG | 19 | 0,8 | – → **58** (pot 68) | 349' | chegou |

Saíram: Joao Victor (48), Lorran (58). Elenco: 27 jogadores.

### Fluminense ([plantel no Transfermarkt](https://www.transfermarkt.com.br/fluminense-rio-de-janeiro/kader/verein/2462/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Julio Fidelis](https://www.transfermarkt.com.br/x/profil/spieler/1119008) | LAT | 20 | 0,5 | 47 → **59** (pot 67) | 442' |  |
| [Riquelme](https://www.transfermarkt.com.br/x/profil/spieler/1219749) | MEI | 19 | 6,0 | 52 → **62** (pot 73) | 349' |  |
| [Matheus Reis](https://www.transfermarkt.com.br/x/profil/spieler/1124296) | ATA | 19 | 0,0 | 46 → **54** (pot 64) | 166' |  |
| [John Kennedy](https://www.transfermarkt.com.br/x/profil/spieler/856085) | ATA | 24 | 12,0 | 66 → **73** | 2371' |  |
| [Marcelo Pitaluga](https://www.transfermarkt.com.br/x/profil/spieler/662334) | GOL | 23 | 0,2 | 58 → **63** (pot 67) | – |  |
| [Fabio](https://www.transfermarkt.com.br/x/profil/spieler/22415) | GOL | 46 | 0,1 | 78 → **69** | 5490' |  |
| [Thiago Silva](https://www.transfermarkt.com.br/x/profil/spieler/29241) | ZAG | 42 | 0,5 | 78 → **71** | 1370' |  |
| [Hulk](https://www.transfermarkt.com.br/x/profil/spieler/80562) | ATA | 40 | 1,0 | 79 → **73** | 1654' |  |
| [Jhonny](https://www.transfermarkt.com.br/x/profil/spieler/992534) | LAT | 24 | 0,3 | – → **65** | – | chegou |
| [Leo Jance](https://www.transfermarkt.com.br/x/profil/spieler/1219751) | LAT | 21 | 0,0 | – → **59** (pot 66) | 16' | chegou |
| [Luis Fernando](https://www.transfermarkt.com.br/x/profil/spieler/1084666) | VOL | 21 | 0,0 | – → **59** (pot 66) | 8' | chegou |

Saíram: ninguém. Elenco: 35 jogadores.

### Fortaleza ([plantel no Transfermarkt](https://www.transfermarkt.com.br/fortaleza-ec/kader/verein/10870/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Pierre](https://www.transfermarkt.com.br/x/profil/spieler/802646) | VOL | 24 | 0,9 | 62 → **66** | 3191' |  |
| [Lucas Sasha](https://www.transfermarkt.com.br/x/profil/spieler/121986) | VOL | 36 | 0,1 | 66 → **69** | 4105' |  |
| [Lucas Crispim](https://www.transfermarkt.com.br/x/profil/spieler/344626) | MEI | 32 | 0,5 | 70 → **71** | 1366' |  |
| [Joao Ricardo](https://www.transfermarkt.com.br/x/profil/spieler/270420) | GOL | 38 | 0,2 | 74 → **70** | 3301' |  |
| [Luiz Fernando](https://www.transfermarkt.com.br/x/profil/spieler/372013) | ATA | 30 | 1,8 | – → **74** | 3582' | chegou |
| [Tomas Cardona](https://www.transfermarkt.com.br/x/profil/spieler/422700) | ZAG | 31 | 0,8 | – → **72** | 2222' | chegou |
| [Chico da Costa](https://www.transfermarkt.com.br/x/profil/spieler/559602) | ATA | 31 | 0,8 | – → **72** | 266' | chegou |

Saíram: Helton Leite (68), Brenno (66), Tinga (68), Bruno Pacheco (67), Eros Mancuso (69), Weverson (66), Cristovam (55), Benjamin Kuscevic (71), Marcelo Benevenuto (70), Gaston Avila (70), Emanuel Britez (66), Guilherme (56)…. Elenco: 32 jogadores.

### Gremio ([plantel no Transfermarkt](https://www.transfermarkt.com.br/gremio-porto-alegre/kader/verein/210/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Pedro Gabriel](https://www.transfermarkt.com.br/x/profil/spieler/1253927) | LAT | 19 | 2,0 | 48 → **60** (pot 70) | 1727' |  |
| [Gabriel Menegon](https://www.transfermarkt.com.br/x/profil/spieler/1446971) | GOL | 18 | 0,0 | 40 → **52** (pot 64) | 11' |  |
| [Wallace](https://www.transfermarkt.com.br/x/profil/spieler/1219466) | ZAG | 21 | 3,0 | 54 → **65** (pot 72) | 1853' |  |
| [Luis Eduardo](https://www.transfermarkt.com.br/x/profil/spieler/1355268) | ZAG | 18 | 0,5 | 44 → **55** (pot 67) | 421' |  |
| [Roger](https://www.transfermarkt.com.br/x/profil/spieler/1260202) | MEI | 18 | 0,4 | 46 → **54** (pot 66) | 312' |  |
| [Weverton](https://www.transfermarkt.com.br/x/profil/spieler/69400) | GOL | 38 | 0,7 | 76 → **71** | 5130' |  |
| [Wagner Leonardo](https://www.transfermarkt.com.br/x/profil/spieler/671572) | ZAG | 27 | 2,0 | 73 → **68** | 1371' |  |
| [Braithwaite](https://www.transfermarkt.com.br/x/profil/spieler/95732) | ATA | 35 | 0,8 | 76 → **72** | 1719' |  |
| [Riquelme](https://www.transfermarkt.com.br/x/profil/spieler/1221317) | MEI | 20 | 2,0 | – → **62** (pot 70) | 190' | chegou |
| [Thiago Beltrame](https://www.transfermarkt.com.br/x/profil/spieler/959088) | GOL | 23 | 0,0 | – → **62** (pot 66) | 75' | chegou |
| [Tiago Augusto](https://www.transfermarkt.com.br/x/profil/spieler/1285798) | MEI | 18 | 0,5 | – → **55** (pot 67) | 424' | chegou |

Saíram: Riquelme (66), Thiago Beltrame (47). Elenco: 33 jogadores.

### Internacional ([plantel no Transfermarkt](https://www.transfermarkt.com.br/sc-internacional-porto-alegre/kader/verein/6600/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Matheus Cunha](https://www.transfermarkt.com.br/x/profil/spieler/876739) | GOL | 25 | 2,5 | 58 → **68** | 992' |  |
| [Allex](https://www.transfermarkt.com.br/x/profil/spieler/1220008) | MEI | 20 | 1,0 | 52 → **60** (pot 68) | 1247' |  |
| [Kayky](https://www.transfermarkt.com.br/x/profil/spieler/668265) | ATA | 23 | 4,0 | 62 → **70** (pot 74) | 174' |  |
| [Victor Gabriel](https://www.transfermarkt.com.br/x/profil/spieler/834444) | ZAG | 22 | 4,0 | 62 → **68** (pot 73) | 1865' |  |
| [Juninho](https://www.transfermarkt.com.br/x/profil/spieler/383638) | ZAG | 31 | 0,7 | 66 → **72** | 1708' |  |
| [Alerrandro](https://www.transfermarkt.com.br/x/profil/spieler/371996) | ATA | 26 | 2,5 | 74 → **68** | 1969' |  |
| [Alan Patrick](https://www.transfermarkt.com.br/x/profil/spieler/104505) | MEI | 35 | 2,0 | 79 → **74** | 3159' |  |
| [Rodrigo Villagra](https://www.transfermarkt.com.br/x/profil/spieler/657220) | VOL | 25 | 3,5 | 72 → **69** | 2925' |  |
| [Paulinho Paula](https://www.transfermarkt.com.br/x/profil/spieler/534473) | MEI | 29 | 1,0 | – → **71** | 1718' | chegou |
| [Braian Aguirre](https://www.transfermarkt.com.br/x/profil/spieler/829378) | LAT | 26 | 2,5 | – → **68** | 2192' | chegou |
| [Kauan](https://www.transfermarkt.com.br/x/profil/spieler/1094530) | GOL | 23 | 0,0 | – → **62** (pot 66) | 703' | chegou |

Saíram: Braian Aguirre (70), Kauan Jesus (60), Vitao (75), Richard (68). Elenco: 30 jogadores.

### Juventude ([plantel no Transfermarkt](https://www.transfermarkt.com.br/esporte-clube-juventude/kader/verein/10492/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Rodrigo Sam](https://www.transfermarkt.com.br/x/profil/spieler/363174) | ZAG | 31 | 0,3 | 63 → **71** | 4030' |  |
| [Luis Mandaca](https://www.transfermarkt.com.br/x/profil/spieler/892091) | MEI | 25 | 1,7 | 62 → **68** | 2286' |  |
| [Alan Ruschel](https://www.transfermarkt.com.br/x/profil/spieler/75080) | LAT | 37 | 0,1 | 64 → **69** | 120' |  |
| [Jandrei](https://www.transfermarkt.com.br/x/profil/spieler/512344) | GOL | 33 | 0,4 | 68 → **71** | 4410' |  |
| [Emerson Galego](https://www.transfermarkt.com.br/x/profil/spieler/1047465) | ATA | 27 | 0,1 | 63 → **63** | 117' |  |
| [Alisson Safira](https://www.transfermarkt.com.br/x/profil/spieler/443338) | ATA | 31 | 0,7 | – → **72** | 3268' | chegou |
| [Lucas Mineiro](https://www.transfermarkt.com.br/x/profil/spieler/432958) | VOL | 30 | 0,9 | – → **72** | 2632' | chegou |
| [Manuel Castro](https://www.transfermarkt.com.br/x/profil/spieler/335984) | ATA | 31 | 0,8 | – → **72** | 1340' | chegou |

Saíram: Gaston Guruceaga (66), Marcos Miranda (62), Abner (62), Marcelo Hermes (66), Reginaldo (62), Igor Marques (64), Wilker Angel (67), Ewerton (65), Luan (64), Nata (62), Cipriano (60), Juan Sforza (66)…. Elenco: 33 jogadores.

### Mirassol ([plantel no Transfermarkt](https://www.transfermarkt.com.br/mirassol-futebol-clube-sp-/kader/verein/3876/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Thomazella](https://www.transfermarkt.com.br/x/profil/spieler/143855) | GOL | 36 | 0,0 | 56 → **69** | 180' |  |
| [Andre Luis](https://www.transfermarkt.com.br/x/profil/spieler/539203) | ATA | 32 | 1,0 | 64 → **73** | 1375' |  |
| [Carlos Eduardo](https://www.transfermarkt.com.br/x/profil/spieler/110078) | MEI | 37 | 0,6 | 64 → **72** | 2421' |  |
| [Gabriel](https://www.transfermarkt.com.br/x/profil/spieler/995883) | ZAG | 23 | 0,7 | 58 → **66** (pot 70) | 874' |  |
| [Ze Roberto](https://www.transfermarkt.com.br/x/profil/spieler/305428) | ATA | 33 | 0,3 | 63 → **71** | 145' |  |
| [Elias](https://www.transfermarkt.com.br/x/profil/spieler/525510) | LAT | 27 | 0,6 | 66 → **65** | 104' |  |
| [Carlos Eduardo](https://www.transfermarkt.com.br/x/profil/spieler/363794) | ATA | 30 | 0,5 | – → **71** | 1420' | chegou |
| [Gustavo Silva](https://www.transfermarkt.com.br/x/profil/spieler/636314) | ATA | 29 | 1,0 | – → **71** | 429' | chegou |
| [Igor Formiga](https://www.transfermarkt.com.br/x/profil/spieler/688690) | LAT | 27 | 4,0 | – → **70** | 3532' | chegou |

Saíram: Igor Marques (64), Joao Wellington (60), Wallison Luiz (63), Gustavo Mosquito (68), Vinicius Bacchi (46). Elenco: 30 jogadores.

### Palmeiras ([plantel no Transfermarkt](https://www.transfermarkt.com.br/se-palmeiras-sao-paulo/kader/verein/1023/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Arthur](https://www.transfermarkt.com.br/x/profil/spieler/1115722) | LAT | 21 | 4,0 | 56 → **65** (pot 72) | 2437' |  |
| [Benedetti](https://www.transfermarkt.com.br/x/profil/spieler/1253807) | ZAG | 20 | 4,0 | 57 → **63** (pot 71) | 804' |  |
| [Larson](https://www.transfermarkt.com.br/x/profil/spieler/1116605) | MEI | 21 | 1,0 | 57 → **62** (pot 69) | 573' |  |
| [Marcelo Lomba](https://www.transfermarkt.com.br/x/profil/spieler/53015) | GOL | 39 | 0,1 | 64 → **69** | 540' |  |
| [Bruno Bertinato](https://www.transfermarkt.com.br/x/profil/spieler/323929) | GOL | 28 | 0,0 | 60 → **64** | – |  |
| [Paulinho](https://www.transfermarkt.com.br/x/profil/spieler/428791) | ATA | 26 | 7,0 | 79 → **71** | 193' |  |
| [Vitor Roque](https://www.transfermarkt.com.br/x/profil/spieler/943837) | ATA | 21 | 38,0 | 80 → **73** (pot 84) | 2323' |  |
| [Gustavo Gomez](https://www.transfermarkt.com.br/x/profil/spieler/215390) | ZAG | 33 | 3,5 | 81 → **75** | 4801' |  |
| [Jose Manuel Lopez](https://www.transfermarkt.com.br/x/profil/spieler/844797) | ATA | 25 | 30,0 | – → **76** | 4705' | chegou |
| [Erick Bele](https://www.transfermarkt.com.br/x/profil/spieler/1180021) | MEI | 19 | 1,0 | – → **58** (pot 68) | 356' | chegou |
| [Luis Pacheco](https://www.transfermarkt.com.br/x/profil/spieler/1268048) | VOL | 18 | 1,5 | – → **57** (pot 69) | 358' | chegou |

Saíram: Flaco Lopez (81). Elenco: 27 jogadores.

### Red Bull Bragantino ([plantel no Transfermarkt](https://www.transfermarkt.com.br/red-bull-bragantino/kader/verein/8793/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Gustavo Neves](https://www.transfermarkt.com.br/x/profil/spieler/1084081) | VOL | 22 | 3,5 | 58 → **67** (pot 72) | 1639' |  |
| [Juninho Capixaba](https://www.transfermarkt.com.br/x/profil/spieler/406676) | LAT | 29 | 8,0 | 71 → **76** | 4208' |  |
| [Vinicinho](https://www.transfermarkt.com.br/x/profil/spieler/1082593) | ATA | 22 | 3,5 | 62 → **67** (pot 72) | 1392' |  |
| [Gustavo Marques](https://www.transfermarkt.com.br/x/profil/spieler/977465) | ZAG | 25 | 7,0 | 68 → **71** | 3973' |  |
| [Agustin Sant'Anna](https://www.transfermarkt.com.br/x/profil/spieler/400661) | LAT | 29 | 3,5 | 70 → **73** | 2029' |  |
| [Cleiton](https://www.transfermarkt.com.br/x/profil/spieler/468247) | GOL | 29 | 3,5 | 77 → **73** | 2262' |  |
| [Fernando](https://www.transfermarkt.com.br/x/profil/spieler/550495) | ATA | 27 | 1,5 | 70 → **67** | 1877' |  |
| [Matheus Fernandes](https://www.transfermarkt.com.br/x/profil/spieler/351892) | VOL | 28 | 1,0 | 72 → **69** | 1385' |  |
| [Tiago Volpi](https://www.transfermarkt.com.br/x/profil/spieler/227671) | GOL | 35 | 0,9 | – → **72** | 3048' | chegou |
| [Ignacio Sosa](https://www.transfermarkt.com.br/x/profil/spieler/881645) | MEI | 23 | 5,0 | – → **70** (pot 75) | 1046' | chegou |
| [Rodriguinho](https://www.transfermarkt.com.br/x/profil/spieler/743593) | MEI | 22 | 7,0 | – → **69** (pot 75) | 1657' | chegou |

Saíram: Praxedes (70), Jhon Jhon (69), Nacho Sosa (66), Joao Neto (64), Athyrson (54), Lucao (62), Nathan Mendes (60), Fernando Costa (52), Guilherme Lopes (50). Elenco: 33 jogadores.

### Sao Paulo ([plantel no Transfermarkt](https://www.transfermarkt.com.br/fc-sao-paulo/kader/verein/585/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Djhordney](https://www.transfermarkt.com.br/x/profil/spieler/1383716) | MEI | 19 | 2,0 | 49 → **60** (pot 70) | 824' |  |
| [Lucca](https://www.transfermarkt.com.br/x/profil/spieler/1269378) | ATA | 19 | 3,0 | 50 → **61** (pot 71) | 653' |  |
| [Osorio](https://www.transfermarkt.com.br/x/profil/spieler/1221747) | ZAG | 20 | 0,5 | 49 → **59** (pot 67) | 1098' |  |
| [Nicolas](https://www.transfermarkt.com.br/x/profil/spieler/1387007) | LAT | 19 | 0,0 | 47 → **54** (pot 64) | 260' |  |
| [Lucas Ramon](https://www.transfermarkt.com.br/x/profil/spieler/378189) | LAT | 32 | 0,7 | 66 → **72** | 2485' |  |
| [Rafael](https://www.transfermarkt.com.br/x/profil/spieler/68097) | GOL | 37 | 0,3 | 77 → **70** | 4950' |  |
| [Pablo Maia](https://www.transfermarkt.com.br/x/profil/spieler/892089) | VOL | 24 | 4,0 | 76 → **70** | 2258' |  |
| [Lucas Moura](https://www.transfermarkt.com.br/x/profil/spieler/77100) | MEI | 34 | 2,0 | 80 → **74** | 1375' |  |
| [Enzo Diaz](https://www.transfermarkt.com.br/x/profil/spieler/540458) | LAT | 30 | 3,0 | – → **75** | 1839' | chegou |
| [Cedric Soares](https://www.transfermarkt.com.br/x/profil/spieler/112988) | LAT | 35 | 0,5 | – → **71** | 836' | chegou |
| [Young](https://www.transfermarkt.com.br/x/profil/spieler/894532) | GOL | 24 | 0,1 | – → **63** | – | chegou |

Saíram: ninguém. Elenco: 35 jogadores.

### Sport ([plantel no Transfermarkt](https://www.transfermarkt.com.br/sport-club-do-recife/kader/verein/8718/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Fernando Sobral](https://www.transfermarkt.com.br/x/profil/spieler/350342) | MEI | 31 | 1,2 | – → **73** | 313' | chegou |
| [Marcelo Benevenuto](https://www.transfermarkt.com.br/x/profil/spieler/476339) | ZAG | 30 | 0,8 | – → **72** | 3180' | chegou |
| [Carlos de Pena](https://www.transfermarkt.com.br/x/profil/spieler/257740) | ATA | 34 | 0,7 | – → **72** | 1797' | chegou |

Saíram: Gabriel (70), Caique (64), Davi (55), Aderlan (65), Igor Carius (66), Matheus Alexandre (66), Kevyson (60), Rafael Thyere (68), Luan Candido (68), Ramon Menezes (65), Joao Silva (64), Renzo (63)…. Elenco: 27 jogadores.

### Vasco da Gama ([plantel no Transfermarkt](https://www.transfermarkt.com.br/vasco-da-gama-rio-de-janeiro/kader/verein/978/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Cauan Barros](https://www.transfermarkt.com.br/x/profil/spieler/1083966) | VOL | 22 | 7,0 | 60 → **69** (pot 75) | 2617' |  |
| [Bruno Duarte](https://www.transfermarkt.com.br/x/profil/spieler/598629) | ATA | 30 | 4,0 | 69 → **76** | 1251' |  |
| [Paulo Henrique](https://www.transfermarkt.com.br/x/profil/spieler/412594) | LAT | 30 | 6,0 | 71 → **77** | 2775' |  |
| [Claudio Spinelli](https://www.transfermarkt.com.br/x/profil/spieler/504882) | ATA | 29 | 3,0 | 68 → **73** | 1699' |  |
| [Robert Renan](https://www.transfermarkt.com.br/x/profil/spieler/958598) | ZAG | 23 | 12,0 | 69 → **73** (pot 79) | 5110' |  |
| [Alan Saldivia](https://www.transfermarkt.com.br/x/profil/spieler/989455) | ZAG | 24 | 1,2 | 72 → **67** | 2987' |  |
| [Lucas Piton](https://www.transfermarkt.com.br/x/profil/spieler/670201) | LAT | 26 | 6,0 | 76 → **71** | 2567' |  |
| [Marino Hinestroza](https://www.transfermarkt.com.br/x/profil/spieler/663319) | ATA | 24 | 4,0 | 73 → **70** | 1326' |  |
| [Jose Luis Rodriguez](https://www.transfermarkt.com.br/x/profil/spieler/430339) | LAT | 29 | 2,0 | – → **72** | 3620' | chegou |
| [Alan Lescano](https://www.transfermarkt.com.br/x/profil/spieler/991134) | MEI | 25 | 7,5 | – → **71** | 1331' | chegou |
| [Gabriel Pereira](https://www.transfermarkt.com.br/x/profil/spieler/742095) | ZAG | 26 | 6,0 | – → **71** | 611' | chegou |

Saíram: Puma Rodriguez (70). Elenco: 35 jogadores.

### Vitoria ([plantel no Transfermarkt](https://www.transfermarkt.com.br/esporte-clube-vitoria/kader/verein/2125/saison_id/2025))

| Jogador | Pos | Idade | Valor (€ mi) | Overall | Minutos 2026 | |
|---|---|---|---|---|---|---|
| [Matheusinho](https://www.transfermarkt.com.br/x/profil/spieler/365368) | MEI | 29 | 3,0 | 66 → **73** | 3655' |  |
| [Caique Goncalves](https://www.transfermarkt.com.br/x/profil/spieler/555310) | MEI | 31 | 0,5 | 64 → **71** | 3092' |  |
| [Osvaldo](https://www.transfermarkt.com.br/x/profil/spieler/76191) | ATA | 39 | 0,1 | 62 → **69** | 463' |  |
| [Tomas Pochettino](https://www.transfermarkt.com.br/x/profil/spieler/348354) | MEI | 30 | 2,5 | 68 → **75** | 391' |  |
| [Erick](https://www.transfermarkt.com.br/x/profil/spieler/515638) | ATA | 28 | 4,0 | 66 → **72** | 4100' |  |
| [Rene](https://www.transfermarkt.com.br/x/profil/spieler/1093951) | ATA | 23 | 5,0 | – → **70** (pot 75) | 3118' | chegou |
| [Ze Marcos](https://www.transfermarkt.com.br/x/profil/spieler/323850) | ZAG | 28 | 1,0 | – → **69** | 249' | chegou |
| [Mateus Silva](https://www.transfermarkt.com.br/x/profil/spieler/870778) | LAT | 28 | 0,8 | – → **68** | 1411' | chegou |

Saíram: Ronald (64), Kike Saverio (67), Ruben Ismael (48), Pedro Henrique (63), Matheuzinho (65), Pablo (64). Elenco: 35 jogadores.


## 7. Limites e decisões em aberto

1. **Quatro clubes da Série A do jogo não estão na Série A real de 2026**: Fortaleza, Ceará, Sport e Juventude (divisão A no jogo) jogam a Série B
   em 2026, e Athletico-PR, Coritiba, Chapecoense e Remo (Série A real) estão na B do jogo. Os quatro tiveram o elenco atualizado como os demais
   (por isso ficam nos últimos lugares), mas **a composição das divisões não foi tocada**: é decisão do Kauã (outra PR).
2. **Topo comprimido**: o melhor jogador da Série A passa de 86 para 80 (Paquetá, Arrascaeta, Matheus Pereira e Andreas Pereira). É o que o EA dá
   a esse nível de valor, mas deixa os clubes grandes menos destacados (XI do Flamengo 79,5 → 77,3, ainda o 1º).
   Neymar: 86 → 78 (34 anos, €8 mi; o EA dá nota alta a veterano barato, mas o limite de idade do modelo o segura).
3. **Só a Série A.** Os 16 clubes das séries B, C e D que têm elenco embutido ficam como estavam (próxima rodada, com a mesma ferramenta).
4. **A nota do EA é a escala do jogo, não uma medida da realidade**; o erro por jogador é de ~3,5 pontos. Casos individuais (um craque de mercado barato,
   um jovem muito acima do valor) podem ser ajustados à mão depois.
5. **Save e `elencos.json`**: só vale para carreira nova (o save abre com os jogadores que já tem). Um `elencos.json` na pasta do jogo **sobrepõe** os
   embutidos, e o `baixar-nova-versao` o copia da pasta anterior; não existe nenhum nas pastas do Kauã (`Documents\bras2.0`).
