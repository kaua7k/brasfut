# Onda G — Simular e Partida em tela — ata da rodada

**Data**: 2026-12-02
**Pedido**: Kauã, com o print da janela *Simular* (Avançar o calendário):
**G1** Simular mais interativo e com visualização mais detalhada (hoje é uma lista seca de placares);
**G2** o mesmo para o "jogo a jogo";
**G3** partida 2D "mais tela cheia, como se fosse uma aba do jogo, não um PIP em cima de tudo".
**Base**: ata da partida 2D (`docs/three-amigos/2026-12-01-partida-2d.md`) e do redesign FIFA 17
(`docs/three-amigos/2026-11-30-redesign-fifa17.md`).
**Participantes**: negócio, produto, engenharia (leu o código) e qualidade, numa rodada enxuta (uma
leitura só, sem subagentes). **Esta ata é só texto: nenhuma tela foi codada.** Nada começa antes
das respostas da seção 10.

## 1. Leitura do pedido

- **O "PIP" do print** (o quadrinho de vídeo no canto esquerdo) é um vídeo de transmissão aberto
  fora do jogo, por cima da janela do navegador; não é uma tela do BRASFUT. Lemos como
  **referência de tamanho e de presença**: o jogo ao vivo de hoje é um **modal de até 980 px**
  (`JogoAoVivo.tsx:169-170`, `campo2d.css:35-40`) por cima da tela de trás, e o Kauã quer a partida como
  **uma tela do jogo**, grande, em vez de uma janelinha.
- **G1**: o Simular guarda cada semana só como uma linha `V Santos 2 x 1 Mirassol`
  (`DialogoAvanco.tsx:264-303`), e só no fim mostra o cartão do **último** jogo
  (`DialogoAvanco.tsx:307`).
- **G2** tem duas leituras possíveis (pergunta 1): o ritmo **"Jogo a jogo"** do Simular, ou o jogo
  **ao vivo** ("Jogar"). A proposta cobre as duas sem refazer nada: a mesma tela da G3 serve aos dois.

## 2. O que já existe (conferido no código)

| Fato | Onde |
|---|---|
| Cada semana do Simular já devolve **as partidas do meu clube completas** (`dto.partida`): gols com autor e assistência, cartões, trocas, lesões, posse, chutes, no gol, melhor em campo, notas, público e renda, e as **chances** da 2D | `api/rotas.py:540-546`, `api/dto.py:683-740` |
| O front **joga fora** quase tudo isso: guarda só as 5 últimas (`.slice(-5)`) e só as mostra depois que o laço termina | `DialogoAvanco.tsx:134,307` |
| O relato da semana (`RelatoSemana`) é só placar, resultado, competição, decisão de mata-mata e avisos (proposta, lesão) | `api/avanco.py:114-150` |
| O motor guarda o **placar de todas as partidas de cada rodada** da liga e do estadual (`liga["resultados"]`, `est["resultados"]`) e a tela Competições já monta isso em `rodadas` | `brasfut.py:5347`, `4201`; `api/competicoes.py:205-237` |
| Posição na tabela existe **só para a liga** (`posicao_na_liga` devolve 0 fora de `G["ligas"]`); o estadual e a Copa do Nordeste têm grupos e mata-mata, sem posição única | `brasfut.py:3699,3726` |
| O jogo ao vivo só existe para **o meu clube**; o motor não guarda detalhe de jogo de outro clube | `brasfut.py:10852-10856` |
| O "Ver lance a lance" (`AoVivo.tsx`) repete a partida pronta, mas **não tem o campo 2D**; só o `JogoAoVivo` tem | `AoVivo.tsx`, `JogoAoVivo.tsx:236-246` |
| `AoVivo` e `JogoAoVivo` **duplicam** relógio, velocidades, controles e lista de lances (285 + 315 linhas) | `AoVivo.tsx:27-31`, `JogoAoVivo.tsx:40-45` |
| `JogoAoVivo` está no **pacote de entrada**; o Simular e o `Campo2D` já são `lazy` | `App.tsx:21`, `JogoAoVivo.tsx:24` |
| Os atalhos (Espaço, Q/E) se calam sob `.fundo-modal, [aria-modal], [role=dialog]`; uma "tela" que não for modal tem que manter esse marcador | `atalhos.ts:27` |
| Dado que **não existe**: jogadores em campo, posse por minuto, xG por chance, qualquer detalhe de jogo de outro clube | ata da 2D, seções 2 e 7 |

