# Elencos dos 4 acessos da Série C para a B 2027 (etapa 3): elenco real do Transfermarkt, overall por minutos e gols

**Data**: 2026-12-04 · **Pedido**: Kauã (a carreira nova começa em 2027; **só carreira nova**) · **Decisão do Maestro**: elenco real (nomes, idades e posições do Transfermarkt) e overall por minutos + gols na curva do fundo da B; **nenhuma nota inventada** · **Código**: bloco `ELENCOS_EMBUTIDOS` de `brasfut.py` (só os 4 clubes abaixo) e `ferramentas/elencos_desempenho.py` (`etapa3`) · **Testes**: `testes/test_elencos_serie_b_2027.py`.

## 1. O que muda

Maringá, Ferroviária, Santa Cruz e Inter de Limeira (os 4 acessos da Série C 2026 para a Série B 2027) estavam **gerados** (a etapa 2, `docs/elencos-serie-b-2027.md`, deixou a conta de lado por falta de dado). Agora têm **elenco real do Transfermarkt** (129 jogadores) com um overall que **não é o da Série A**: sai só dos **minutos e gols da Série C 2026**, na curva dos 4 clubes reais mais fracos da B (Athletic, Ceará, Cuiabá e Náutico).

- **Sem valor de mercado e sem nota, a conta da A não existe**: no Transfermarkt só **2 de 38 (Maringá), 4 de 51 (Ferroviária), 0 de 54 (Santa Cruz), 2 de 39 (Inter de Limeira)** jogadores têm valor de mercado (o mercado é a base de todo overall na A e na B) e o FotMob **não publica nota nem assistência da Série C** (as listas `rating` e `_goals_and_goal_assist` da liga 8971 não existem; na página do jogador, `rating: null` e `assists: "undefined"`). Nenhum número deste documento inventa nota ou valor que a fonte não tem.
- **A premissa, dita claramente**: sem dado de qualidade, os 4 entram **no nível do fundo da B** (curva dos 4 clubes reais de menor XI: Athletic, Ceará, Cuiabá, Náutico). Dentro de cada clube, quem mais jogou e fez gol vale mais; quem não jogou vale menos. O que **não** se sabe é se Maringá, Santa Cruz, Ferroviária e Inter de Limeira são mesmo tão fortes quanto o fundo da B (acesso da C sugere que sim, mas é uma suposição, não um dado).
- **Força**: o XI médio dos 4 vai de **53.2** (gerados) para **68.5** (67.6 a 69.2); a B 2027 inteira passa de 66.43 para **69.48** de XI e de 61.91 para **65.04** de elenco (seção 5).
- **Os 40 clubes do bloco** (20 da A + 20 da B) agora têm elenco real; a Série C, a D e os demais clubes seguem gerados e nivelados pelo motor, como antes.

## 2. Fontes (todas públicas)

