# Elencos da Série B 2027 (etapa 2): 16 clubes com elenco real de dezembro de 2026, pela conta do desempenho

> **Atualização (etapa 3, mesmo dia)**: os 4 acessos da Série C (Maringá, Ferroviária, Santa Cruz, Inter de Limeira), que esta etapa deixou gerados, passaram a ter elenco real do Transfermarkt com overall por minutos e gols da Série C: [`docs/elencos-acessos-serie-c-2027.md`](elencos-acessos-serie-c-2027.md). As seções 1, 4 e 7 abaixo descrevem o estado ao fim da etapa 2.

**Data**: 2026-12-04 · **Pedido**: Kauã (a carreira nova começa em 2027, pós-acesso; **só carreira nova**, o save atual não muda) · **Código**: bloco `ELENCOS_EMBUTIDOS` de `brasfut.py` (só os 16 clubes abaixo; os 20 da Série A não mudam) e `ferramentas/elencos_desempenho.py` (`etapa2`) · **Testes**: `testes/test_elencos_serie_b_2027.py`.

## 1. O que muda

A Série B 2027 é: os 4 rebaixados da A (Botafogo, Internacional, Remo, Chapecoense) + os 12 que ficaram (Ceará, Sport, Atlético-GO, Botafogo-SP, CRB, Criciúma, Cuiabá, Goiás, Náutico, Operário-PR, São Bernardo, Athletic) + os 4 acessos da C (Maringá, Ferroviária, Santa Cruz, Inter de Limeira). **16 dos 20 clubes** foram refeitos **jogador a jogador pela mesma conta da Série A** (#127): mercado + nota + gols e assistências + minutos. Resultado: 486 jogadores, 100 deles novos no elenco; 150 sobem 3 pontos ou mais e 54 caem 3 ou mais (quem não joga cai, quem rende sobe).

- **Sem jogador repetido entre a A e a B** (teste, e conferência por id do Transfermarkt: nenhum jogador aparece em dois clubes das duas séries). As 3 cópias velhas que a etapa 1 deixou (Leo Mana, Denilson, Marco Antonio) saíram junto com o elenco antigo, e as outras 2 repetições que havia só dentro da B (Klaus, Maguinho) também. Existem **homônimos de verdade**, pessoas diferentes: Vitão (zagueiro, 26 anos) do Flamengo (nasc. 02/02/2000, TM 428783) e do Cuiabá (17/09/2000, TM 982039); o teste registra esse caso verificado e rejeita qualquer outro.
- **Os 4 rebaixados** foram avaliados pela **Série A que jogaram** (reta do Santos: `73 + 9 × (nota − 7,00)`), do mesmo jeito que os 4 promovidos da etapa 1 foram avaliados pela B. Por isso Botafogo e Internacional abrem entre os maiores elencos da B.
- **Náutico e São Bernardo não tinham elenco real** (eram gerados): agora são o plantel de 04/12/2026, avaliados pela Série B. **Remo, Chapecoense, Athletic, Operário-PR, Cuiabá, Botafogo-SP, Atlético-GO e CRB** tinham elenco antigo (só 12 a 23 dos jogadores atuais ainda estavam nele).
- **Os 20 da Série A não mudam** (o bloco dos 20 é idêntico ao da main). **Avaí e América-MG** (rebaixados para a C) **saem do bloco** e voltam a ser gerados, como a C inteira (promessa da etapa 1).
- **Teto de 80** para todos (nenhum jogador da B passa de 76), **posição do Transfermarkt** e pelo menos 3 goleiros por clube (o Ceará precisou de um complemento: seção 3).
- **Força**: o XI médio dos 16 clubes reais da B vai de 64,3 para 69,7 e o dos 20 da B de 62,11 para 66,43 (seção 4). **Ao fim desta etapa os 4 acessos da C seguiam gerados, 11,7 pontos de XI abaixo do último clube real** (seção 7); a etapa 3 fechou esse buraco (XI de 67,6 a 69,2).

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Plantel (nome, idade, posição, valor de mercado, data de chegada) e jogos, minutos, gols e assistências de cada jogador pelo clube em 2026 | Transfermarkt, `kader` e `leistungsdaten` de cada clube (links na seção 6), coletados em 04/12/2026 |
| Nota média, gols e assistências por competição, titularidade, minutos da liga, lesão | FotMob, página de cada jogador (`fotmob.com/players/<id>`); listas da liga: https://www.fotmob.com/leagues/268/stats/serie-a/players e https://www.fotmob.com/leagues/8814/stats/serie-b/players |
| Datas dos jogos de cada clube (para os minutos possíveis desde a chegada) | oGol, calendários da [Série A 2026](https://www.ogol.com.br/edicao/brasileirao-serie-a-2026/210277) e da [Série B 2026](https://www.ogol.com.br/edicao/brasileirao-serie-b-2026/210278) |
| Escala (valor → overall) | EA SPORTS FC 27, calibrada em 315 jogadores de clubes argentinos (#124) |
| Quem subiu, caiu e a composição da B 2027 | `docs/mundo-2027.md` (CBF, 24/10/2026; ABC do ABC, 14/11/2026) |
| Os 2 goleiros do Ceará fora do `kader` | FotMob ([Matheus Nogueira](https://www.fotmob.com/players/1200386/x), [Caíque França](https://www.fotmob.com/players/657989/x)) e perfis do Transfermarkt ([636741](https://www.transfermarkt.com.br/matheus-nogueira/profil/spieler/636741), [408850](https://www.transfermarkt.com.br/caique-franca/profil/spieler/408850)) |

## 3. A conta

É a da Série A (`docs/elencos-serie-a-2027.md`, seção 3), sem mudar fórmula nem constante: mercado + nota (reta do Santos na A; mediana do grupo na B) + G+A (só meias e atacantes) + participação (minutos ÷ minutos possíveis desde a chegada) + piso, peso `(0,65 − 0,15 × pct_valor) × min(1, minutos/2.000)`, teto 80, potencial pela escala da #124. O que mudou foi a **entrada** da conta, porque ao reproduzir a coleta apareceram problemas na ferramenta da etapa 1:

1. **O coletor commitado não gerava `chegou`, `contrato_ate`, `gols` e `assist`**, que a conta lê (data de chegada para os minutos possíveis; G+A da temporada inteira). O cache da etapa 1 tinha os campos, mas só 4 dos 16 arquivos de cache da etapa 2 os tinham: os outros 12 foram coletados pelo código commitado. Rodar a conta assim teria **zerado o G+A total e contado os minutos possíveis desde janeiro para quem chegou no meio do ano**, ou seja, não seria a conta da A. O coletor (`atualizar_elencos_br.py`) agora traz os quatro campos; reproduzido contra os 4 arquivos completos, as **estatísticas batem 100%** (0 diferenças) e o plantel só difere onde o cache antigo errou: jogador sem data de chegada ficava com o **fim do contrato** no campo `chegou` (Benjamin e Yago Noal, do Internacional).
2. **Titulares sem casamento no FotMob** (o elenco atual do site já não lista quem saiu, o Transfermarkt ainda sim): 38 de 486 jogadores sem dado na primeira passada, 14 deles titulares (Vagner, do Operário-PR, 3.883'). Agora, quem não casa pelo elenco é procurado na **lista da liga pelo clube** e só vale com a **data de nascimento igual** à do Transfermarkt. Sobram 17 sem dado (4 titulares: Huguinho/Botafogo, Berto/Operario-PR, Jhan Torres/Operario-PR, Max/Athletic), no mesmo patamar da A (27 e 4); ficam só com o mercado.
3. **Ceará com 1 goleiro**: o `kader` do Transfermarkt lista só Richard Costa; o FotMob lista 3 (Matheus Nogueira e Caíque França jogaram a Série B pelo Ceará em 2026; no Transfermarkt os perfis ainda estão em Paysandu e Guarani). O motor **não** completa goleiro ao abrir o mundo (o teste do mundo novo mostrou o Ceará com 1). Os dois entram como complemento explícito (`COMPLEMENTOS`, datas de nascimento iguais nas duas fontes), com a mesma conta; o valor do Matheus (€ 0,2 mi) é o do perfil do Transfermarkt e o Caíque não tem valor lá.
4. `aplicar` agora cria clubes que ainda não estavam no bloco (Náutico, São Bernardo) e aceita `retirar` (Avaí e América-MG).

`python ferramentas/elencos_desempenho.py coletar etapa2`, `calcular etapa2` e `aplicar <saida.json> Avai,America-MG` reproduzem o bloco.

## 4. Força dos 20 clubes da Série B 2027, antes e depois

Mundo novo, 3 seeds (11, 23, 37), `forcas_de` do XI que a IA escalaria (`auto_escalar`), como na etapa 1. *Elenco* = média de todos os jogadores; *XI* = média do XI. Os 4 acessos da C são gerados antes e depois nesta etapa (a variação deles é só o sorteio; a etapa 3 muda isso).

| Clube | Plantel (TM) | Elenco antes → depois | XI antes → depois | Ataque / defesa depois |
|---|---|---|---|---|
| [Internacional](https://www.transfermarkt.com.br/sc-internacional-porto-alegre/kader/verein/6600/saison_id/2025) | ver TM | 68.6 → 67.6 | 72.8 (#2) → **71.8 (#1)** (-1.1) | 66.4 / 65.1 |
| [Remo](https://www.transfermarkt.com.br/clube-do-remo-pa-/kader/verein/10997/saison_id/2025) | ver TM | 57.7 → 66.2 | 60.6 (#13) → **71.3 (#2)** (+10.7) | 65.4 / 65.4 |
| [Botafogo](https://www.transfermarkt.com.br/botafogo-rio-de-janeiro/kader/verein/537/saison_id/2025) | ver TM | 68.0 → 66.6 | 73.5 (#1) → **71.1 (#3)** (-2.5) | 65.9 / 64.7 |
| [Criciuma](https://www.transfermarkt.com.br/criciuma-esporte-clube/kader/verein/7178/saison_id/2025) | ver TM | 62.1 → 65.9 | 64.3 (#6) → **70.5 (#4)** (+6.2) | 63.9 / 65.3 |
| [Sport](https://www.transfermarkt.com.br/sport-club-do-recife/kader/verein/8718/saison_id/2025) | ver TM | 66.5 → 65.6 | 69.7 (#4) → **70.2 (#5)** (+0.4) | 64.7 / 64.2 |
| [Botafogo-SP](https://www.transfermarkt.com.br/botafogo-futebol-clube-sp-/kader/verein/9030/saison_id/2025) | ver TM | 59.1 → 64.1 | 61.2 (#12) → **70.1 (#6)** (+8.8) | 64.4 / 64.1 |
| [Atletico-GO](https://www.transfermarkt.com.br/atletico-clube-goianiense/kader/verein/15172/saison_id/2025) | ver TM | 62.5 → 65.9 | 64.2 (#7) → **70.0 (#7)** (+5.8) | 64.0 / 64.1 |
| [Chapecoense](https://www.transfermarkt.com.br/chapecoense/kader/verein/17776/saison_id/2025) | ver TM | 58.8 → 65.1 | 62.0 (#10) → **69.9 (#8)** (+7.9) | 64.6 / 63.3 |
| [Sao Bernardo](https://www.transfermarkt.com.br/sao-bernardo-futebol-clube-sp-/kader/verein/16439/saison_id/2025) | ver TM | 52.5 → 64.5 | 56.8 (#16) → **69.8 (#9)** (+13.0) | 63.2 / 64.2 |
| [Goias](https://www.transfermarkt.com.br/goias-ec/kader/verein/3197/saison_id/2025) | ver TM | 63.0 → 65.2 | 65.9 (#5) → **69.6 (#10)** (+3.7) | 63.6 / 63.7 |
| [Operario-PR](https://www.transfermarkt.com.br/operario-ferroviario-ec-pr-/kader/verein/27214/saison_id/2025) | ver TM | 59.8 → 64.5 | 61.7 (#11) → **69.5 (#11)** (+7.8) | 64.5 / 63.4 |
| [Cuiaba](https://www.transfermarkt.com.br/cuiaba-ec-mt-/kader/verein/28022/saison_id/2025) | ver TM | 61.6 → 64.2 | 64.1 (#8) → **68.7 (#12)** (+4.7) | 62.2 / 63.4 |
| [CRB](https://www.transfermarkt.com.br/clube-de-regatas-brasil-al-/kader/verein/11449/saison_id/2025) | ver TM | 60.9 → 64.3 | 63.2 (#9) → **68.7 (#13)** (+5.5) | 64.6 / 62.3 |
| [Nautico](https://www.transfermarkt.com.br/clube-nautico-capibaribe/kader/verein/2646/saison_id/2025) | ver TM | 55.5 → 64.5 | 59.6 (#15) → **68.5 (#14)** (+8.9) | 62.9 / 62.7 |
| [Ceara](https://www.transfermarkt.com.br/ceara-sporting-club/kader/verein/2029/saison_id/2025) | ver TM | 66.2 → 64.9 | 69.9 (#3) → **68.2 (#15)** (-1.7) | 62.1 / 62.8 |
| [Athletic](https://www.transfermarkt.com.br/athletic-club-mg-/kader/verein/64918/saison_id/2025) | ver TM | 57.7 → 64.0 | 59.8 (#14) → **68.0 (#16)** (+8.2) | 61.1 / 61.3 |
| Ferroviaria | gerado | 51.6 → 51.6 | 56.3 (#17) → **56.3 (#17)** (+0.0) | 52.1 / 51.4 |
| Maringa | gerado | 51.4 → 51.4 | 55.5 (#18) → **55.5 (#18)** (+0.0) | 50.9 / 50.7 |
| Inter de Limeira | gerado | 48.1 → 48.1 | 51.9 (#19) → **51.9 (#19)** (+0.0) | 47.8 / 47.7 |
| Santa Cruz | gerado | 44.0 → 44.0 | 49.2 (#20) → **49.2 (#20)** (+0.0) | 45.3 / 45.0 |
| **Série B 2027 (média)** | | 58,78 → 61,91 | **62,11 → 66,43** | |
| Série A 2027 (média; elencos idênticos) | | 67,11 → 67,11 | 72,44 → 72,46 | |

O XI de alguns clubes da A oscila 0,1 a 0,6 entre as duas medições mesmo com o elenco idêntico (média do elenco igual até a 3ª casa): o mundo sorteado consome outra quantidade de números aleatórios e a escalação automática lê condição e forma.

## 5. Casos-chave da auditoria (jogo antes → agora)

| Clube | Jogador | Pos | Idade | Antes → **agora** | Mercado (base) | Min na liga / nota | G+A | Por quê |
|---|---|---|---|---|---|---|---|---|
| Botafogo | [Gabriel Justino](https://www.fotmob.com/players/1793991/x) | ZAG | 20 | 61 → **66** | 61 | 1137' / 6,57 | 1 | nota 6,57 e 1 G+A em 1137' |
| Botafogo | [Kauan Lindes](https://www.fotmob.com/players/1732667/x) | MEI | 23 | 65 → **57** | 65 | 0' / 6,59 | 0 | 0' na liga (de ~3420' possíveis): cai |
| Internacional | [Bruno Gomes](https://www.fotmob.com/players/1090263/x) | LAT | 25 | 71 → **74** | 71 | 2979' / 7,22 | 1 | nota 7,22 e 1 G+A em 2979' |
| Internacional | [Calebe](https://www.fotmob.com/players/1174300/x) | MEI | 26 | 67 → **60** | 67 | 130' / 6,41 | 0 | 130' na liga (de ~1710' possíveis): cai |
| Remo | [Ze Ricardo](https://www.fotmob.com/players/951710/x) | VOL | 27 | 55 → **68** | 65 | 2034' / 6,65 | 2 | nota 6,65 e 2 G+A em 2034' |
| Chapecoense | [Tulio Eduardo](https://www.fotmob.com/players/1946070/x) | ATA | 22 | 52 → **67** | 65 | 1292' / 6,53 | 4 | nota 6,53 e 4 G+A em 1292' |
| Chapecoense | [Rafael Santos](https://www.fotmob.com/players/171985/x) | GOL | 37 | 64 → **60** | 69 | 360' / 5,79 | 0 | 360' na liga (de ~3420' possíveis): cai |
| Ceara | [Melk](https://www.fotmob.com/players/1905640/x) | MEI | 20 | 62 → **67** | 62 | 2495' / 7,06 | 14 | nota 7,06 e 14 G+A em 2495' |
| Ceara | [Lucas Mugni](https://www.fotmob.com/players/201788/x) | MEI | 34 | 70 → **65** | 70 | 453' / 6,65 | 1 | 453' na liga (de ~2070' possíveis): cai |
| Sport | [Augusto Pucci](https://www.fotmob.com/players/1904116/x) | LAT | 19 | 58 → **63** | 58 | 1355' / 6,67 | 4 | nota 6,67 e 4 G+A em 1355' |
| Sport | [Adriano](https://www.fotmob.com/players/1174291/x) | GOL | 23 | 62 → **54** | 62 | 0' / – | 0 | 0' na liga (de ~3420' possíveis): cai |
| Atletico-GO | [Junior Barreto](https://www.fotmob.com/players/1350567/x) | ZAG | 28 | 62 → **71** | 67 | 2860' / 7,24 | 0 | nota 7,24 e 0 G+A em 2860' |
| Atletico-GO | [Leo Tocantins](https://www.fotmob.com/players/1460513/x) | ATA | 27 | 63 → **57** | 63 | 335' / 6,36 | 0 | 335' na liga (de ~3330' possíveis): cai |
| Botafogo-SP | [Everton Morelli](https://www.fotmob.com/players/879585/x) | MEI | 29 | 60 → **73** | 71 | 2937' / 7,15 | 14 | nota 7,15 e 14 G+A em 2937' |
| Botafogo-SP | [Guilherme Mariano](https://www.fotmob.com/players/1662452/x) | ZAG | 26 | 60 → **57** | 64 | 213' / 6,67 | 0 | 213' na liga (de ~3420' possíveis): cai |
| CRB | [Dada](https://www.fotmob.com/players/1134034/x) | ATA | 29 | 60 → **73** | 70 | 3068' / 7,48 | 12 | nota 7,48 e 12 G+A em 3068' |
| CRB | [Matheus Albino](https://www.fotmob.com/players/1204392/x) | GOL | 31 | 65 → **61** | 70 | 694' / 6,40 | 0 | 694' na liga (de ~3420' possíveis): cai |
| Criciuma | [Cesar](https://www.fotmob.com/players/450293/x) | ZAG | 33 | 61 → **73** | 71 | 2672' / 7,37 | 4 | nota 7,37 e 4 G+A em 2672' |
| Cuiaba | [Kauan](https://www.fotmob.com/players/1640062/x) | ATA | 20 | 54 → **64** | 60 | 2016' / 6,62 | 9 | nota 6,62 e 9 G+A em 2016' |
| Goias | [Kadu](https://www.fotmob.com/players/1727130/x) | ATA | 24 | 60 → **71** | 66 | 1997' / 7,17 | 12 | nota 7,17 e 12 G+A em 1997' |
| Goias | [Wellington Rato](https://www.fotmob.com/players/1193658/x) | ATA | 34 | 70 → **64** | 71 | 332' / 6,37 | 0 | 332' na liga (de ~3420' possíveis): cai |
| Nautico | [Vinicius](https://www.fotmob.com/players/202104/x) | ATA | 33 | – → **72** | 70 | 2343' / 7,33 | 12 | nota 7,33 e 12 G+A em 2343' |
| Operario-PR | [Gabriel Boschilia](https://www.fotmob.com/players/535938/x) | MEI | 30 | 64 → **75** | 74 | 2474' / 7,64 | 17 | nota 7,64 e 17 G+A em 2474' |
| Operario-PR | [Diego](https://www.fotmob.com/players/1173560/x) | GOL | 26 | 58 → **54** | 62 | 0' / – | 0 | 0' na liga (de ~3420' possíveis): cai |
| Sao Bernardo | [Rodrigo Ferreira](https://www.fotmob.com/players/1189948/x) | LAT | 31 | – → **72** | 71 | 2816' / 7,13 | 7 | nota 7,13 e 7 G+A em 2816' |
| Athletic | [Lucas Belezi](https://www.fotmob.com/players/1276550/x) | ZAG | 23 | 59 → **70** | 67 | 3057' / 6,96 | 3 | nota 6,96 e 3 G+A em 3057' |

## 6. Maiores movimentos por clube

Os 4 maiores aumentos e as 4 maiores quedas de overall (jogo antes → agora) entre quem já estava no jogo, mais quem chegou ao elenco. Náutico e São Bernardo não tinham elenco real: lista os 6 maiores overalls.

### [Athletic](https://www.transfermarkt.com.br/athletic-club-mg-/kader/verein/64918/saison_id/2025) (26 jogadores; 4 novos no elenco; 7 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Felipe Negrucci | VOL | 22 | 55 → **66** | 891' | 6,69 | 1 |  |
| Diogo Batista | LAT | 23 | 56 → **67** | 2109' | 6,89 | 4 |  |
| Lucas Belezi | ZAG | 23 | 59 → **70** | 3057' | 6,96 | 3 |  |
| Ronaldo Tavares | ATA | 29 | 60 → **70** | 445' | 7,19 | 5 |  |
| Gustavinho | MEI | 25 | 58 → **57** | 162' | 6,6 | 0 |  |
| Kauan Rodrigues | MEI | 21 | – → **68** | 2957' | 7 | 9 | novo |
| Tony Batista | GOL | 34 | – → **62** | 166' | 6,24 | 0 | novo |
| Caua | ATA | 22 | – → **61** | 0' | 6,13 | 0 | novo |

### [Atletico-GO](https://www.transfermarkt.com.br/atletico-clube-goianiense/kader/verein/15172/saison_id/2025) (27 jogadores; 9 novos no elenco; 8 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Junior Barreto | ZAG | 28 | 62 → **71** | 2860' | 7,24 | 0 |  |
| Adriano Martins | ZAG | 29 | 63 → **72** | 2752' | 7,19 | 2 |  |
| Gustavo Coutinho | ATA | 27 | 64 → **71** | 2574' | 6,97 | 15 |  |
| Warley | LAT | 27 | 62 → **67** | 1110' | 7,28 | 4 |  |
| Leo Tocantins | ATA | 27 | 63 → **57** | 335' | 6,36 | 0 |  |
| Vladimir | GOL | 37 | 66 → **60** | 90' | 5,17 | 0 |  |
| Paulo Henrique | GOL | 32 | 64 → **60** | 90' | 6,35 | 0 |  |
| Geovane | VOL | 37 | 63 → **61** | 0' | – | 0 |  |
| Paulo Vitor | GOL | 38 | – → **72** | 3420' | 7,34 | 0 | novo |
| Joao Pedro | ATA | 30 | – → **72** | 487' | 6,59 | 4 | novo |
| Guilherme Lopes | LAT | 24 | – → **70** | 3181' | 7,11 | 5 | novo |

### [Botafogo](https://www.transfermarkt.com.br/botafogo-rio-de-janeiro/kader/verein/537/saison_id/2025) (34 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Gabriel Justino | ZAG | 20 | 61 → **66** | 1137' | 6,57 | 1 |  |
| Kauan Toledo | ATA | 20 | 60 → **63** | 612' | 6,43 | 2 |  |
| Ferraresi | ZAG | 28 | 72 → **75** | 2476' | 7,06 | 1 |  |
| Montoro | ATA | 19 | 65 → **68** | 2032' | 6,93 | 6 |  |
| Kauan Lindes | MEI | 23 | 65 → **57** | 0' | 6,59 | 0 |  |
| Kaio Pantaleao | ZAG | 31 | 74 → **67** | 213' | 6,47 | 0 |  |
| Domingos Andrade | VOL | 23 | 67 → **60** | 169' | 6,26 | 0 |  |
| Allan | VOL | 35 | 73 → **67** | 791' | 6,46 | 0 |  |

### [Botafogo-SP](https://www.transfermarkt.com.br/botafogo-futebol-clube-sp-/kader/verein/9030/saison_id/2025) (30 jogadores; 7 novos no elenco; 5 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Everton Morelli | MEI | 29 | 60 → **73** | 2937' | 7,15 | 14 |  |
| Patrick Brey | LAT | 29 | 61 → **73** | 2846' | 7,48 | 11 |  |
| Gabriel Inocencio | LAT | 32 | 60 → **71** | 2189' | 7,03 | 2 |  |
| Vilar | ZAG | 26 | 59 → **70** | 3315' | 7,11 | 3 |  |
| Guilherme Mariano | ZAG | 26 | 60 → **57** | 213' | 6,67 | 0 |  |
| Jordan | GOL | 28 | 62 → **60** | 630' | 6,47 | 0 |  |
| Carlao | ZAG | 25 | 59 → **57** | 339' | 6,73 | 0 |  |
| Brenno Klippel | GOL | 23 | 56 → **54** | 0' | – | 0 |  |
| Victor Souza | GOL | 34 | – → **69** | 2790' | 6,84 | 0 | novo |
| Kelvin | ATA | 29 | – → **67** | 1594' | 6,57 | 3 | novo |
| Wesley Santos | ATA | 26 | – → **63** | 1050' | 6,74 | 4 | novo |

### [CRB](https://www.transfermarkt.com.br/clube-de-regatas-brasil-al-/kader/verein/11449/saison_id/2025) (27 jogadores; 4 novos no elenco; 4 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Dada | ATA | 29 | 60 → **73** | 3068' | 7,48 | 12 |  |
| Lyncon | ZAG | 21 | 55 → **66** | 1772' | 7,26 | 2 |  |
| Danielzinho | MEI | 30 | 64 → **73** | 2515' | 7,15 | 12 |  |
| Hereda | LAT | 28 | 63 → **70** | 2022' | 7,19 | 6 |  |
| Matheus Albino | GOL | 31 | 65 → **61** | 694' | 6,4 | 0 |  |
| Estevao Barreto | MEI | 24 | 59 → **56** | 64' | 6,41 | 0 |  |
| Fabio | GOL | 24 | 57 → **54** | 0' | – | 0 |  |
| Guilherme Pato | ATA | 25 | 60 → **58** | 229' | 6,32 | 1 |  |
| Thiaguinho | ATA | 25 | – → **70** | 2076' | 7,35 | 8 | novo |
| Fabio Alemao | ZAG | 30 | – → **68** | 1507' | 6,76 | 0 | novo |
| Leo Campos | LAT | 34 | – → **61** | 123' | 6,77 | 1 | novo |

### [Ceara](https://www.transfermarkt.com.br/ceara-sporting-club/kader/verein/2029/saison_id/2025) (32 jogadores; 2 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Joao Gabriel | VOL | 20 | 60 → **65** | 2494' | 6,94 | 4 |  |
| Melk | MEI | 20 | 62 → **67** | 2495' | 7,06 | 14 |  |
| Gabriel Rocha | ZAG | 20 | 58 → **61** | 885' | 6,86 | 2 |  |
| Enzo Lodovico | LAT | 20 | 59 → **62** | 1289' | 6,69 | 4 |  |
| Lucas Mugni | MEI | 34 | 70 → **65** | 453' | 6,65 | 1 |  |
| Giovanni Pavani | MEI | 30 | 71 → **66** | 323' | 6,7 | 1 |  |
| Thalisson | ZAG | 24 | 65 → **60** | 94' | 6,57 | 0 |  |
| Rafael Ramos | LAT | 31 | 71 → **67** | 1051' | 6,92 | 2 |  |
| Matheus Nogueira | GOL | 29 | – → **61** | 135' | 7,04 | 0 | novo |
| Caique Franca | GOL | 31 | – → **61** | 90' | 7,12 | 0 | novo |

### [Chapecoense](https://www.transfermarkt.com.br/chapecoense/kader/verein/17776/saison_id/2025) (34 jogadores; 15 novos no elenco; 13 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Tulio Eduardo | ATA | 22 | 52 → **67** | 1292' | 6,53 | 4 |  |
| Giovanni Augusto | MEI | 37 | 60 → **72** | 1793' | 7,05 | 10 |  |
| Marcinho | ATA | 31 | 60 → **72** | 1976' | 6,7 | 7 |  |
| Yago Felipe | MEI | 31 | 62 → **73** | 968' | 6,85 | 1 |  |
| Rafael Santos | GOL | 37 | 64 → **60** | 360' | 5,79 | 0 |  |
| Rafael Thyere | ZAG | 33 | 63 → **62** | 309' | 6,25 | 0 |  |
| Bruno Matias | MEI | 27 | 62 → **61** | 590' | 6,34 | 0 |  |
| Mailson | ATA | 23 | 57 → **56** | 0' | – | 0 |  |
| Camilo | VOL | 27 | – → **72** | 2659' | 7,06 | 1 | novo |
| Anderson | GOL | 28 | – → **69** | 1710' | 6,71 | 0 | novo |
| Mauricio Garcez | ATA | 29 | – → **68** | 1083' | 6,76 | 3 | novo |

### [Criciuma](https://www.transfermarkt.com.br/criciuma-esporte-clube/kader/verein/7178/saison_id/2025) (30 jogadores; 7 novos no elenco; 4 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Cesar | ZAG | 33 | 61 → **73** | 2672' | 7,37 | 4 |  |
| Marcelo Hermes | LAT | 31 | 64 → **74** | 3399' | 7,16 | 7 |  |
| Ronald | VOL | 29 | 62 → **71** | 1374' | 7,04 | 1 |  |
| Airton | GOL | 32 | 62 → **71** | 2790' | 7,13 | 0 |  |
| Joao Carlos | ATA | 25 | 61 → **59** | 175' | 6,39 | 0 |  |
| Alisson | GOL | 31 | 67 → **66** | 180' | 7,12 | 0 |  |
| Guilherme Lobo | MEI | 27 | – → **67** | 2258' | 6,99 | 2 | novo |
| Yuri Tanque | ATA | 28 | – → **63** | 432' | 6,35 | 2 | novo |
| Pedro Santos | GOL | 21 | – → **62** | 630' | 7,62 | 0 | novo |

### [Cuiaba](https://www.transfermarkt.com.br/cuiaba-ec-mt-/kader/verein/28022/saison_id/2025) (32 jogadores; 20 novos no elenco; 12 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Kauan | ATA | 20 | 54 → **64** | 2016' | 6,62 | 9 |  |
| Calebe | VOL | 23 | 62 → **70** | 2851' | 7,07 | 3 |  |
| Eliel | ATA | 23 | 57 → **64** | 760' | 6,28 | 4 |  |
| Igor | LAT | 28 | 63 → **69** | 1507' | 6,83 | 1 |  |
| Eric | LAT | 26 | 62 → **61** | 793' | 6,8 | 1 |  |
| Raul | VOL | 30 | – → **73** | 3240' | 7,07 | 0 | novo |
| Pedro Henrique | ATA | 30 | – → **71** | 598' | 6,43 | 1 | novo |
| Jean Dias | ATA | 36 | – → **69** | 1394' | 6,81 | 4 | novo |

### [Goias](https://www.transfermarkt.com.br/goias-ec/kader/verein/3197/saison_id/2025) (29 jogadores; 6 novos no elenco; 4 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Kadu | ATA | 24 | 60 → **71** | 1997' | 7,17 | 12 |  |
| Machado | VOL | 30 | 65 → **74** | 2554' | 6,93 | 0 |  |
| Guilherme Baldoria | VOL | 21 | 56 → **63** | 665' | 6,65 | 0 |  |
| Silva | LAT | 32 | 63 → **70** | 1790' | 6,91 | 4 |  |
| Wellington Rato | ATA | 34 | 70 → **64** | 332' | 6,37 | 0 |  |
| Brayann | MEI | 29 | 63 → **60** | 178' | 6,54 | 0 |  |
| Ezequiel | GOL | 23 | 58 → **55** | 0' | – | 0 |  |
| Pedrinho | ATA | 22 | 60 → **58** | 315' | 6,17 | 0 |  |
| Rodrigo Soares | LAT | 33 | – → **69** | 1695' | 6,59 | 3 | novo |
| Luisao | ZAG | 23 | – → **66** | 1432' | 6,76 | 0 | novo |
| Lucas Rodrigues | VOL | 19 | – → **66** | 1492' | 6,96 | 2 | novo |

### [Internacional](https://www.transfermarkt.com.br/sc-internacional-porto-alegre/kader/verein/6600/saison_id/2025) (30 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Alerrandro | ATA | 26 | 68 → **71** | 1599' | 6,78 | 11 |  |
| Matheus Bahia | LAT | 27 | 68 → **71** | 1788' | 6,99 | 5 |  |
| Vitinho | ATA | 27 | 70 → **73** | 2829' | 6,95 | 9 |  |
| Bruno Gomes | LAT | 25 | 71 → **74** | 2979' | 7,22 | 1 |  |
| Antonio Sanabria | ATA | 30 | 74 → **67** | 102' | 5,97 | 0 |  |
| Calebe | MEI | 26 | 67 → **60** | 130' | 6,41 | 0 |  |
| Paulinho Paula | MEI | 29 | 71 → **65** | 1180' | 6,49 | 0 |  |
| Ronaldo | VOL | 30 | 74 → **68** | 893' | 6,6 | 2 |  |

### [Nautico](https://www.transfermarkt.com.br/clube-nautico-capibaribe/kader/verein/2646/saison_id/2025) (33 jogadores; elenco novo, antes gerado)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Vinicius | ATA | 33 | **72** | 2343' | 7,33 | 12 |  |
| Jean Carlos | MEI | 34 | **72** | 1532' | 7,31 | 7 |  |
| Igor Fernandes | LAT | 34 | **71** | 2853' | 7 | 2 |  |
| Wenderson | VOL | 28 | **71** | 2941' | 7,22 | 2 |  |
| Muriel | GOL | 39 | **70** | 3060' | 6,95 | 0 |  |
| Leo Oliveira | VOL | 30 | **70** | 1130' | 7,17 | 1 |  |

### [Operario-PR](https://www.transfermarkt.com.br/operario-ferroviario-ec-pr-/kader/verein/27214/saison_id/2025) (32 jogadores; 11 novos no elenco; 6 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Gabriel Boschilia | MEI | 30 | 64 → **75** | 2474' | 7,64 | 17 |  |
| Joseph | ZAG | 31 | 61 → **71** | 1408' | 6,94 | 1 |  |
| Gabriel Feliciano | LAT | 25 | 59 → **69** | 2048' | 7,19 | 5 |  |
| Trindade | VOL | 30 | 60 → **70** | 2236' | 6,74 | 1 |  |
| Diego | GOL | 26 | 58 → **54** | 0' | – | 0 |  |
| Andre Dantas | ZAG | 27 | 59 → **57** | 195' | 6,48 | 0 |  |
| Pablo | ATA | 34 | – → **70** | 1787' | 6,92 | 8 | novo |
| Berto | ATA | 30 | – → **65** | 0' | – | 0 | novo |
| Angel Torres | ATA | 26 | – → **65** | 530' | 7,11 | 3 | novo |

### [Remo](https://www.transfermarkt.com.br/clube-do-remo-pa-/kader/verein/10997/saison_id/2025) (30 jogadores; 15 novos no elenco; 20 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Ze Ricardo | VOL | 27 | 55 → **68** | 2034' | 6,65 | 2 |  |
| Ze Welison | VOL | 31 | 60 → **72** | 2272' | 6,68 | 1 |  |
| Marcelo Rangel | GOL | 38 | 62 → **73** | 3240' | 6,86 | 0 |  |
| Ze Ivaldo | ZAG | 29 | 61 → **71** | 1185' | 6,71 | 0 |  |
| Catarozzi | MEI | 26 | 58 → **57** | 22' | 5,81 | 0 |  |
| Marlon | LAT | 32 | – → **72** | 1153' | 6,77 | 0 | novo |
| Tchamba | ZAG | 28 | – → **71** | 2156' | 6,7 | 1 | novo |
| Jaja | ATA | 28 | – → **71** | 1949' | 6,71 | 11 | novo |

### [Sao Bernardo](https://www.transfermarkt.com.br/sao-bernardo-futebol-clube-sp-/kader/verein/16439/saison_id/2025) (33 jogadores; elenco novo, antes gerado)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Rodrigo Ferreira | LAT | 31 | **72** | 2816' | 7,13 | 7 |  |
| Romisson | VOL | 30 | **72** | 2088' | 7,01 | 5 |  |
| Alex Alves | GOL | 40 | **71** | 3195' | 7,07 | 0 |  |
| Para | LAT | 31 | **70** | 2558' | 6,93 | 4 |  |
| Augusto | ZAG | 29 | **70** | 2343' | 7,06 | 0 |  |
| Jemerson | ZAG | 34 | **70** | 2472' | 6,79 | 2 |  |

### [Sport](https://www.transfermarkt.com.br/sport-club-do-recife/kader/verein/8718/saison_id/2025) (27 jogadores; 0 novos no elenco; 0 saíram)

| Jogador | Pos | Idade | Overall | Min na liga | Nota | G+A | |
|---|---|---|---|---|---|---|---|
| Augusto Pucci | LAT | 19 | 58 → **63** | 1355' | 6,67 | 4 |  |
| Thiago Couto | GOL | 27 | 66 → **70** | 3420' | 7,08 | 0 |  |
| Chrystian Barletta | ATA | 25 | 69 → **72** | 2790' | 7,45 | 18 |  |
| Marcelo Ajul | ZAG | 24 | 66 → **68** | 1892' | 7,04 | 1 |  |
| Adriano | GOL | 23 | 62 → **54** | 0' | – | 0 |  |
| Marlon | ATA | 29 | 69 → **63** | 753' | 6,52 | 3 |  |
| Fabio Matheus | MEI | 23 | 65 → **59** | 376' | 7 | 1 |  |
| Dudu Teodora | ATA | 27 | 66 → **61** | 218' | 6,19 | 0 |  |

## 7. Limites e pendências

- **Os 4 acessos da Série C ficaram gerados nesta etapa e foram resolvidos na etapa 3** ([`docs/elencos-acessos-serie-c-2027.md`](elencos-acessos-serie-c-2027.md)). Não havia base para a conta da A: no Transfermarkt **só 2 de 38, 4 de 51, 0 de 54 e 2 de 39 jogadores têm valor de mercado** e o FotMob **não tem nota nem assistência da Série C 2026**. Com o elenco gerado eles abriam com XI de 49,2 a 56,3, **11,7 pontos abaixo do último clube real da B** (Athletic, 68,0). Decisão do Maestro: elenco real (nome, idade e posição do Transfermarkt) e overall só por minutos e gols, na curva do fundo da B, sem inventar nota.
- **Ceará**: o complemento dos 2 goleiros vem do FotMob (o `kader` do Transfermarkt só tem o Richard Costa). Se o Transfermarkt atualizar, o complemento some sozinho (`COMPLEMENTOS` só entra quando o `tm_id` ainda não está no plantel).
- **Sem dado no FotMob**: 17 jogadores, 4 titulares (Huguinho/Botafogo, Berto e Jhan Torres/Operário-PR, Max/Athletic): ficam no valor de mercado.
- **O retrato é de 04/12/2026**: 130 dos 486 jogadores têm contrato até 31/12/2026 (84 deles titulares); entram porque ainda estão no clube, como na A.
- A nota do FotMob não é normalizada por posição (a conta usa a reta do Santos na A e a mediana do grupo na B), e os minutos na liga de quem jogou a liga por **dois clubes** em 2026 são estimados pela média de minutos por jogo no clube atual.
- **A tela do jogo bate com a conta**: abri carreira em Operário-PR, Botafogo e Ceará numa cópia isolada (nada toca o save) e a tela do elenco tem os mesmos jogadores, posições, idades e overalls da conta, com uma exceção que não é dado: o motor soma +1 ao Melk (Ceará, 20 anos, 67 → 68) em `comecar_no_clube` (Copinha de janeiro).
- **Conferência por amostra contra as fontes** (04/12/2026): 20 jogadores (16 sorteados com seed fixa + Boschilia, Dada, Danilo, Sanabria), nota, G+A e data de nascimento ao vivo no FotMob e valor e nascimento no perfil do Transfermarkt: **20 de 20 batem** (a única diferença é a nota ao vivo do Sanabria, 6,04 contra 5,97 usados, que não pesa: ele jogou 5 jogos e a conta usa a nota do ano abaixo de 8 jogos; o perfil do Boschilia no Transfermarkt devolveu 403 e o valor dele foi conferido só no `kader`).
- **Gates**: *Balanceamento* (3 seeds × 45 semanas, 14.301 jogos): **2,840 gols por jogo** (faixa 2,4 a 2,9; a etapa 1 estava em 2,859), casa 43,8%, empate 27,7%, fora 28,5%. *Economia longa da E4* (seed 77, 12 anos, a mesma carreira na main e neste branch): overall médio de A / B / C / D ao fim, main **+4,9 / +6,2 / +2,9 / +3,5**, branch **+4,9 / +0,6 / +2,7 / +4,1** (a B passa a abrir mais alta e deixa de derivar; a D, que não mudou, varia 0,6 entre as duas rodadas: ruído de uma seed só); folha/receita ao fim, A 0,29 → 0,32, B 0,41 → 0,34, C 0,35 → 0,36, D 0,37 → 0,38; a B abre 2027 em 0,47 (main 0,22; o teto da regra é 0,50) e cai para 0,29 a 0,35 em 2 anos; caixa do clube do jogador positivo nos 12 anos. **A alta da Série A (+4,9) passa da meta de +4 da E4, mas é idêntica na main**: esta etapa não mexe na A.