## 3. Visões

### 3.1 Negócio

- É o **momento de maior atenção** do jogo: o Kauã passa a maior parte do tempo no Simular e na
  partida. Hoje as duas telas parecem planilha; o ganho é de percepção, não de regra.
- **Zero risco de equilíbrio**: nenhuma mudança de motor, sorteio ou balanceamento. Se uma PR
  tocar regra, ela sai da onda.
- O limite é a honestidade da ata da 2D: **só dado real**. Tela maior não pode virar campo
  inventado nem estatística fabricada.

### 3.2 Produto

- **G3, a partida vira uma tela.** Em vez de modal, ocupa a área de conteúdo: faixa de placar no
  topo, o **campo 2D grande** no PC, a **linha do tempo** (0–90, com gol, cartão, troca, lesão e
  chance no minuto em que aconteceram, só até o minuto atual) e as decisões do intervalo no
  mesmo lugar de sempre. A lista de lances continua sendo o texto e o plano B.
- **G1, o Simular vira mestre-detalhe.** À esquerda as semanas e jogos (como hoje); clicar num
  jogo abre à direita o **detalhe real** daquele jogo (gols com autor e assistência, cartões,
  trocas, posse e chutes, melhor em campo, público) e um botão para **assistir de novo** na tela
  da partida. No topo do pulo, um **resumo** (V/E/D, gols pró e contra, posição na tabela).
- **G2, o jogo a jogo** termina na **mesma tela da partida**, no modo "resultado" (já com o
  campo 2D e as estatísticas), em vez do cartão compacto em cima do Simular.
- Tudo com **PC primeiro**; no celular (390) a mesma tela em uma coluna, sem trajetória.

### 3.3 Engenharia

- **Quase tudo é front**: o dado do G1 e do G2 já chega na resposta do `/api/avancar`
  (seção 2). Só a posição na tabela e o placar da rodada inteira pedem um campo novo e pequeno
  na API (PR G1b), lido de funções que já existem: a posição vale só para a liga (Brasileirão A-D); no estadual e nas copas o campo vem vazio e a tela mostra "—" (ou a fase, no mata-mata).
- **Uma tela só para ao vivo e replay**: unificar `AoVivo` e `JogoAoVivo` (hook de relógio e lances
  compartilhado) é, ao mesmo tempo, o que dá o 2D ao "Ver lance a lance" e o que **enxuga** o
  JS. Ela vira um chunk `lazy` e sai da entrada.
- **Um relógio só**, como na ata da 2D: a 2D e a linha do tempo são funções puras do `minuto`;
  pausa, velocidade, intervalo e "Pular" continuam valendo sozinhos.
- **Não é modal, mas se comporta como um**: durante o intervalo o servidor guarda o jogo
  parado (`SESSAO.intervalo`); sair da tela nesse momento quebraria o estado. Então as abas e os
  atalhos ficam travados enquanto a partida está aberta (o marcador do `atalhos.ts:27` é mantido), e
  a saída é só pelos botões da própria tela.
- Espelho em Python (`dto`) para qualquer regra nova de dado, testada com `unittest`; o TS não
  tem teste de unidade.

### 3.4 Qualidade

- O risco principal é a tela **contradizer o placar** (já coberto na 2D) e a tela **maior ficar
  vazia**: um campo de 105×68 com só uma bola e um rótulo parece pobre quando ocupa a janela.
  Mitigação: o espaço extra vai para dado real (linha do tempo, chances por lado até o minuto,
  pressão, e as notas no intervalo/apito), não para enfeite.
- **Regressão do jogo ao vivo** ao unificar as duas telas: `test_intervalo_todos.py`, a fumaça e o
  `interacao_casca.py` precisam ganhar o caso novo antes do merge.