| Dado | Fonte |
|---|---|
| Plantel (nome, idade, posição, valor de mercado) e `tm_id` de cada jogador | Transfermarkt, `kader` da temporada 2026 de cada clube: [Maringá](https://www.transfermarkt.com.br/maringa-futebol-clube-pr-/kader/verein/33003/saison_id/2026/plus/1) · [Ferroviária](https://www.transfermarkt.com.br/associacao-ferroviaria-de-esportes-sp-/kader/verein/15882/saison_id/2026/plus/1) · [Santa Cruz](https://www.transfermarkt.com.br/santa-cruz-futebol-clube-pe-/kader/verein/1785/saison_id/2026/plus/1) · [Inter de Limeira](https://www.transfermarkt.com.br/aa-internacional-limeira/kader/verein/308/saison_id/2026/plus/1) (coletado em 04/12/2026; conferido de novo ao vivo no mesmo dia: 0 diferenças nos 4 plantéis) |
| Minutos, jogos e gols de cada jogador **na Série C 2026 pelo clube** | FotMob, listas da liga: [minutos](https://data.fotmob.com/stats/8971/season/1000000324/mins_played.json) e [gols](https://data.fotmob.com/stats/8971/season/1000000324/goals.json), cruzadas com a página de cada jogador (`fotmob.com/players/<id>`) pela **data de nascimento** |
| Curva do fundo da B | a conta da etapa 2 (`docs/elencos-serie-b-2027.md`), os overalls dos 4 clubes reais de menor XI |
| Quem subiu da C | `docs/mundo-2027.md` (CBF, 24/10/2026; ABC do ABC, 14/11/2026) |

## 3. A conta (`calcular_c` em `ferramentas/elencos_desempenho.py`)

1. **Curva**: os overalls por grupo (goleiro, defensor, volante, meia/atacante) dos 4 clubes reais de menor média do XI na etapa 2 (Athletic, Ceará, Cuiabá, Náutico).
2. **Quem entra** (mesma regra da A/B): quem jogou minutos na Série C 2026, tem valor de mercado de € 0,3 mi ou mais ou tem até 20 anos; até 34 jogadores, e **pelo menos 3 goleiros** (o motor não completa goleiro).
3. **Pontuação** de cada jogador, **por grupo, nos 4 clubes juntos**: *participação* = minutos na Série C ÷ maior minutagem do clube (percentil com meio-empate, para quem não jogou não ficar todo no topo); só meias e atacantes somam **gols por 90 minutos**, encolhidos para a média quando jogaram pouco (`minutos ÷ 1.500`), com peso 50/50 com a participação. Não há nota, assistência nem valor.
4. **Overall** = o overall que a curva do fundo da B dá àquele percentil, no mesmo grupo (teto 80, os 4 ficam entre 55 e 73). **Potencial** pela escala da #124 (`pot_de`); sem valor de mercado, só os mais jovens ganham potencial acima do overall.

`python ferramentas/elencos_desempenho.py coletar etapa3`, `calcular etapa3 <saida.json>` e `aplicar <saida.json>` reproduzem o bloco.

## 4. O que foi preciso corrigir nos dados

1. **Minutos do Transfermarkt não servem**: o `leistungsdaten` soma todas as competições do clube. Maringá e Santa Cruz jogaram **30% e 41% mais minutos** que a Série C (Copa do Brasil, estadual, Copa do Nordeste), Ferroviária e Inter de Limeira 0,94: o Rokenedy (Santa Cruz) tem 990' no Transfermarkt e **90' na Série C**; o Ronald Camarão (Maringá), 34 jogos e 10 gols no ano e **23 jogos e 7 gols na Série C**. A conta usa só a lista da Série C do FotMob. O FotMob traz o nome abreviado ("Júnior" para Dênis Júnior): o casamento é por **data de nascimento** + nome contido, e quando as duas fontes discordam na data (Yan Silva: 19/11/1996 contra 19/02/1996) vale o nome inteiro igual, sem outro candidato.
2. **Idade desatualizada no `kader` da C**: em 72 dos 182 jogadores dos 4 clubes a idade do Transfermarkt está 1 ano abaixo da de hoje (nos 1.419 jogadores dos outros 36 clubes a idade confere 100% com 04/12/2026). A idade passa a ser calculada pela **data de nascimento em 04/12/2026** (`RETRATO`).
3. **Jogador em dois clubes**: o `kader` da C também lista quem o Transfermarkt já põe em outro clube. Saíram do elenco da C (`JA_SAIRAM`, com o motivo no código): **Tony Batista** (goleiro, Athletic desde 15/07/2026), **Rhuan** (Ferroviária desde 26/03/2026, perfil 371992; ficou na Ferroviária), **Heitor Roca** (Criciúma) e **Alemão** (Náutico). O teste "sem jogador repetido entre a A e a B" agora cobre os 4 clubes; os **homônimos verdadeiros** (Marquinhos do Cruzeiro, TM 668268, e do Santa Cruz, TM 1084075, nascimentos diferentes) estão registrados.

## 5. Força dos 20 clubes da B 2027, antes e depois

Mundo novo, 3 seeds (11, 23, 37), XI que a IA escalaria (`auto_escalar`), como na etapa 2. *Antes* = elenco gerado (main). Os 16 clubes reais não mudam (XI de cada um idêntico à etapa 2).

| Clube | Plantel (TM) | Elenco antes → depois | XI antes → depois | Ataque / defesa depois |
|---|---|---|---|---|
| [Inter de Limeira](https://www.transfermarkt.com.br/aa-internacional-limeira/kader/verein/308/saison_id/2026/plus/1) | 39 no TM, 28 no jogo | 48.1 → 64.9 | 51.9 (#19) → **69.2 (#12)** (+17.2) | 64.0 / 62.9 |
| [Maringá](https://www.transfermarkt.com.br/maringa-futebol-clube-pr-/kader/verein/33003/saison_id/2026/plus/1) | 38 no TM, 32 no jogo | 51.4 → 64.4 | 55.5 (#18) → **68.8 (#13)** (+13.3) | 63.2 / 62.8 |
| [Ferroviária](https://www.transfermarkt.com.br/associacao-ferroviaria-de-esportes-sp-/kader/verein/15882/saison_id/2026/plus/1) | 51 no TM, 35 no jogo | 51.6 → 63.9 | 56.3 (#17) → **68.2 (#17)** (+12.0) | 62.6 / 62.6 |
| [Santa Cruz](https://www.transfermarkt.com.br/santa-cruz-futebol-clube-pe-/kader/verein/1785/saison_id/2026/plus/1) | 54 no TM, 34 no jogo | 44.0 → 64.6 | 49.2 (#20) → **67.6 (#20)** (+18.5) | 61.0 / 62.7 |
| **Série B 2027 (média)** | | 61.91 → **65.04** | 66.43 → **69.48** | |

Os 4 ficam entre o 12º e o 20º XI da B (do menor para o maior XI dos 16 reais: Athletic 68,0, Ceará 68,2, Náutico 68,5).

## 6. Os elencos

Os 8 maiores overalls de cada clube. *Min* e *gols* são da Série C 2026 pelo clube (FotMob); *P* é o percentil no grupo, nos 4 clubes juntos.

### [Inter de Limeira](https://www.transfermarkt.com.br/aa-internacional-limeira/kader/verein/308/saison_id/2026/plus/1) (28 jogadores; 3 goleiros; 0 sem minutos na Série C)

| Jogador | Pos | Idade | Overall | Min | Jogos | Gols | P |
|---|---|---|---|---|---|---|---|
| Lucas Santos | ZAG | 33 | **72** | 2050' | 23 | 0 | 0.99 |
| Miguel Bianconi | ATA | 34 | **72** | 2040' | 24 | 10 | 0.99 |
| Yan Silva | LAT | 30 | **71** | 1990' | 23 | 2 | 0.96 |
| Fabricio Dias | VOL | 22 | **71** | 1853' | 24 | 0 | 0.92 |
| Getulio | ATA | 29 | **71** | 1377' | 23 | 6 | 0.96 |
| Lucas Buchecha | VOL | 26 | **70** | 1407' | 21 | 2 | 0.76 |
| Romarinho | MEI | 32 | **69** | 1424' | 23 | 4 | 0.87 |
| Vitor Leque | ATA | 25 | **68** | 1692' | 24 | 2 | 0.84 |

### [Maringá](https://www.transfermarkt.com.br/maringa-futebol-clube-pr-/kader/verein/33003/saison_id/2026/plus/1) (32 jogadores; 3 goleiros; 4 sem minutos na Série C)

| Jogador | Pos | Idade | Overall | Min | Jogos | Gols | P |
|---|---|---|---|---|---|---|---|
| Ronald Camarao | ATA | 26 | **72** | 1785' | 23 | 7 | 0.97 |
| Lucas Bonifacio | VOL | 25 | **71** | 1801' | 25 | 2 | 0.87 |
| Edison Negueba | ATA | 26 | **70** | 2227' | 27 | 4 | 0.92 |
| Neto | GOL | 31 | **70** | 2160' | 24 | 0 | 0.88 |
| Jonathan | ZAG | 23 | **70** | 2023' | 25 | 0 | 0.88 |
| Caique Calito | ATA | 26 | **70** | 1932' | 27 | 6 | 0.94 |
| Paulinho | VOL | 28 | **70** | 1754' | 23 | 1 | 0.82 |
| Wendel Lomar | ZAG | 30 | **68** | 1636' | 19 | 0 | 0.81 |

### [Ferroviária](https://www.transfermarkt.com.br/associacao-ferroviaria-de-esportes-sp-/kader/verein/15882/saison_id/2026/plus/1) (35 jogadores; 3 goleiros; 1 sem minutos na Série C)

| Jogador | Pos | Idade | Overall | Min | Jogos | Gols | P |
|---|---|---|---|---|---|---|---|
| Denis Junior | GOL | 28 | **72** | 2340' | 26 | 0 | 0.96 |
| Vitor Barreto | ATA | 26 | **70** | 1564' | 21 | 6 | 0.92 |
| Ze Vitor | ZAG | 24 | **69** | 2035' | 23 | 1 | 0.86 |
| Eduardo Oliveira | LAT | 19 | **69** | 1858' | 22 | 0 | 0.83 |
| Maranhao | ATA | 30 | **69** | 1320' | 19 | 5 | 0.86 |
| Albano | MEI | 29 | **68** | 1839' | 22 | 1 | 0.75 |
| Alencar | MEI | 24 | **68** | 1754' | 24 | 1 | 0.75 |
| Denilson | ATA | 28 | **68** | 948' | 16 | 7 | 0.82 |

### [Santa Cruz](https://www.transfermarkt.com.br/santa-cruz-futebol-clube-pe-/kader/verein/1785/saison_id/2026/plus/1) (34 jogadores; 3 goleiros; 0 sem minutos na Série C)

| Jogador | Pos | Idade | Overall | Min | Jogos | Gols | P |
|---|---|---|---|---|---|---|---|
| Pedro Favela | VOL | 27 | **73** | 1915' | 23 | 3 | 0.97 |
| Eurico | ZAG | 32 | **71** | 1796' | 21 | 2 | 0.94 |
| William Alves | ZAG | 39 | **70** | 1753' | 20 | 0 | 0.91 |
| Thiago Coelho | GOL | 31 | **70** | 1440' | 16 | 0 | 0.79 |
| Ronald | ATA | 29 | **69** | 1666' | 22 | 2 | 0.89 |
| Everaldo | ATA | 32 | **68** | 1422' | 21 | 1 | 0.75 |
| Matheus Vinicius | ZAG | 27 | **68** | 1274' | 15 | 3 | 0.78 |
| Renato | ATA | 36 | **68** | 1217' | 19 | 3 | 0.81 |

## 7. Limites e pendências

- **A força dos 4 é uma suposição, não um dado.** Sem valor de mercado e sem nota, o que a conta mede é *quem é melhor dentro do clube* (minutos e gols); o *nível* do clube vem da premissa "fundo da B". Se a Série C 2026 tiver clubes claramente melhores ou piores que isso, o jogo não sabe. Quem quiser outro nível muda uma linha (`fundo` em `calcular_c`: quantos clubes da curva e quais).
- **O plantel é o da temporada 2026 da Série C, não o de 2027.** Os contratos da C acabam em novembro/dezembro e o Transfermarkt cobre mal a divisão: de **68 perfis conferidos ao vivo** (04/12/2026), **9 mostram o jogador em outro clube** (Wendel Lomar "Capivariano desde 01/12/2025", Gabriel Souza "Cianorte desde 01/04/2024", Rafinha, Serginho, Denilson, Fernandinho, Fabrício Dias "Guarani desde 06/01/2026", Ignacio Neira, Gabriel Affonso), mas **7 desses 9 têm minutos na Série C 2026 pelo clube** (o Wendel Lomar jogou 1.636' pelo Maringá; o Fabrício Dias, 1.853' pelo Inter de Limeira): o perfil está desatualizado ou é empréstimo, não saída. Ficam. Saiu só o **Ignacio Neira** (Albion desde 06/08/2026, 13' na Série C); o **Gabriel Affonso** (goleiro, 0' em 2026, São José no perfil) fica porque sem ele o Maringá teria 2 goleiros e o motor não completa goleiro. Os outros perfis (62 de ~130) e os reforços de 2027 ficam fora: o Transfermarkt devolveu 403 depois de ~65 pedidos seguidos e o lote final foi interrompido (memória baixa na máquina), então **não verifiquei os 12 jogadores com menos de 100' que sobraram**; só afetam o fim do banco.
- **Quem só jogou outras competições pelo clube** (Quirino, Santa Cruz, 1.267' no Transfermarkt e nenhum minuto na Série C; 20 casos nos 4 clubes) fica de fora do elenco, salvo valor de mercado de € 0,3 mi ou 20 anos ou menos.
- **Só gols, sem assistência**: o FotMob não tem assistência da Série C, então meias e atacantes são medidos por gols por 90' (Transfermarkt traz assistências, mas de todas as competições). Armadores sem gol ficam abaixo de onde ficariam na A.
- **Folha/receita na abertura**: com o nível do fundo da B, os 4 clubes (reputação 26 a 38, as menores receitas da B) abrem com **folha/receita de 0,85 a 1,05** (a dos outros 16 clubes reais é 0,52, mediana), e a **mediana da B sobe de 0,47 (etapa 2) para 0,64** no primeiro ano (a regra de salário da IA mira 0,50 na B). Cai para 0,41 em 2028 (a IA corta folha e contratos vencem), **nenhum clube da B termina o ano no vermelho** e o caixa do clube do jogador fica positivo nos 12 anos. É a consequência de pôr overall de B em clube de receita de C; está medido, não corrigido. **Decisão do Maestro (04/12/2026): manter** (consequência do nível escolhido, nenhum clube no vermelho, volta a ~0,42–0,46 em 2028).
- **Conferência por amostra contra as fontes** (04/12/2026): 19 jogadores (16 sorteados com seed fixa + Ronald Camarão, Miguel Bianconi, Vitor Barreto, Pedro Favela), data de nascimento, jogos e gols da Série C 2026 ao vivo na página do FotMob de cada jogador contra o que a conta usou: **19 de 19 batem**. Perfil do Transfermarkt ao vivo dos 16 titulares de maior overall (4 por clube): idade e nascimento batem 16 de 16; 15 estão no clube e o Fabrício Dias aparece no Guarani (acima). Os 4 `kader` foram baixados de novo ao vivo: 0 diferenças.
- **A tela do jogo bate com a conta**: carreira nova em Maringá, Ferroviária, Santa Cruz e Inter de Limeira numa cópia isolada (nada toca o save): a tela do elenco tem os mesmos jogadores, posições, idades e overalls da conta nos 4 clubes (Maringá 32 de 32, Ferroviária 35 de 35, Santa Cruz 34 de 34, Inter de Limeira 28 de 28; nome, posição, idade e overall).

- **Gates** (primeira medição, no bloco final, **antes** da correção de uma linha do plantão `demissao_zap` descrita abaixo; a repetição na main atual está no último item desta seção): *Balanceamento* (3 seeds × 45 semanas, 14.297 jogos): **2,843 gols por jogo** (faixa 2,4 a 2,9; etapa 2: 2,840), casa 43,5%, empate 27,4%, fora 29,0%. *Economia longa da E4* (seed 77, 12 anos, a mesma carreira na main e neste branch): overall médio de A / B / C / D de 2027 ao fim, main **+5,0 / +6,1 / +2,9 / +3,5**, branch **+4,5 / −1,0 / +4,2 / +3,4**: a B abre em **65,0** (main 58,6) e **deixa de derivar** (fecha em 64,0, a main fecha em 64,7); A, C e D não mudam de elenco e variam 0,5 a 1,3 entre as rodadas (ruído de uma seed só: o mundo sorteado consome outra quantidade de números aleatórios). Folha/receita ao fim, A 0,29 → 0,31, B 0,41 → 0,41, C 0,35 → 0,37, D 0,37 → 0,38; B abre 2027 em 0,64 (acima, ver o item de folha/receita) e cai para 0,42 em 2028; caixa do clube do jogador positivo nos 12 anos; único clube no vermelho em toda a rodada: um da Bolívia em 2039 (fora do escopo). A alta da Série A passa da meta de +4 da E4, como já passava na main e na etapa 2; esta etapa não mexe na A.
- **Correção de motor que a etapa tornou visível** (`ev_demissao_zap`, plantão "Troca de estilo por mensagem"): o plantão trocava `c["estilo"]` de um clube da IA sem aplicar o estilo, então tática e plano ficavam os do estilo velho até o save ser reaberto (`garantir_estilos` corrigia na carga) e o mundo reaberto não era o que foi salvo. O `test_ida_e_volta.TestIdaEVoltaCaos` falhou com os elencos novos (o sorteio passou a acertar o Santos na semana 16, 22 semanas de caos, seed 2612) e passa sem eles na main; agora o plantão chama `aplicar_estilo(c)` e há teste próprio em `test_caos.py` (falha sem a correção, passa com ela). Suíte completa (681 testes) rodada antes da correção: 1 falha, esta; depois da correção rodei `test_ida_e_volta` (7 testes), `test_caos.TestCaosSagasENovosLote1` e `test_elencos_serie_b_2027`: verdes. O CI roda a suíte inteira.
- **Gates repetidos na main com a correção** (main 125f10c, 04/12/2026, uma rodada de cada vez e sem outro processo rodando): *Balanceamento* (3 seeds × 45 semanas, 14.295 jogos): **2,842 gols por jogo** (faixa 2,4 a 2,9), casa 42,5%, empate 28,4%, fora 29,1%. *Economia longa da E4* (seed 77, 12 anos): overall médio de A / B / C / D de 2027 ao fim **+4,6 / +0,1 / +3,3 / +3,8**; a B abre em 65,0 e fecha em 65,2; folha/receita da B 0,64 (2027) → 0,46 (2028) → 0,44 (fim); nenhum clube no vermelho em nenhuma liga; caixa do clube do jogador positivo nos 12 anos. **Sem regressão** em relação à primeira medição (A varia 0,1 a 0,5 entre rodadas: ruído de uma seed só); a alta da A (+4,6) segue acima da meta de +4 da E4, pré-existente e no backlog.
