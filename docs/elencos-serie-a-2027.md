# Elencos da Série A 2027 (etapa 1): 20 clubes com elenco real de dezembro de 2026, pela conta do desempenho

**Data**: 2026-12-03 · **Pedido**: Kauã (a carreira nova começa em 2027, pós-acesso; **só carreira nova**, o save atual não muda) · **Código**: bloco `ELENCOS_EMBUTIDOS` de `brasfut.py` (só os 19 clubes abaixo; o Santos já era da #126) e `ferramentas/elencos_desempenho.py` · **Testes**: `testes/test_elencos_serie_a_2027.py`.

## 1. O que muda

A Série A 2027 é a de 2026 sem Botafogo, Internacional, Remo e Chapecoense (rebaixados) e com Novorizontino, Juventude, Vila Nova e **Fortaleza** (venceu o Criciúma no play-off de acesso: 2 x 1 no agregado, [oGol](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278); o Criciúma fica na B e entra na etapa 2).
Os **19 clubes** (todos menos o Santos) foram refeitos **jogador a jogador pela conta do Santos** (#126): mercado + nota + gols e assistências + minutos. Resultado: 608 jogadores, 51 deles novos no elenco; 106 sobem 3 pontos ou mais e 188 caem 3 ou mais (quem não joga cai, quem rende sobe).

- **Athletico-PR e Coritiba** tinham o elenco **original**, de antes da #124 (só 43% e 34% do elenco ainda estava no clube): agora são o plantel real de 03/12/2026, com Arthur Dias e Pedro Morisco (convocados à seleção), Pedro Rocha, Breno Lopes e Josué (líder de assistências) de volta ao jogo.
- **Novorizontino e Vila Nova** (originais, de 2025) também são o plantel real, avaliados pela **Série B** que jogaram.
- **Destaques do Brasileirão sobem**: Samuel Lino (Flamengo) 75 → 78, Kevin Viveros (Athletico, 21G+3A) 68 → 77, Lucas Esquivel 64 → 75, Josué 64 → 74, Kaio (Corinthians) 68 → 72, Igor Formiga (Mirassol) 70 → 75, Juba (Bahia) 74 → 77, Thiago Mendes (Vasco) 73 → 76.
- **Medalhões que não jogam caem**: Alex Santana (Corinthians, 23') 73 → 65, Guido Herrera (Bahia, sem jogo) 73 → 65, De la Cruz (Flamengo, 268') 75 → 68, Wanderson (Cruzeiro, 456') 75 → 68, Igor Rabello (Fluminense, 362') 73 → 66.
- **Sem jogador repetido** entre os 20 clubes da A (teste), **posição do Transfermarkt**, **pelo menos 3 goleiros** por clube, **teto de 80** (o Neymar 84, Bontempo 76 e Rollheiser 75 do Santos ficam como estão).
- **Força**: o XI médio da Série A 2027 vai de 71,34 para 72,43, só porque Athletico-PR, Coritiba, Novorizontino e Vila Nova, que tinham elenco velho, ganham jogadores de verdade; Flamengo (77,1) e Palmeiras (75,2) seguem 1º e 2º; **o Santos (74,5, fixo) sobe de 4º para 3º** porque Cruzeiro (74,9 → 73,9) e Atlético-MG (73,6 → 71,9) perdem medalhões que não jogaram; Vasco (74,0) é o 4º. O Santos real foi 7º: a ordem do topo é a do desempenho de 2026, não a da tabela.

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Plantel (nome, idade, posição, valor de mercado, data de chegada) e jogos, minutos, gols e assistências de cada jogador pelo clube em 2026 | Transfermarkt, `kader` e `leistungsdaten` de cada clube (links na seção 6) |
| Nota média, gols e assistências por competição, titularidade, minutos da liga, lesão | FotMob, página de cada jogador (`fotmob.com/players/<id>`); listas da liga: https://www.fotmob.com/leagues/268/stats/serie-a/players e https://www.fotmob.com/leagues/8814/stats/serie-b/players |
| Datas dos jogos de cada clube (para os minutos possíveis desde a chegada) | oGol, calendários da [Série A 2026](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277) e da [Série B 2026](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278) |
| Escala (valor → overall) | EA SPORTS FC 27, calibrada em 315 jogadores de clubes argentinos (#124) |
| Quem subiu, caiu e o play-off | CBF/ge/oGol, conforme o Arremate; Fortaleza x Criciúma no oGol |

## 3. A conta

É a do Santos (`docs/elencos-br-2026-12.md`, seção 5.2), generalizada. Para cada jogador:

1. **Mercado (base)**: valor do Transfermarkt + idade, na escala da #124.
2. **Nota** do FotMob na liga do clube em 2026 (Série A, ou Série B para Novorizontino, Juventude, Vila Nova e Fortaleza), com 8 jogos ou mais; senão a do ano. **Série A**: `73 + 9 × (nota − 7,00)` (as constantes do Santos); **Série B**: `mediana do overall do grupo + 9 × (nota − mediana da nota do grupo)`, com os grupos goleiro, defensor, volante e meia/atacante da liga. Meias e atacantes com nota acima da mediana usam o maior entre a reta e o **percentil da nota na liga** convertido no overall que a liga dá a esse percentil.
3. **Gols + assistências (só meias e atacantes)**: percentil entre os 111 meias/atacantes da liga com 900' ou mais, de **G+A por 90'** (média do da liga pelo clube e do da temporada inteira) e de **G+A total**, convertido no overall da liga. **Desempenho** = 50% nota + 50% G+A (os demais: a nota).
4. **Peso do desempenho** `(0,65 − 0,15 × pct_valor) × min(1, minutos no clube / 2.000)`: quanto mais caro, mais o mercado pesa.
5. **Participação**: minutos na liga pelo clube ÷ minutos possíveis (jogos do clube na liga **depois da chegada** e **antes de uma lesão longa**); ajuste `−8 × (1 − p/0,5)` abaixo de 50% e até `+2` acima; **quem nunca jogou também cai** (p = 0); a queda diminui até 60% para quem decide gol e até 70% para quem o mercado valoriza; só 21 anos ou mais e base 62 ou mais.
6. **Piso**: meia/atacante com G+A acima do percentil 70 e valor acima do percentil 70 do elenco não fica abaixo do mercado.
7. **Teto 80** para todos menos o Santos; **potencial** dos menores de 24 = o da escala da #124 sobre o overall novo (a E4 ainda desconta 12 na criação do mundo).
8. **Elenco**: os que jogaram em 2026, valem €0,3 mi ou mais ou têm até 20 anos, no máximo 34, com **no mínimo 3 goleiros**; **posição do Transfermarkt**; nome do jogo para quem já estava (sem acento) e do Transfermarkt para quem chegou.
9. Jogador que o FotMob não achou (27 de 608, quase todos da base) fica só com o mercado.

`python ferramentas/elencos_desempenho.py coletar etapa1` (baixa o Transfermarkt, o FotMob e os calendários), `calcular etapa1` e `aplicar <saida.json>` reproduzem o bloco; o Santos não passa por ela.

## 4. Força dos 20 clubes da Série A 2027, antes e depois

Mundo novo, 3 seeds (11, 23, 37), `forcas_de` do XI que a IA escalaria (`auto_escalar`). *Elenco* = média de todos os jogadores; *XI* = média do XI. O Santos não muda (foi a #126).

| Clube | Plantel (TM) | Elenco antes → depois | XI antes → depois | Ataque / defesa depois |
|---|---|---|---|---|
| [Flamengo](https://www.transfermarkt.com.br/flamengo-rio-de-janeiro/kader/verein/614/saison_id/2025) | ver TM | 73.1 → 71.0 | 77.3 (#1) → **77.1 (#1)** (-0.2) | 71.6 / 70.6 |
| [Palmeiras](https://www.transfermarkt.com.br/se-palmeiras-sao-paulo/kader/verein/1023/saison_id/2025) | ver TM | 70.8 → 69.5 | 75.5 (#2) → **75.2 (#2)** (-0.4) | 69.7 / 68.8 |
| Santos | – | 69.2 → 69.2 | 74.6 (#4) → **74.5 (#3)** (-0.1) | 70.6 / 66.7 |
| [Vasco da Gama](https://www.transfermarkt.com.br/vasco-da-gama-rio-de-janeiro/kader/verein/978/saison_id/2025) | ver TM | 69.8 → 67.7 | 73.7 (#5) → **74.0 (#4)** (+0.3) | 67.8 / 68.3 |
| [Cruzeiro](https://www.transfermarkt.com.br/ec-cruzeiro-belo-horizonte/kader/verein/609/saison_id/2025) | ver TM | 70.0 → 68.2 | 74.9 (#3) → **73.9 (#5)** (-1.0) | 68.8 / 67.6 |
| [Fluminense](https://www.transfermarkt.com.br/fluminense-rio-de-janeiro/kader/verein/2462/saison_id/2025) | ver TM | 69.2 → 68.0 | 73.6 (#7) → **73.5 (#6)** (-0.1) | 67.8 / 66.7 |
| [Bahia](https://www.transfermarkt.com.br/esporte-clube-bahia/kader/verein/10010/saison_id/2025) | ver TM | 67.8 → 67.2 | 73.0 (#11) → **73.4 (#7)** (+0.4) | 67.4 / 67.2 |
| [Corinthians](https://www.transfermarkt.com.br/corinthians-sao-paulo/kader/verein/199/saison_id/2025) | ver TM | 69.6 → 67.4 | 73.2 (#8) → **73.1 (#8)** (-0.1) | 67.2 / 66.8 |
| [Sao Paulo](https://www.transfermarkt.com.br/fc-sao-paulo/kader/verein/585/saison_id/2025) | ver TM | 68.7 → 67.4 | 73.1 (#9) → **72.3 (#9)** (-0.8) | 66.6 / 66.4 |
| [Athletico-PR](https://www.transfermarkt.com.br/club-athletico-paranaense/kader/verein/679/saison_id/2025) | ver TM | 61.4 → 66.0 | 66.2 (#17) → **72.3 (#10)** (+6.0) | 66.3 / 64.8 |
| [Atletico-MG](https://www.transfermarkt.com.br/clube-atletico-mineiro/kader/verein/330/saison_id/2025) | ver TM | 68.7 → 68.0 | 73.6 (#6) → **71.9 (#11)** (-1.7) | 66.1 / 65.9 |
| [Vitoria](https://www.transfermarkt.com.br/esporte-clube-vitoria/kader/verein/2125/saison_id/2025) | ver TM | 68.4 → 66.1 | 71.5 (#14) → **71.9 (#12)** (+0.4) | 66.5 / 65.4 |
| [Red Bull Bragantino](https://www.transfermarkt.com.br/red-bull-bragantino/kader/verein/8793/saison_id/2025) | ver TM | 67.9 → 66.5 | 71.7 (#13) → **71.8 (#13)** (+0.1) | 65.0 / 66.4 |
| [Mirassol](https://www.transfermarkt.com.br/mirassol-futebol-clube-sp-/kader/verein/3876/saison_id/2025) | ver TM | 70.0 → 67.7 | 71.7 (#12) → **71.8 (#14)** (+0.0) | 65.0 / 66.2 |
| [Gremio](https://www.transfermarkt.com.br/gremio-porto-alegre/kader/verein/210/saison_id/2025) | ver TM | 67.8 → 66.2 | 73.1 (#10) → **71.5 (#15)** (-1.6) | 64.6 / 65.3 |
| [Juventude](https://www.transfermarkt.com.br/esporte-clube-juventude/kader/verein/10492/saison_id/2025) | ver TM | 67.7 → 65.5 | 70.5 (#15) → **71.2 (#16)** (+0.7) | 64.7 / 65.5 |
| [Coritiba](https://www.transfermarkt.com.br/coritiba-fc/kader/verein/776/saison_id/2025) | ver TM | 58.1 → 65.5 | 63.5 (#18) → **71.2 (#17)** (+7.7) | 66.3 / 64.7 |
| [Novorizontino](https://www.transfermarkt.com.br/gremio-novorizontino-sp-/kader/verein/37474/saison_id/2025) | ver TM | 60.9 → 64.4 | 63.1 (#19) → **69.8 (#18)** (+6.7) | 63.6 / 63.6 |
| [Fortaleza](https://www.transfermarkt.com.br/fortaleza-esporte-clube/kader/verein/10870/saison_id/2025) | ver TM | 67.4 → 65.9 | 70.4 (#16) → **69.3 (#19)** (-1.1) | 62.4 / 64.5 |
| [Vila Nova](https://www.transfermarkt.com.br/vila-nova-futebol-clube-go-/kader/verein/5677/saison_id/2025) | ver TM | 60.3 → 64.9 | 62.6 (#20) → **69.2 (#20)** (+6.5) | 63.2 / 63.5 |
| **Série A 2027 (média)** | | 67.33 → 67.11 | **71.34 → 72.43** | |

## 5. Casos-chave da auditoria (jogo antes → agora)

| Clube | Jogador | Pos | Idade | Antes → **agora** | Mercado (base) | Min na liga / nota | G+A | Por quê |
|---|---|---|---|---|---|---|---|---|
| Flamengo | [Samuel Lino](https://www.fotmob.com/players/1082941/x) | ATA | 26 | 75 → **78** | 75 | 2580' / 7,65 | 23 | nota 7,65 e 23 G+A em 2580' |
| Flamengo | [Pedro](https://www.fotmob.com/players/750067/x) | ATA | 29 | 79 → **80** | 79 | 3029' / 7,44 | 27 | nota 7,44 e 27 G+A em 3029' |
| Flamengo | [Lucas Paqueta](https://www.fotmob.com/players/766435/x) | MEI | 29 | 80 → **77** | 80 | 1674' / 7,38 | 8 | nota 7,38 e 8 G+A em 1674' |
| Flamengo | [De la Cruz](https://www.fotmob.com/players/751198/x) | MEI | 29 | 75 → **68** | 75 | 268' / 6,58 | 0 | 268' na liga (de ~3420' possíveis): cai |
| Cruzeiro | [Matheus Pereira](https://www.fotmob.com/players/522651/x) | MEI | 30 | 80 → **80** | 80 | 2872' / 7,78 | 18 | nota 7,78 e 18 G+A em 2872' |
| Cruzeiro | [Kaio Jorge](https://www.fotmob.com/players/964661/x) | ATA | 24 | 75 → **77** | 75 | 2399' / 7,34 | 19 | nota 7,34 e 19 G+A em 2399' |
| Cruzeiro | [Jonathan Jesus](https://www.fotmob.com/players/1488554/x) | ZAG | 22 | 71 → **74** | 71 | 2131' / 7,25 | 0 | nota 7,25 e 0 G+A em 2131' |
| Cruzeiro | [Keny Arroyo](https://www.fotmob.com/players/1626714/x) | ATA | 20 | 67 → **71** | 67 | 1776' / 7,11 | 11 | nota 7,11 e 11 G+A em 1776' |
| Cruzeiro | [Wanderson](https://www.fotmob.com/players/389202/x) | ATA | 32 | 75 → **68** | 75 | 456' / 6,35 | 2 | 456' na liga (de ~3420' possíveis): cai |
| Corinthians | [Kaio Cesar](https://www.fotmob.com/players/1395944/x) | ATA | 22 | 68 → **72** | 68 | 1658' / 7,39 | 11 | nota 7,39 e 11 G+A em 1658' |
| Corinthians | [Alex Santana](https://www.fotmob.com/players/494241/x) | MEI | 31 | 73 → **65** | 73 | 23' / 6,36 | 0 | 23' na liga (de ~3420' possíveis): cai |
| Corinthians | [Andre](https://www.fotmob.com/players/1804815/x) | MEI | 20 | 68 → **69** | 68 | 1583' / 6,64 | 6 | nota 6,64 e 6 G+A em 1583' |
| Mirassol | [Igor Formiga](https://www.fotmob.com/players/1116482/x) | LAT | 27 | 70 → **75** | 70 | 2807' / 7,41 | 10 | nota 7,41 e 10 G+A em 2807' |
| Bahia | [Luciano Juba](https://www.fotmob.com/players/1174329/x) | LAT | 27 | 74 → **77** | 74 | 2868' / 7,45 | 13 | nota 7,45 e 13 G+A em 2868' |
| Bahia | [Guido Herrera](https://www.fotmob.com/players/322966/x) | GOL | 34 | 73 → **65** | 73 | 0' / 7,04 | 0 | 0' na liga (de ~1890' possíveis): cai |
| Bahia | [Michel Araujo](https://www.fotmob.com/players/902826/x) | ATA | 30 | 75 → **69** | 75 | 482' / 6,41 | 2 | 482' na liga (de ~3420' possíveis): cai |
| Vasco da Gama | [Thiago Mendes](https://www.fotmob.com/players/339032/x) | VOL | 34 | 73 → **76** | 73 | 2781' / 7,34 | 8 | nota 7,34 e 8 G+A em 2781' |
| Vasco da Gama | [Leo Jardim](https://www.fotmob.com/players/577950/x) | GOL | 31 | 77 → **75** | 77 | 3420' / 6,65 | 0 | nota 6,65 e 0 G+A em 3420' |
| Fluminense | [Rene](https://www.fotmob.com/players/319637/x) | LAT | 34 | 71 → **75** | 71 | 2163' / 7,34 | 2 | nota 7,34 e 2 G+A em 2163' |
| Vitoria | [Rene](https://www.fotmob.com/players/1605930/x) | ATA | 23 | 70 → **74** | 70 | 2184' / 6,88 | 16 | nota 6,88 e 16 G+A em 2184' |
| Vitoria | [Tomas Pochettino](https://www.fotmob.com/players/693601/x) | MEI | 30 | 75 → **72** | 75 | 391' / 6,44 | 0 | 391' na liga (de ~1890' possíveis): cai |
| Athletico-PR | [Kevin Viveros](https://www.fotmob.com/players/941671/x) | ATA | 26 | 68 → **77** | 75 | 2811' / 7,24 | 24 | nota 7,24 e 24 G+A em 2811' |
| Athletico-PR | [Lucas Esquivel](https://www.fotmob.com/players/1201038/x) | LAT | 25 | 64 → **75** | 72 | 2282' / 7,35 | 7 | nota 7,35 e 7 G+A em 2282' |
| Athletico-PR | [Arthur Dias](https://www.fotmob.com/players/1681911/x) | ZAG | 19 | – → **69** | 65 | 2709' / 6,98 | 1 | nota 6,98 e 1 G+A em 2709' |
| Coritiba | [Pedro Morisco](https://www.fotmob.com/players/1509085/x) | GOL | 22 | – → **72** | 69 | 1766' / 7,25 | 0 | nota 7,25 e 0 G+A em 1766' |
| Coritiba | [Pedro Rocha](https://www.fotmob.com/players/638652/x) | ATA | 32 | – → **74** | 73 | 2837' / 6,85 | 10 | nota 6,85 e 10 G+A em 2837' |
| Coritiba | [Breno Lopes](https://www.fotmob.com/players/1053847/x) | ATA | 30 | – → **75** | 75 | 2290' / 6,95 | 12 | nota 6,95 e 12 G+A em 2290' |
| Gremio | [Danilo Barbosa](https://www.fotmob.com/players/570432/x) | VOL | 30 | 74 → **71** | 74 | 484' / 6,53 | 0 | 484' na liga (de ~1530' possíveis): cai |
| Sao Paulo | [Victor Sa](https://www.fotmob.com/players/660846/x) | ATA | 32 | 74 → **69** | 74 | 264' / 6,58 | 1 | 264' na liga (de ~1800' possíveis): cai |
| Novorizontino | [Luis Oyama](https://www.fotmob.com/players/933054/x) | VOL | 29 | – → **72** | 70 | 2621' / 7,15 | 7 | nota 7,15 e 7 G+A em 2621' |

## 6. Maiores movimentos por clube

Os 4 maiores aumentos e as 4 maiores quedas de overall (jogo antes → agora) entre quem já estava no jogo, mais quem chegou ao elenco.

### [Athletico-PR](https://www.transfermarkt.com.br/club-athletico-paranaense/kader/verein/679/saison_id/2025) (31 jogadores; 15 novos no elenco; 16 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Joao Cruz | MEI | 20 | 52 → **69** | 1420' | 6,89 | 9 |  |
| Stiven Mendoza | ATA | 34 | 60 → **74** | 3136' | 7,06 | 8 |  |
| Lucas Esquivel | LAT | 25 | 64 → **75** | 2282' | 7,35 | 7 |  |
| Gaston Benavidez | LAT | 31 | 65 → **75** | 2314' | 7,1 | 6 |  |
| Leo | ZAG | 30 | 66 → **64** | 145' | 5,98 | 0 |  |
| Renan | ATA | 23 | 58 → **56** | 0' | – | 0 |  |
| Bruno Zapelli | MEI | 24 | 68 → **67** | 1026' | 6,5 | 2 |  |
| Luiz Gustavo | VOL | 39 | – → **73** | 2471' | 7,03 | 5 | novo |
| Gilberto | LAT | 33 | – → **71** | 1107' | 7,04 | 3 | novo |
| Arthur Dias | ZAG | 19 | – → **69** | 2709' | 6,98 | 1 | novo |

### [Atletico-MG](https://www.transfermarkt.com.br/clube-atletico-mineiro/kader/verein/330/saison_id/2025) (31 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Vitao | ZAG | 18 | 57 → **65** | 956' | 6,93 | 1 |  |
| Pascini | LAT | 18 | 58 → **63** | 822' | 6,84 | 0 |  |
| Ruan Tressoldi | ZAG | 27 | 70 → **73** | 2108' | 6,81 | 2 |  |
| Natanael | LAT | 24 | 70 → **72** | 2280' | 6,96 | 2 |  |
| Dudu | ATA | 34 | 72 → **65** | 528' | 6,47 | 2 |  |
| Gustavo Scarpa | MEI | 32 | 76 → **70** | 552' | 6,42 | 1 |  |
| Alan Franco | MEI | 28 | 72 → **69** | 2048' | 6,65 | 1 |  |
| Cassierra | ATA | 29 | 76 → **73** | 1176' | 6,66 | 5 |  |

### [Bahia](https://www.transfermarkt.com.br/esporte-clube-bahia/kader/verein/10010/saison_id/2025) (32 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Luciano Juba | LAT | 27 | 74 → **77** | 2868' | 7,45 | 13 |  |
| Ronaldo | GOL | 30 | 74 → **77** | 2564' | 7,43 | 0 |  |
| Roman Gomez | LAT | 22 | 65 → **68** | 1394' | 6,99 | 1 |  |
| Leo Vieira | GOL | 36 | 70 → **73** | 773' | 7,16 | 0 |  |
| Guido Herrera | GOL | 34 | 73 → **65** | 0' | 7,04 | 0 |  |
| Michel Araujo | ATA | 30 | 75 → **69** | 482' | 6,41 | 2 |  |
| Marco Moreno | ZAG | 25 | 66 → **61** | 303' | 6,5 | 0 |  |
| Ademir | ATA | 31 | 73 → **69** | 1144' | 6,58 | 2 |  |

### [Corinthians](https://www.transfermarkt.com.br/corinthians-sao-paulo/kader/verein/199/saison_id/2025) (33 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Kaio Cesar | ATA | 22 | 68 → **72** | 1658' | 7,39 | 11 |  |
| Hugo Souza | GOL | 27 | 72 → **74** | 3060' | 7,0 | 0 |  |
| Gustavo Henrique | ZAG | 33 | 72 → **74** | 2970' | 6,96 | 5 |  |
| Matheuzinho | LAT | 26 | 72 → **74** | 2713' | 7,16 | 4 |  |
| Charles | VOL | 30 | 72 → **64** | 303' | 6,33 | 0 |  |
| Alex Santana | MEI | 31 | 73 → **65** | 23' | 6,36 | 0 |  |
| Leo Mana | LAT | 22 | 63 → **55** | 0' | – | 0 |  |
| Pedro Raul | ATA | 30 | 73 → **66** | 445' | 6,37 | 1 |  |

### [Coritiba](https://www.transfermarkt.com.br/coritiba-fc/kader/verein/776/saison_id/2025) (34 jogadores; 21 novos no elenco; 25 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Lucas Ronier | ATA | 22 | 54 → **71** | 1411' | 7,08 | 3 |  |
| Tiago | ZAG | 22 | 56 → **69** | 2530' | 6,69 | 5 |  |
| Jacy Maranhao | ZAG | 29 | 62 → **74** | 2515' | 6,96 | 1 |  |
| Tissi | VOL | 19 | 47 → **58** | 291' | 6,3 | 0 |  |
| Breno Lopes | ATA | 30 | – → **75** | 2290' | 6,95 | 12 | novo |
| Pedro Rocha | ATA | 32 | – → **74** | 2837' | 6,85 | 10 | novo |
| Tinga | LAT | 33 | – → **72** | 1917' | 6,98 | 5 | novo |

### [Cruzeiro](https://www.transfermarkt.com.br/ec-cruzeiro-belo-horizonte/kader/verein/609/saison_id/2025) (32 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Otavio | GOL | 20 | 66 → **71** | 2160' | 7,21 | 0 |  |
| Keny Arroyo | ATA | 20 | 67 → **71** | 1776' | 7,11 | 11 |  |
| Jonathan Jesus | ZAG | 22 | 71 → **74** | 2131' | 7,25 | 0 |  |
| Ze Lucas | VOL | 18 | 61 → **64** | 928' | 6,97 | 2 |  |
| Leo Aragao | GOL | 24 | 66 → **58** | 0' | 7,32 | 0 |  |
| Fabrizio Peralta | MEI | 24 | 66 → **58** | 0' | – | 0 |  |
| Wanderson | ATA | 32 | 75 → **68** | 456' | 6,35 | 2 |  |
| Marquinhos | ATA | 23 | 68 → **61** | 222' | 6,31 | 0 |  |

### [Flamengo](https://www.transfermarkt.com.br/flamengo-rio-de-janeiro/kader/verein/614/saison_id/2025) (27 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Samuel Lino | ATA | 26 | 75 → **78** | 2580' | 7,65 | 23 |  |
| Varela | LAT | 33 | 73 → **76** | 2419' | 7,31 | 8 |  |
| Pedro | ATA | 29 | 79 → **80** | 3029' | 7,44 | 27 |  |
| Jorginho | VOL | 34 | 75 → **76** | 2338' | 7,28 | 8 |  |
| Anthony Valencia | ATA | 23 | 68 → **60** | 38' | 5,93 | 0 |  |
| Dyogo Alves | GOL | 22 | 62 → **54** | 19' | 6,0 | 0 |  |
| De la Cruz | MEI | 29 | 75 → **68** | 268' | 6,58 | 0 |  |
| Andrew | GOL | 25 | 70 → **63** | 90' | 7,05 | 0 |  |

### [Fluminense](https://www.transfermarkt.com.br/fluminense-rio-de-janeiro/kader/verein/2462/saison_id/2025) (35 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Fabio | GOL | 46 | 69 → **73** | 3330' | 6,88 | 0 |  |
| Rene | LAT | 34 | 71 → **75** | 2163' | 7,34 | 2 |  |
| Guga | LAT | 28 | 70 → **73** | 1720' | 7,28 | 3 |  |
| Thiago Silva | ZAG | 42 | 71 → **73** | 830' | 7,41 | 1 |  |
| Jhonny | LAT | 24 | 65 → **57** | 0' | 6,24 | 0 |  |
| Marcelo Pitaluga | GOL | 23 | 63 → **55** | 0' | – | 0 |  |
| Igor Rabello | ZAG | 31 | 73 → **66** | 362' | 6,79 | 1 |  |
| Otavio | VOL | 32 | 73 → **66** | 357' | 6,38 | 0 |  |

### [Fortaleza](https://www.transfermarkt.com.br/fortaleza-esporte-clube/kader/verein/10870/saison_id/2025) (32 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Lucas Gazal | ZAG | 27 | 67 → **70** | 2992' | 6,99 | 2 |  |
| Mailton | LAT | 28 | 71 → **74** | 2707' | 7,51 | 14 |  |
| Kaua Rocha | ZAG | 19 | 57 → **60** | 450' | 6,65 | 0 |  |
| Lucas Sasha | VOL | 36 | 69 → **71** | 2325' | 6,99 | 5 |  |
| Lucas Crispim | MEI | 32 | 71 → **62** | 460' | 6,5 | 0 |  |
| Magrao | GOL | 26 | 64 → **56** | 0' | – | 0 |  |
| Paulo Baya | ATA | 27 | 66 → **59** | 0' | – | 0 |  |
| Gabriel Fuentes | LAT | 29 | 71 → **66** | 0' | – | 0 |  |

### [Gremio](https://www.transfermarkt.com.br/gremio-porto-alegre/kader/verein/210/saison_id/2025) (33 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Wallace | ZAG | 21 | 65 → **70** | 1313' | 7,1 | 3 |  |
| Weverton | GOL | 38 | 71 → **75** | 3150' | 7,2 | 1 |  |
| Pedro Gabriel | LAT | 19 | 60 → **63** | 1153' | 6,33 | 1 |  |
| Gustavo Martins | ZAG | 24 | 70 → **72** | 2136' | 6,91 | 6 |  |
| Marcos Rocha | LAT | 37 | 70 → **62** | 208' | 6,42 | 0 |  |
| Thiago Beltrame | GOL | 23 | 62 → **54** | 75' | 4,64 | 0 |  |
| Braithwaite | ATA | 35 | 72 → **66** | 925' | 6,28 | 2 |  |
| Dodi | VOL | 30 | 71 → **65** | 715' | 6,39 | 0 |  |

### [Juventude](https://www.transfermarkt.com.br/esporte-clube-juventude/kader/verein/10492/saison_id/2025) (33 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Marcos Paulo | ZAG | 23 | 66 → **70** | 2715' | 7,2 | 4 |  |
| Rai | MEI | 24 | 68 → **72** | 2818' | 7,48 | 15 |  |
| Aderlan | LAT | 36 | 69 → **73** | 1791' | 7,5 | 6 |  |
| Jandrei | GOL | 33 | 71 → **73** | 3150' | 7,36 | 0 |  |
| Luan Martins | VOL | 28 | 66 → **58** | 0' | – | 0 |  |
| Alan Ruschel | LAT | 37 | 69 → **61** | 0' | – | 0 |  |
| Emerson Galego | ATA | 27 | 63 → **55** | 0' | – | 0 |  |
| Ruan Carneiro | GOL | 36 | 69 → **61** | 0' | – | 0 |  |

### [Mirassol](https://www.transfermarkt.com.br/mirassol-futebol-clube-sp-/kader/verein/3876/saison_id/2025) (30 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Igor Formiga | LAT | 27 | 70 → **75** | 2807' | 7,41 | 10 |  |
| Walter | GOL | 39 | 69 → **72** | 3015' | 6,9 | 0 |  |
| Reinaldo | LAT | 37 | 71 → **74** | 3035' | 7,04 | 6 |  |
| Alesson | ATA | 27 | 68 → **71** | 2200' | 6,78 | 5 |  |
| Thomazella | GOL | 36 | 69 → **61** | 180' | 5,72 | 0 |  |
| Victor Luis | LAT | 33 | 71 → **64** | 331' | 6,4 | 0 |  |
| Elias | LAT | 27 | 65 → **58** | 104' | 6,14 | 0 |  |
| Daniel Borges | LAT | 33 | 71 → **65** | 457' | 6,64 | 0 |  |

### [Novorizontino](https://www.transfermarkt.com.br/gremio-novorizontino-sp-/kader/verein/37474/saison_id/2025) (33 jogadores; 9 novos no elenco; 4 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Romulo Simao | MEI | 25 | 59 → **73** | 3005' | 7,53 | 22 |  |
| Maykon | LAT | 20 | 53 → **65** | 2004' | 6,87 | 1 |  |
| Robson | ATA | 35 | 63 → **73** | 2744' | 7,37 | 22 |  |
| Patrick | ZAG | 27 | 61 → **70** | 2735' | 7,2 | 2 |  |
| Lucas | GOL | 28 | 62 → **56** | 0' | – | 0 |  |
| Helio | ATA | 26 | 59 → **56** | 172' | 6,28 | 0 |  |
| Diego Mathias | ATA | 27 | 60 → **57** | 141' | 7,06 | 1 |  |
| Alexis Alvarino | ZAG | 25 | 61 → **59** | 0' | – | 0 |  |
| Luis Oyama | VOL | 29 | – → **72** | 2621' | 7,15 | 7 | novo |
| Vinicius Paiva | ATA | 25 | – → **65** | 1296' | 6,7 | 2 | novo |
| Reidiney | ATA | 19 | – → **64** | 1692' | 7,28 | 5 | novo |

### [Palmeiras](https://www.transfermarkt.com.br/se-palmeiras-sao-paulo/kader/verein/1023/saison_id/2025) (27 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Arthur | LAT | 21 | 65 → **69** | 1587' | 6,9 | 0 |  |
| Carlos Miguel | GOL | 28 | 74 → **77** | 3150' | 7,36 | 0 |  |
| Agustin Giay | LAT | 22 | 70 → **73** | 1915' | 7,25 | 4 |  |
| Murilo | ZAG | 29 | 74 → **75** | 2430' | 7,14 | 3 |  |
| Bruno Bertinato | GOL | 28 | 64 → **56** | 0' | 6,87 | 0 |  |
| Jefte | LAT | 22 | 68 → **61** | 242' | 6,63 | 1 |  |
| Marcelo Lomba | GOL | 39 | 69 → **62** | 270' | 6,42 | 0 |  |
| Lucas Evangelista | MEI | 31 | 76 → **70** | 1235' | 6,71 | 3 |  |

### [Red Bull Bragantino](https://www.transfermarkt.com.br/red-bull-bragantino/kader/verein/8793/saison_id/2025) (33 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Ryan Augusto | LAT | 19 | 58 → **64** | 1007' | 7,23 | 0 |  |
| Gustavo Marques | ZAG | 25 | 71 → **75** | 2746' | 7,16 | 1 |  |
| Caue Nascimento | LAT | 19 | 57 → **61** | 269' | 7,05 | 0 |  |
| Lucas Barbosa | ATA | 25 | 72 → **75** | 2974' | 7,22 | 11 |  |
| Marcelinho Braz | MEI | 22 | 63 → **55** | 0' | – | 0 |  |
| Bruninho | MEI | 23 | 66 → **58** | 18' | 6,38 | 0 |  |
| Fabricio | GOL | 26 | 63 → **55** | 0' | – | 0 |  |
| Eduardo Santos | ZAG | 29 | 70 → **63** | 256' | 6,65 | 0 |  |

### [Sao Paulo](https://www.transfermarkt.com.br/fc-sao-paulo/kader/verein/585/saison_id/2025) (35 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Osorio | ZAG | 20 | 59 → **63** | 873' | 6,6 | 1 |  |
| Rafael | GOL | 37 | 70 → **73** | 3150' | 6,94 | 0 |  |
| Arboleda | ZAG | 35 | 71 → **73** | 1892' | 7,11 | 0 |  |
| Pedro Lima | LAT | 20 | 63 → **65** | 935' | 7,03 | 3 |  |
| Young | GOL | 24 | 63 → **55** | 0' | – | 0 |  |
| Cedric Soares | LAT | 35 | 71 → **64** | 263' | 6,47 | 0 |  |
| Aurelio Buta | LAT | 29 | 71 → **64** | 71' | 6,76 | 0 |  |
| Andre Silva | ATA | 29 | 73 → **67** | 467' | 6,01 | 0 |  |

### [Vasco da Gama](https://www.transfermarkt.com.br/vasco-da-gama-rio-de-janeiro/kader/verein/978/saison_id/2025) (35 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Thiago Mendes | VOL | 34 | 73 → **76** | 2781' | 7,34 | 8 |  |
| Alan Saldivia | ZAG | 24 | 67 → **70** | 1601' | 6,98 | 1 |  |
| Santiago Sosa | VOL | 27 | 72 → **75** | 1121' | 7,31 | 1 |  |
| Alan Lescano | MEI | 25 | 71 → **74** | 1004' | 7,5 | 5 |  |
| Daniel Fuzato | GOL | 29 | 70 → **62** | 0' | 7,26 | 0 |  |
| Mateus Carvalho | VOL | 24 | 67 → **59** | 18' | 6,75 | 0 |  |
| Guilherme Estrella | MEI | 21 | 62 → **54** | 0' | 6,59 | 0 |  |
| Riquelme | LAT | 24 | 66 → **58** | 0' | – | 0 |  |

### [Vila Nova](https://www.transfermarkt.com.br/vila-nova-futebol-clube-go-/kader/verein/5677/saison_id/2025) (27 jogadores; 6 novos no elenco; 6 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Joao Pedro Vieira | VOL | 29 | 60 → **73** | 2831' | 7,18 | 9 |  |
| Higor Luiz | LAT | 21 | 54 → **67** | 2615' | 7,11 | 3 |  |
| Dudu | VOL | 25 | 59 → **70** | 2469' | 7,05 | 4 |  |
| Andre Luis | ATA | 29 | 61 → **71** | 1866' | 6,96 | 11 |  |
| Dalberson | GOL | 29 | 61 → **58** | 0' | – | 0 |  |
| Dodo | ATA | 32 | 62 → **61** | 0' | – | 0 |  |
| Enzo | VOL | 23 | 58 → **57** | 188' | 6,53 | 1 |  |
| Willian Formiga | LAT | 31 | – → **65** | 1093' | 6,61 | 1 | novo |
| Bruno Xavier | MEI | 30 | – → **62** | 225' | 6,39 | 1 | novo |
| Lincoln | ATA | 25 | – → **58** | 213' | 6,18 | 0 | novo |

### [Vitoria](https://www.transfermarkt.com.br/esporte-clube-vitoria/kader/verein/2125/saison_id/2025) (35 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Rene | ATA | 23 | 70 → **74** | 2184' | 6,88 | 16 |  |
| Lucas Arcanjo | GOL | 28 | 71 → **74** | 3060' | 7,0 | 1 |  |
| Jamerson | LAT | 28 | 68 → **71** | 1826' | 6,91 | 0 |  |
| Nathan Mendes | LAT | 24 | 67 → **70** | 1063' | 6,78 | 1 |  |
| Osvaldo | ATA | 39 | 69 → **61** | 32' | 6,34 | 0 |  |
| Yuri Sena | GOL | 25 | 62 → **54** | 0' | – | 0 |  |
| Pablo | MEI | 23 | 64 → **56** | 0' | – | 0 |  |
| Dudu Miraima | MEI | 26 | 66 → **58** | 0' | 7,24 | 0 |  |

## 7. Limites e pendências

- **Criciúma** perdeu o play-off e fica na B: entra na etapa 2 (Série B 2027, com Botafogo, Internacional, Remo e Chapecoense).
- **Jogadores repetidos entre clubes**: nos 20 da A não há (teste). Restam 3 cópias velhas em clubes de B que a etapa 2 troca: Leo Mana (Corinthians / Criciúma), Denilson (Mirassol / Cuiabá) e Marco Antonio (Vila Nova / Botafogo-SP). A etapa 2 também remove os embutidos de Avaí e América-MG (rebaixados para a C, que segue gerada).
- **Sem dado no FotMob** (27, quase todos da base; 4 titulares: Edson Carioca/Mirassol, Alexis Alvarino/Novorizontino, Luan Martins/Juventude, Gabriel Fuentes/Fortaleza): ficam no valor de mercado.
- A nota do FotMob não é normalizada por posição (a conta usa a mediana do grupo na B e a reta do Santos na A); os minutos na liga de quem jogou a liga por **dois clubes** em 2026 são estimados pela média de minutos por jogo no clube atual.
- Os clubes promovidos (Novorizontino, Juventude, Vila Nova, Fortaleza) são avaliados contra a **Série B**; por isso os melhores deles ficam em 72-74, abaixo dos titulares de ponta da A.
- O retrato é de dezembro de 2026 e a carreira nova começa em 2027: quem saiu no meio de 2026 não existe (ex.: Santiago Ramos/Bahia, Allan/Palmeiras).
- **Balanceamento**: 2,859 gols por jogo (faixa 2,4 a 2,9), **perto do topo da faixa** (a #126 estava em 2,823): os elencos de Athletico-PR, Coritiba, Novorizontino e Vila Nova, que eram os mais fracos, sobem. Gates de economia E4 e da suíte: no corpo da PR.