- Acessibilidade: campo e linha do tempo são `aria-hidden` (o texto está na lista, que fica
  `aria-live`); foco inicial e `Esc` definidos; `prefers-reduced-motion` sem trajetória.

## 4. O que cada tela mostra e de onde vem

Regra: **só o que o motor já decidiu** e só até o minuto M. Nada de jogador em campo, posse por
minuto, xG nem "próximo lance".

### 4.1 Partida em tela (G3, e a base de G2)

| Elemento | Fonte | Observação |
|---|---|---|
| Placar, relógio, fase, escudos | `lances` (gols) e `minuto` do front | como hoje |
| Campo 2D grande | `chances` + `lances` por `campoNoMinuto` (`campo2d.ts`) | sem mudar a regra; só escala |
| Linha do tempo 0–90 | `lances` e `chances` com `minuto ≤ M` | marcas: gol, cartão, troca, lesão, chance (defesa, escanteio, fora) |
| Chances por lado (gol, defesa, escanteio, fora) até M | `chances` | no apito, a soma bate com `chutes` e `no_gol` (aceite da 2D) |
| Pressão recente e "jogo truncado" | `campoNoMinuto` | como hoje |
| Lista de lances | `lancesDaPartida`/`lancesDoIntervalo` | continua, é o texto |
| Posse | `dados.posse` (intervalo) e `p.posse` (apito) | só como número, nos dois momentos |
| Notas dos titulares | `dados.titulares[].nota` (intervalo), `detalhes.notas` (apito) | só em intervalo/apito |
| Estatísticas, público, melhor em campo | `p.detalhes.estatisticas`, `publico`, `p.melhor` | só no apito |
| Decisões do intervalo | `DecisoesIntervalo` (como hoje) | mesmo componente |

### 4.2 Simular (G1)

| Elemento | Fonte | Observação |
|---|---|---|
| Lista de semanas e jogos | `RelatoSemana` (como hoje) | continua |
| Detalhe do jogo (gols com autor e assistência, cartões, trocas, lesões, posse, chutes, no gol, melhor, público) | `partidas[]` da resposta, guardadas **por semana** | hoje cai no `.slice(-5)`; **sem API nova** |
| Resumo do pulo (V/E/D, gols pró e contra) | soma de `RelatoSemana.jogos` | conta, não inventa |
| Posição na tabela por semana | campo novo `semana.tabela` (G1b), de `posicao_na_liga` | **só liga (Brasileirão)**; estadual, mata-mata e copas: "—" (sem posição única) |
| Placares da rodada inteira | campo novo `semana.rodada` (G1b), de `liga["resultados"][-1]`/`est["resultados"][-1]` | só liga e estadual; copas ficam como estão |
| Assistir de novo | tela da partida em modo "replay" com as `chances` da própria partida | o campo 2D só aparece quando a partida foi jogada nesta sessão (tem `chances`); o replay em lista vale sempre |

### 4.3 Jogo a jogo (G2)

| Elemento | Fonte | Observação |
|---|---|---|
| Fim do ritmo "Jogo a jogo" | `partidas[0]` da semana | abre a tela da partida em modo "resultado" |
| Cartão compacto de hoje (`ResumoPartida`) | já existe | fica como atalho, no Painel |

## 5. Custo de peso

Medido hoje com `ferramentas/orcamento_peso.py` (gzip nível 9, KB de 1000 bytes):

| Medida | Atual | Limite | Folga |
|---|---|---|---|
| JS total | 166,69 | 170 | **3,31** |
| CSS total | 32,99 | 34 | **1,01** |
| JS da entrada | 103,36 | 115 | 11,64 |
| Chunks de referência | `DialogoAvanco` 2,69 · `Campo2D` 1,21 JS + 0,94 CSS · `Momentos` 1,54 | | |

Princípios (todo o novo é `lazy`; o teto que aperta é o **total**, não a entrada):

1. **Enxugar antes de crescer** (PR G3a, sem mudar nada que se veja): unificar relógio, velocidades,
   controles e lances de `AoVivo`/`JogoAoVivo` num módulo só, e tirar `JogoAoVivo` da entrada.
   Meta: JS líquido **≤ 0** na G3a, **medido** no corpo da PR.
   **Medido na G3a** (mesmo ambiente, `main` reconstruída: 166,69 / 32,99 / 103,36):
   - **unificar** (`partida.ts` + `PecasDoJogo.tsx`): −2,2 KB de JS **sem gzip**, mas **+0,03 KB** no
     total gzip (166,72): o gzip já comprimia a duplicação. Entrada e CSS iguais. Vale pela
     manutenção e pela G3b, **não** libera peso.
   - **unificar + `lazy`**: a entrada cai 7,85 KB (95,51), mas o **total sobe 2,62 KB** (169,31, folga
     0,69) e o CSS 0,47 (33,46): `Partida`, `Competicao`, `Celulas` e `pecas.css` só eram da entrada
     por causa do `JogoAoVivo` e viram chunks próprios, e cada chunk comprime sozinho. Como o teto que
     aperta é o **total** (a entrada tem 11,6 KB de folga), a G3a **não** tira o jogo da entrada.
   A lição vale para a G3b: o que for novo e `lazy` custa, além do código, a perda de compressão
   entre chunks.
2. **CSS é o gargalo** (1,01 KB): ao virar tela, somem as regras de modal do jogo ao vivo
   (`campo2d.css:35-40`, `.modal.jogo-ao-vivo`); reaproveitar `.relato-*`, `.forma-badge`,
   `.painel-titulo`, `.segmento`, `Escudo`. Nada de biblioteca, ícone novo ou fonte nova.
3. **Medir num protótipo antes de prometer**, como na ata da 2D. Se não couber, **corta-se
   escopo antes de pedir teto** (ordem de corte na pergunta 5).

## 6. PC primeiro, 390 sem quebrar, movimento reduzido

- **PC (1280, 1366, 1920, 2560)**: campo ocupa a coluna principal com altura limitada pela janela
  (nunca rola para ver a bola); coluna lateral com lista de lances e chances; linha do tempo
  embaixo do campo. Em 1366×768 o campo, o placar e os controles cabem sem rolagem da página.
- **Celular (390)**: uma coluna (placar, campo menor, linha do tempo, lista), controles grandes
  no pé; o Simular vira lista com o detalhe **abrindo sob o jogo** (acordeão), sem 2 colunas.
- **`prefers-reduced-motion`**: sem trajetória da bola nem animação de gol/rótulo; troca de
  posição seca; a linha do tempo não anima.
- **4x**: como hoje (só troca de posição).
- **Teclado e leitor de tela**: `Esc` e foco inicial definidos; em cada jogo da lista do Simular o
  botão que abre o detalhe usa `aria-expanded`; o campo e a linha do tempo são `aria-hidden`.

## 7. Critérios de aceite (Dado / Quando / Então)

**Partida em tela (G3)**
1. **Dado** um jogo meu, **quando** aperto Jogar (ou o intervalo abre), **então** a partida abre como
   uma tela do jogo (não como janela sobre a tela de trás), com o campo 2D como elemento principal.
2. **Dado** a partida aberta, **quando** tento trocar de aba ou usar Espaço, Q ou E, **então** nada
   acontece até eu sair pelos botões da própria tela.
3. **Dado** o minuto M (em qualquer velocidade, em pausa ou no intervalo), **quando** a tela
   desenha, **então** só aparece o que tem minuto ≤ M; o gol aparece no mesmo minuto na lista, no
   placar, no campo e na linha do tempo.
4. **Dado** o apito final, **quando** somo as chances por desfecho, **então** bate com `chutes` e
   `no_gol` das estatísticas.
5. **Dado** a 2D desligada, falha do chunk ou `prefers-reduced-motion`, **quando** o jogo corre,
   **então** a tela abre sem campo (ou sem trajetória), com placar, lista e intervalo funcionando.
6. **Dado** 1280, 1366, 1920, 2560 e 390, **quando** a tela abre, **então** não há rolagem
   horizontal e, no PC, o campo e os controles cabem sem rolar a página.
7. **Dado** o "Ver lance a lance" de uma partida que acabou, **quando** abro, **então** ele usa a
   mesma tela, com o campo 2D quando as chances da partida existem.

**Simular (G1)**
8. **Dado** um pulo de várias semanas, **quando** ele termina, **então** posso abrir o detalhe de
   qualquer jogo meu daquele pulo (não só do último), com gols (autor e assistência), cartões,
   trocas, posse, chutes e melhor em campo iguais aos do cartão da partida.
9. **Dado** o resumo do pulo, **quando** somo V/E/D e gols, **então** bate com as linhas da lista.
10. **Dado** o Simular rodando, **quando** uma semana chega, **então** a lista rola até ela e o
    "Parar" continua valendo no fim da semana em curso (comportamento de hoje).
11. **Dado** um jogo cuja partida não tem `chances` (carreira recarregada do save), **quando**
    abro o detalhe, **então** o resto do detalhe funciona e o replay abre sem o campo 2D.
    *(Ajustado na G1a: o botão "Assistir" é o "Ver lance a lance" do cartão da partida e continua
    aparecendo sem chances, porque o replay em lista vale por si; o que some é só o campo.)*
12. **Dado** a liga (G1b), **quando** a semana chega, **então** a posição na tabela e os placares da
    rodada vêm do motor e batem com a tela Competições; **dado** o estadual, **então** vêm só os
    placares da rodada, e a posição mostra "—" no mata-mata e nos grupos.

**Jogo a jogo (G2)**
13. **Dado** o ritmo "Jogo a jogo", **quando** meu clube joga, **então** o laço para e a tela da
    partida abre no modo "resultado", com o campo 2D e as estatísticas.
14. **Dado** o "Fechar" dessa tela, **quando** volto ao Simular, **então** o relato da semana
    continua lá e posso "Simular mais".

**Transversais**
15. **Dado** o CI, **quando** o build roda, **então** o orçamento de peso passa (a entrada não
    cresce) e a fumaça das telas passa.
16. **Dado** o mesmo save e a mesma semente, **quando** o jogo roda antes e depois da onda,
    **então** placar, estatísticas, eventos e o save saem idênticos (nenhuma regra mudou).

## 8. Plano em PRs pequenas

A ordem sugerida (**G3 → G1 → G2**) se mantém. G3 entra primeiro porque a tela da partida é a
base do replay do G1 e do resultado do G2. Cada PR: branch próprio, revisão do Arremate, CI verde.

| PR | Conteúdo | Peso esperado | Dependência |
|---|---|---|---|
| **G3a** — enxugar | Unifica relógio/lances/velocidades e as peças de tela de `AoVivo` e `JogoAoVivo` (`partida.ts`, `PecasDoJogo.tsx`); cobertura do replay no `interacao_casca.py`. **Nada muda na tela** (único detalhe: o replay passa a correr no mesmo ritmo do ao vivo, 450/220/100 ms por minuto). `JogoAoVivo` **fica na entrada** (ver seção 5). | JS total +0,03 (neutro) | — |
| **G3b** — partida em tela | Container não modal com **dois modos** (`ao vivo` e `resultado`, o segundo usado pelo replay e pela G2), layout PC (campo grande, lateral, linha do tempo) e 390, travas de aba/atalho, foco e `Esc`, reduced-motion, fallback sem campo; "Ver lance a lance" passa a usar a tela (ganha a 2D) | medido; novo é `lazy` | G3a |
| **G1a** — Simular detalhado (só front) | Guarda as partidas **por semana**, jogo expansível (mestre-detalhe no PC, acordeão no 390), resumo do pulo, botão "Assistir" | medido | G3b |
| **G1b** — posição e rodada | `semana.tabela` e `semana.rodada` na API (reuso de `posicao_na_liga` e dos `resultados` da liga/estadual), testes `unittest`, e a faixa no Simular | medido; **candidata a corte** | G1a |
| **G2** — jogo a jogo | O ritmo "Jogo a jogo" abre a tela da partida em modo "resultado"; o cartão compacto continua no Painel | pequeno | G3b |

Em toda PR: tabela de peso antes/depois no corpo, fumaça e `interacao_casca.py` (o caso da
partida em tela e o do replay entram na G3b), capturas em 1280, 1366, 1920, 2560 e 390, e
`MAPA-DO-PROJETO.md` e `proxima-onda.md` atualizados.

### Andamento

| PR | Estado |
|---|---|
| G3a | #112, mergeada (peso neutro, `JogoAoVivo` fica na entrada) |
| G1a | feita: cada jogo do relato do Simular abre o detalhe dele (reusa o cartão da partida: gols com autor e assistência, cartões, posse, chutes, melhor em campo, "Ver lance a lance" e "Ver detalhes"), ao lado da lista no PC e embaixo no 390; as partidas ficam guardadas **por semana** (antes só as 5 últimas e só a última aparecia, embaixo); resumo do pulo acima da lista (jogos, V/E/D e gols, somados do relato); o último jogo já vem aberto. Só front; peso JS 166,43 → 166,90, CSS 33,10 → 33,24 (folga 3,10 / 0,76) |
| G2 | feita: o ritmo "Jogo a jogo" do Simular, ao parar porque o meu clube jogou, abre sozinho a tela da partida (G3b) em modo resultado com a partida da semana (campo 2D e estatísticas); fechar volta ao Simular, com o relato, o motivo "seu clube jogou" e "Simular mais". Só front (`DialogoAvanco` usa `AbrirPartida`); o cartão compacto segue no Painel. Peso: JS 167,16 → 167,21, CSS igual (folga 2,79 / 0,71) |
| G1b | feita: `api/avanco.py` (`tabela_e_rodada`) põe em cada semana do relato `tabela` (minha posição, pontos e total de clubes, **só na liga**) e `rodada` (os placares da rodada inteira da liga ou do estadual, do `ultimos` que o motor já guarda; copa não entra); o Simular mostra a posição no título da semana e a rodada inteira no detalhe do jogo aberto. Semana sem rodada registrada (liga nova logo depois da virada) não traz nada. Peso: JS 166,99 → 167,09, CSS 33,24 → 33,29 (folga 2,91 / 0,71) |
| G3b | feita: a partida é uma tela (`JogoAoVivo`, modos `intervalo`, `inteiro` e `resultado`), `AoVivo.tsx` saiu (o replay usa a mesma tela), topo e abas `inert`, Simular guardado por baixo. No PC o campo ocupa a coluna da esquerda (a altura da janela manda no tamanho) e placar, controles e lances a da direita. Medida: JS 166,72 → 166,43, CSS 32,99 → 33,10, entrada 103,36 → 103,07. F5 no meio de uma partida: a tela some e o servidor mantém o jogo; "Jogar" abre o intervalo de novo (comportamento de antes, sem estado preso) |

## 9. Riscos

| Risco | Severidade | Mitigação |
|---|---|---|
| Tela virar rota solta e o jogo parado no intervalo se perder ao navegar | Alta | abas e atalhos travados enquanto a partida está aberta; teste de interação cobre o intervalo e o "Continuar" |
| Unificar `AoVivo` e `JogoAoVivo` quebrar o jogo ao vivo | Alta | G3a sem mudança visual, antes de qualquer layout novo; `testes/test_intervalo_todos.py`, a fumaça e `ferramentas/interacao_casca.py` (que já tem a seção `campo2d`) |
| Peso estourar (folga: 3,31 KB de JS, 1,01 KB de CSS) | Média | G3a enxuga primeiro; protótipo medido; ordem de corte na pergunta 5 |
| Campo grande parecer vazio (a bola só se mexe com chance real) | Média | espaço extra vai para linha do tempo, chances e pressão; assumido o "jogo truncado" |
| A tela contradizer o placar | Alta | só dado do motor; aceites 3 e 4; funções puras do minuto |
| Muitas partidas guardadas num pulo de temporada (notas e chances em cada uma) | Baixa | guardar por semana só as partidas do meu clube e limitar a quantidade por pulo; descartar `notas` e `chances` do que nunca foi aberto |
| Espaço, Q e E disparando por baixo da tela nova | Média | manter o marcador de diálogo do `atalhos.ts:27`; teste de atalho |
| F5 no meio de uma partida | Média | comportamento de hoje (o servidor guarda o intervalo); a G3b confirma e descreve no PR o que a tela faz ao recarregar |

## 10. Decisões do Kauã

Respondidas em 2026-12-02: **todas as recomendadas**. O quadro abaixo é o que vale; as perguntas
originais ficam depois dele, com a opção recomendada primeiro.

| # | Decisão | Vale para |
|---|---|---|
| 1 | **G2** = o ritmo "Jogo a jogo" do Simular abre a tela da partida em modo "resultado" | G2 (depende só da G3b) |
| 2 | **G3** = tela própria dentro da casca; abas e atalhos travados durante o jogo | G3b |
| 3 | **G1** = meus jogos + posição na tabela (só liga) + placares da rodada (liga e estadual) | G1a e G1b |
| 4 | **G1 interativo** = clicar abre o detalhe ao lado (PC) ou embaixo (390) + botão "Assistir" | G1a |
| 5 | **Peso**: se não couber, **cortar a G1b primeiro**; teto maior só com uma nova pergunta ao Kauã | todas as PRs |

### Perguntas originais

1. **G2 ("o mesmo para o jogo a jogo"): qual é o "jogo a jogo"?**
   - **(a) O ritmo "Jogo a jogo" do Simular**: ao meu clube jogar, abre a tela da partida em modo
     "resultado", já com o campo 2D e as estatísticas **(recomendado)**.
   - (b) O jogo ao vivo ("Jogar"): já é coberto pela G3; a G2 some do plano.
   - (c) Os dois (a tela da G3 serve aos dois sem custo extra).
2. **G3: o que é "mais tela cheia, como uma aba"?**
   - **(a) Tela própria dentro da casca**: barra do topo visível, abas e atalhos travados durante o
     jogo, campo grande e coluna de lances ao lado **(recomendado)**.
   - (b) Cobre a janela inteira (sem barra do topo), saída por botão ou `Esc`.
   - (c) Como (a), mais um botão de **tela cheia do navegador** (F11 pelo jogo).
3. **G1: quanto detalhe no Simular?**
   - **(a) Meus jogos + posição na tabela e placares da rodada inteira** (posição só na
     liga; placares na liga e no estadual; uma API pequena, a PR G1b) **(recomendado)**.
   - (b) Só os meus jogos: detalhe de cada um e resumo do pulo (sem API nova).
   - (c) (a) + os placares da rodada também para as copas (exige mexer em mais lugares da API).
4. **G1: o que significa "interativo"?**
   - **(a) Clicar num jogo abre o detalhe ao lado (no PC) ou embaixo (no 390), e um botão
     "Assistir" abre a partida de novo na tela nova** **(recomendado)**.
   - (b) Só o detalhe, sem o "Assistir".
   - (c) (a) + uma parada nova "parar antes de cada jogo meu" (isso é regra do Simular, não só
     tela; entra numa PR à parte).
5. **Se o peso não couber, o que cortamos primeiro?**
   - **(a) Placares da rodada e posição na tabela (G1b)** — só a tela de detalhe e o replay ficam
     **(recomendado)**.
   - (b) O "Assistir" no Simular (o replay continua só no Painel).
   - (c) Pedir ao Kauã um teto maior (até +2 KB de JS e +1 KB de CSS), com a medida na PR.

## 11. Fora do escopo

Jogadores em campo, passe e trajetória, posse por minuto, xG por chance, replay de jogo de outro
clube, som, e qualquer mudança de regra, sorteio ou balanceamento (exigiriam mexer na simulação).

## 12. Veredito

Aprovado pelo Kauã em 2026-12-02 (seção 10). O que ele pediu se resolve com o dado que o motor já
entrega: o Simular só precisa **parar de jogar fora** as partidas que recebe, e a partida em tela é
uma questão de layout. A unificação das duas telas ao vivo (G3a) **não libera peso** (seção 5): a folga
segue sendo 3,3 KB de JS e 1,0 KB de CSS, e é com ela que as próximas PRs têm que caber.
Ordem de ataque: G3a, G3b, G1a, G1b (a primeira a cortar), G2.
