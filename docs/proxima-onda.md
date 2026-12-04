# Próxima onda — backlog pronto para começar

Redesign da web: estado de 2026-12-01 na seção 3 (fases 0 a 2 e a fase 3 sem a Central na `main`, `dded1a9`). Resto: estado em 2026-10-16 (decisões da seção 1); antes disso, 2026-09-28 com a `main` em `600918c` (PR #13). Tudo o que foi pedido até
aqui está mergeado; esta página junta o que sobrou, separado pelo que falta para
começar. Decisões já tomadas continuam em `docs/three-amigos/`; o mapa do código é
`docs/MAPA-DO-PROJETO.md`.

## 1. Decisões de 2026-10-16

- **Versão mobile**: para Android e iPhone. Caminho: motor no navegador (Pyodide) + PWA
  no GitHub Pages, começando pelo protótipo que mede uma semana simulada no celular.
- **Onda 3 com spike**: entram os dois. ~~Intervalo interativo~~ feito (`partida` virou gerador que para aos 45'; o resultado espera a vez em `PARTIDA_PRONTA`, só memória) e ~~IA com identidade tática + rebalanceamento~~ feito (`ESTILOS`, `tatica_do_jogo`, `TATICAS` recalibradas).
- **Ordem combinada**: atalhos e bicho → partida lance a lance na web → mercado disputado e
  olheiros → Copinha e convocações → os dois spikes → protótipo mobile.
- **Exemplos do Okumura** (notícia de gol estranha, contratações fantasmas): descartados.

### Protótipo mobile — feito (2026-10-16)

Motor no navegador com Pyodide 0.29.5 num Web Worker, save no IndexedDB, PWA offline e
workflow do GitHub Pages (`npm run build:pages`, `.github/workflows/pages.yml`); layout de
390 px (menu-gaveta, topo em três linhas, colunas secundárias somem, campo em pé).
Detalhes em `ARQUITETURA-WEB.md`, seção *Versão do celular*. Testado com Playwright:
carreira nova, semana, recarregar (o save volta) e abrir offline.

Medido (*Menu principal > Medir desempenho*, clique de Avançar inteiro, Série A):

| | PC nativo | PC no navegador | celular bom (CPU 2x) | celular médio (4x) |
|---|---|---|---|---|
| Abrir (Pyodide + motor) | – | 2,5 s | 5,2 s | 11,3 s |
| Criar o mundo | 1,0 s | 2,4 s | 4,6 s | 9,4 s |
| Semana, média / pior | 0,63 / 0,72 s | 1,12 / 1,46 s | 2,50 / 3,26 s | 5,16 / 6,10 s |

O que falta para virar produto, em ordem de impacto:
- **Gravar menos** — **feito no navegador (D1)**: as rotas leves só marcam o save como sujo e ele
  sai em 4 s, ao esconder a aba ou com a próxima rota importante (ver `ARQUITETURA-WEB.md`, "Gravar
  menos"); 10 trocas de titulares: 4,32 s → 0,10 s. Etapa 3 **feita (D1b)**: save comprimido por **espaço** no navegador (7,8 → 1,1 MB no
  IndexedDB, lendo os dois formatos). Mais adiante: save incremental (os jogadores são 95% do `json.dumps`).
- **Motor mais leve no wasm**: o motor sozinho é ~1,8x o nativo; o `desempenho.py` aponta
  as semanas de Champions/Europa como as mais caras. Ligas de fora em segundo plano mais
  simples no celular seria a alavanca grande.
- **Abrir mais rápido** — **feito (D2)**: `.pyc` pré-compilado pelo Pyodide do pacote npm no `build:pages` + download
  em paralelo (import dos `.py` 1,39 → 0,26 s no PC; +341 KB gz). **Ideia em aberto (decisão do Kauã):
  snapshot da memória do Pyodide**: abre Pyodide + motor em ~0,3 s (hoje ~4,2 s no PC), mas custa **+16,7 MB gz de
  download e ~61 MB no aparelho** e usa API privada (`_makeSnapshot`/`_loadSnapshot`) presa à versão do Pyodide.
- **Medir num aparelho de verdade**: o 2x/4x é emulação (freio no Chromium inteiro, porque o
  throttling do DevTools não pega Web Worker). Abrir o Pages num Android intermediário e
  num iPhone e rodar *Medir desempenho*.
- **iPhone**: testar no Safari de verdade (worker em módulo, IDBFS, memória: 86 MB de wasm
  depois da medição) e a política de 7 dias sem uso para site não instalado.
- ~~**Layout**~~: feito em 2026-10-17 em todas as telas e janelas (ação da semana no pé da
  tela, uma coluna, janelas em tela cheia, ficha com um toque). Falta conferir no aparelho o
  editor de formação e o Simular com a lista de semanas comprida.
- **Save entre aparelhos**: exportar/importar o save (arquivo) para levar do PC ao celular.
- **Pages ligado**: no GitHub, *Settings > Pages > Source = GitHub Actions* uma vez.

## 2b. Lista de 2026-09-29 (anotada, nada feito ainda)

Veio com dois prints: a coluna Situação do Elenco (mistura "a venda" com "pendurado liga"
e "gancho liga") e a lista de cartões de uma partida (dois amarelos do mesmo jogador
aparecem como amarelo, amarelo e vermelho, sem dizer que o vermelho veio do segundo
amarelo).

**Interface e navegação**
- ~~Selo de posição: separar ZAG/LAT e VOL/MEI~~ feito (lateral azul claro, volante
  verde-água).
- ~~Coluna Situação~~ feito: no Elenco virou **Jogo** (lesão, suspenso, pendurado) e
  **Mercado** (sem contrato, à venda, emprestado, disponível para empréstimo).
- ~~Mercado: filtro melhor~~ feito: idade mínima, teto mínimo (pelo olheiro, sem revelar o
  potencial), região (Brasil, América do Sul, Europa, outras), só à venda e Limpar.

**Mecânicas**
- ~~Capitão~~ feito: além da ficha (PR #20), escolhido direto na Escalação, abaixo dos
  titulares.
- ~~"Cedível"~~ resolvido: é a marca da IA para quem ela aceita emprestar (alimenta a aba
  Empréstimos). O mundo é sorteado antes da escolha do clube, então o elenco do treinador
  herdava "cedível" e até "à venda" que ele nunca pôs. Agora assumir um clube limpa essas
  marcas (`limpar_vitrine_herdada`); save antigo perde só o "cedível", uma vez.
- ~~Cartões: dois amarelos x vermelho direto~~ feito na lista de lances: o segundo amarelo
  vira um cartão só (metade amarelo, metade vermelho, "2o amarelo, expulso") e o vermelho
  direto diz "vermelho direto". A suspensão já era diferente (1 jogo x 1 a 3).

**Negociações e contratos**
- ~~Oferta 5% abaixo x 100%~~ feito: limite de aceite escondido entre 7% abaixo e 7% acima
  do pedido, fixo na janela (`limite_de_aceite`); vale para contratação e renovação, e a
  renovação em lote deixa de fora quem quer mais que o pedido.
- ~~Flexibilidade com agente livre~~ feito junto: o livre aceita de 14% abaixo a 3% acima,
  e até 4 pontos a menos quanto mais tempo parado.
- ~~Propostas irreais por jogador de divisão baixa~~ feito: medido num clube da Série D,
  quem sondava eram Leverkusen, Ajax, Atalanta e Benfica por jogadores de 46 a 54 de
  overall. Agora o comprador precisa querer o jogador no elenco (`serve_para`: até 3
  pontos abaixo da média dele, ou promessa com teto acima dela); as propostas passam a vir
  da C, da D e de sul-americanos menores.

**Funcionalidades novas**
- ~~Guia de estatísticas~~ feito: tela Estatísticas (menu), liga por liga: artilharia,
  assistências, participação em gols, nota média (mínimo de metade das rodadas, com cor),
  amarelos, vermelhos, melhor ataque e melhor defesa. Os números são do ano em todas as
  competições (o jogo guarda o total por jogador, não por competição).
- ~~Sócios~~ feito: o número passa a pagar mensalidade por série (R$ 50 na A, 30 na B, 20
  na C, 12 na D), perto de 6% da receita do mês; linha própria no extrato e no mês de
  Finanças. ~~O número de sócios reagir a resultado e preço~~ feito (2026-11-30, PRs #51 e #52):
  mensalidade escolhida na web, faixa de 0,5× a 2,5× a referência, base com piso e teto,
  eventos na virada e IA de preço (regra em `COMO-JOGAR.md`).

**Modo Caos (pedido depois da lista, com print de 5 plantões)**
- ~~Mais diversidade~~ feito: 11 eventos novos (36 no total: cachorro mascote, reality,
  hacker, vaquinha, veterano que rejuvenesce, enchente, portões fechados, tatuagem do rival,
  vidente, folha vazada, churrasco) e duas a quatro variações de texto na maioria.
- ~~Evitar repetir~~ feito: o mesmo tipo não é sorteado de novo por 10 semanas.
- ~~Plantões na liga do jogador~~ feito (2026-10-01): treinando fora do Brasil, os eventos caem
  nos clubes da liga do país (topo/base por reputação, dinheiro ajustado à economia da liga),
  10 eventos novos com sabor internacional (45 no total) e 3 a 4 textos em quase todos.
- ~~Frequência em níveis~~ feito: calmo, normal ou caótico, escolhido na carreira nova
  (aparece no slot do save).

**Fora do jogo**
- Observação sobre páginas do Santos fazendo campanha por um patch no uniforme em
  homenagem a uma mulher falecida. Só registro, sem ação no jogo.

## 3. Pronto para codar (sem decisão pendente)

- **Redesign FIFA 17 da web** (decidido em 2026-11-30, `docs/three-amigos/2026-11-30-redesign-fifa17.md`,
  desenhos em `docs/design/redesign-fifa17/`). Foco no **PC (1280 a 2560)**; o celular só não
  pode quebrar (decisão do Kauã de 2026-11-30, seção 9 da ata). Fases 0 a 4 (a ata, seção 5):
  - ~~**Fase 0** — tokens de CSS no `:root` (com `--comp-*`), telas com `React.lazy` e orçamento
    de peso no CI~~ feita (#59, com as ferramentas de QA #61 a #63; a #60 foi só a prova do CI vermelho, não mergeada).
  - ~~**Contrato da API** — competição, o que está em jogo, mata-mata e jogos da semana~~ feito
    (#64 e #65, no motor só a competição na manchete do feed).
  - ~~**Fase 1** — casca: abas no topo, cabeçalho, atalhos Q/E/Espaço e barra do pé~~ feita
    (#67, com #66 e #68).
  - ~~**Fase 2** — pele e peças (carta FUT, avatar, identidade das competições)~~ feita (#70 e
    #72, com #69 e #71).
  - ~~**Fase 3** — telas com layout próprio: Escalação (#74), Elenco e Mercado (#76), hub de
    Competições (#77) e Central (#80)~~ feita (QA em #73 e #75; docs em #79).
  - ~~**Fase 4** — momentos-chave (contratação, gol, título; som opcional)~~ feita (#78).
  - ~~**Fase 5** — partida 2D~~ feita (PR 1 motor e API #105; PR 2 a tela, `Campo2D`).
  Como verificar: `npm run build` mostra o peso, o CI falha acima do orçamento
  (`web/orcamento.json`: JS 162,1 KB, CSS 31,9 KB, entrada 105 KB, fontes 122,92 KB, gzip) e
  `ferramentas/capturas.py`, `fumaca_telas.py` e `interacao_casca.py` conferem o visual e o
  teclado.

- **Redesign — pendente celular** (390x844; nada quebra, falta polir):
  - **Escalação em 390**: a barra da troca, presa acima da barra do pé, cobre ~90 px da tela
    quando há jogador marcado.
  - **Ficha em 390** rola ~10 px na horizontal dentro do modal (já existia antes do redesign).
  - **Polimento geral de 390 nas telas novas**: Escalação, Elenco, Mercado, hub de Competições
    (mosaico em 1 coluna até 640 px), Central e momentos.

- **Redesign — pendente PC/ideias**:
  - Opção de **desligar os momentos no menu do jogo** (hoje só nas Configurações).
  - **Mini-tabela nos blocos do hub** de Competições: pede um endpoint por bloco (hoje o bloco
    só mostra fase e se segue vivo, sem buscar o detalhe de cada torneio).
  - **Vão na 2ª fileira do mosaico** em 1920 e 2560 quando o número de torneios não fecha
    4 colunas.
  - **"Clássico"**, **"Poupar na Série A"** e o **estádio do jogo** na Central: o contrato da
    API não tem campo para eles.
  - **Forma do rival** na Central.
  - ~~**Fase 5 — partida 2D**~~ feita: pedaço lazy dentro do jogo ao vivo, só CSS e React (ata, seção 2).

- ~~**Onda G — Simular e partida em tela**~~ — feita (ata `docs/three-amigos/2026-12-02-onda-g-simular-partida.md`, pedido do Kauã em 2026-12-02; decisões da seção 10 da ata: todas as recomendadas):
  - ~~**G3a** — unificar `AoVivo` e `JogoAoVivo`~~ (#112): lances, ritmo do relógio e peças de tela em `partida.ts` e `PecasDoJogo.tsx`. Peso neutro: tirar o jogo da entrada (`lazy`) foi medido e **piora o total** (+2,6 KB), então ficou na entrada.
  - ~~**G3b** — a partida é uma tela do jogo~~ (#113): `section.partida-tela` na área de conteúdo, topo e abas `inert`, Q/E/Espaço calados; modos `intervalo`, `inteiro` e `resultado`; o "Ver lance a lance" usa a mesma tela e ganha o campo 2D; campo na coluna da esquerda no PC.
  - ~~**G1a** — Simular detalhado~~ (#114): partidas guardadas por semana, cada jogo abre o detalhe (ao lado no PC, embaixo no 390) e resumo do pulo.
  - ~~**G1b** — posição na tabela e rodada inteira~~ (#115): `tabela_e_rodada` em `api/avanco.py`; posição só na liga, placares da rodada na liga e no estadual.
  - ~~**G2** — "Jogo a jogo" abre a tela da partida em modo resultado~~ (#117).
  - Peso no fim da onda: JS 167,21 / CSS 33,29 / entrada 103,11 KB (folga 2,79 / 0,71 / 11,9).
  - **Ficou de fora de propósito**: uma parada nova "antes de cada jogo meu" no Simular (é regra, não tela); placares da rodada das copas; posição no estadual (grupos e mata-mata não têm posição única); rótulo "Assistir" (ficou "Ver lance a lance").

- ~~**Partida lance a lance na web**~~ — feito (desde a G3b, a Onda G, é o modo `resultado` de `componentes/JogoAoVivo.tsx`; o `AoVivo.tsx` saiu): "Ver lance a lance" no cartão da partida abre a tela da partida (relógio, placar, lances no minuto, intervalo, 1x/2x/4x, estatísticas no apito).
- ~~**Testes do React**~~ — feito (fumaça): `ferramentas/fumaca_telas.py` no job Web do CI abre as 17 telas no Chrome headless e reprova tela que não desenha ou chunk do `React.lazy` que não carrega. Falta teste de interação (clicar, formulário), que não está no escopo da fumaça.
- **Onda 3 sem spike** (`docs/three-amigos/2026-09-24-rodada-de-melhorias.md`, item 18): ~~mercado disputado e pré-contrato~~ (feito: pré-contrato a partir da semana 19 nos dois sentidos, rival que cobre o lance), ~~olheiros e lista de observação~~ (feito: aba Observados no Mercado, leitura que aperta por mês, avisos do olheiro), ~~Copinha e convocações~~ (feito: Copinha de 32 academias nas rodadas 1 a 5 do estadual, com prêmio, taça do clube e vitrine aos destaques; três datas FIFA nas semanas 8, 24 e 33, 23 por seleção sul-americana, desfalque na semana e histórico na ficha). História do clube já saiu (tela Clube); falta conferir os números de `dados_clubes.py`. Economia com escolhas já andou (crédito, sete espaços de patrocínio, sócios e bicho por vitória: nenhum, normal, alto ou dobrado nas Finanças).
- ~~**Atalho de patrocínio**~~ — feito: "Assinar as equilibradas de todos" nas Finanças (`assinar_equilibradas`).

## 4. Pontos para acompanhar numa carreira longa

- **Economia de 2026-09-28** (salário achatado acima de 75, marca no patrocínio brasileiro,
  operacional 40%): em 8 temporadas a Série A dobra o caixa mediano e a Europa fica perto do
  de antes. Ver se o clube do jogador não fica rico demais cedo e se a IA brasileira não
  passa a pagar mais que a europeia.
- **Mundo mais rico depois do patrocínio novo** (PR #13): em 12 temporadas ninguém quebra, mas os caixas sobem e depois descem devagar pela folha. Ver se a IA não passa a comprar demais.
- **Tempo da semana (E3, medido em 2026-12-02)** — limite 0,6 s. `testes/desempenho.py` (`rodar` por seed: mundo novo, Série A,
  20 semanas por `/api/avancar` leve; motor = `jogar_semana`, "save + DTO" = o resto do pedido), **3 seeds (11, 23, 37) x 20 semanas
  x 3 repetições**, antes (`69d6106`) e depois da D3 (`90780b4`) **intercalados** na mesma máquina (notebook i5-1135G7, 8 threads,
  nada do Arremate rodando; o `server.py` e os aplicativos do Kauã abertos, ociosos). Mediana de cada repetição e depois a
  mediana das três (60 semanas por lado e repetição; 180 por lado no total):

  | Semana (s) | antes (`69d6106`) | depois da D3 (`90780b4`) |
  |---|---|---|
  | **mediana** | 0,724 (0,747 / 0,709 / 0,724) | **0,578** (0,586 / 0,578 / 0,577) |
  | média | 0,730 | 0,603 |
  | p90 / pior | 0,816 / 0,976 | 0,708 / 0,873 |
  | semanas acima de 0,6 s | 96% | **40%** |
  | só liga / com copa europeia (mediana) | 0,724 / 0,721 | 0,576 / 0,595 |
  | motor (mediana) | 0,576 | 0,433 |
  | save + DTO (mediana) | 0,150 | 0,149 |

  **Leitura**: a D3 tira 0,15 s da mediana (−20%, todo no motor) e a leva **abaixo** de 0,6 s; a média (0,603) fica no limite e **40% das
  semanas ainda passam dele** (as mais lentas, pela mediana por semana do calendário: 4 com 0,77 s, 20 com 0,69, 12 e 16 com 0,61). Os
  valores absolutos não são comparáveis com a linha de base antiga de 0,48 s (outra máquina); valem as proporções.
  **Onde está o resto**: pela tabela do harness, o motor é ~75% do pedido (0,433 de 0,578 s) e **save + DTO ~26% (0,149 s)**, quase
  todo o save (`salvar` grava o mundo inteiro com `json.dumps` e o `.resumo`: dois encodes por avanço; o DTO é desprezível no
  perfil). Dentro do motor, pelo `cProfile` (12 semanas, seed 11; o perfil infla o código Python, então só valem as proporções
  entre as funções Python): `simular` é 55% do tempo perfilado (1679 jogos completos contra 993 leves; a fase de grupos das copas, 11%),
  **a atribuição de vagas/escalação da IA** (`atribuir_vagas`, `forcas_de`, `montar_escalacao`) ~18% e a `recuperacao` semanal ~8%.
  **Propostas (sem codar)**: (1) **gravar o save a cada 2 avanços** (e ao sair/fim do Simular): corta ~0,07 s da média (a metade dos
  0,149 s de save + DTO); **não derruba a cauda**: a semana que grava custa o mesmo, então o pior caso fica igual (veja o resultado abaixo); custo: um avanço a menos de proteção se o jogo fechar na pancada;
  (2) **reaproveitar a escalação da IA** dentro da semana (só refazer quando o elenco, uma lesão ou uma suspensão mudam): corta
  ~0,04 a 0,09 s do motor (estimativa pela fatia de 18% do perfil). As duas juntas põem a média perto de 0,45 a 0,50 s. Qualquer
  competição nova precisa medir de novo. **A (2) foi codada, medida e descartada pelo Kauã em 2026-12-03 (PR #121, fechada)**: só o
  XI de liga (o de copa em memória quebrava o ida e volta) e 31% menos `montar_escalacao`, trocas de titular da IA 1,59 → 1,08 por
  semana (lesões, condição e gols iguais), mas o tempo da semana caiu só 1 a 5%, dentro do ruído; a baixa muda em metade das
  semanas e a janela de 4 semanas já força 25% de recálculo. A estimativa de 0,04 a 0,09 s estava alta.
  **Proposta 1 feita (#120, 2026-12-03)**: o avanço de semana grava a cada 2 avanços (servidor e celular; sempre grava ao sair, ao voltar
  ao menu, no Salvar, na virada, ao fim do Simular...). Medido intercalado (`desempenho.py`, 3 seeds x 20 semanas x 3 repetições, `main`
  contra a branch; a saída do jogo é idêntica nas 180 semanas): **mediana −9% a −16%** e **média −12% a −15%** (duas rodadas; a 1ª sob carga de outro terminal), save + DTO 0,245 → 0,10 s,
  escritas do save 21 → 11 por 20 semanas. **O pior caso não muda** (1,48 → 1,43 s na rodada mais limpa): a semana que grava custa o mesmo
  (semana ímpar 0,69 s, par 0,93 s). Os absolutos dessas rodadas estão inflados pela carga da máquina; os limpos ficam para quando ela estiver livre.
  **Medição final na `main` `41e7fea` (2026-12-03, `desempenho.py`, 3 seeds x 20 semanas x 3 repetições, mesmo protocolo da E3)**: cada coluna é a mediana das três repetições
  (as repetições deram medianas de 0,762, 0,777 e 0,772 s): mediana **0,772 s**, média 0,784 s, pior 1,27 s (uma repetição teve um pico de 2,85 s), motor 0,652 s e save + DTO 0,102 s
  (medianas de medianas: não somam exatamente 0,772). Semana ímpar 0,64 s e par 0,89 s são da amostra inteira (180 semanas).
  **Não é uma medição limpa**: havia navegadores abertos usando ~2 núcleos (47% de CPU), e o motor, que o save não toca, deu 0,652 s contra 0,433 s na E3 (1,5x mais lento). Normalizando por esse fator
  a semana equivale a ~0,5 s (estimativa, não medida; o save + DTO caiu de 0,149 para 0,102 s). **O 0,6 s só vale medido sem carga**: falta uma medição com a máquina realmente livre.
- **Sócios e mensalidade (2026-11-30)** — três pontos:
  - *Cauda acima de 10% da receita na C e na D* — **feito (E2)**: o teto novo (C 2,5 e D 3,0)
    já valia, mas o número inicial de sócios nascia de `capacidade x sorteio`, solto da faixa
    (estádio enorme, torcida pequena): o mundo novo abria com C p90 13,0% e máximo 22,3%, D p90 9,1%
    e máximo 18,6% (8 seeds). Agora `novo_clube` prende os sócios iniciais no teto da base e o
    teto da C vai a 2,3: mundo novo com C p90 9,5% e máximo 10,9%, D p90 6,6% e máximo 8,2%; em 9
    temporadas (seeds 77 e 1127) o p90 fica abaixo de 10% em todas as séries. `testes/economia.py`
    passou a imprimir a tabela (p50/p90/máximo por série e temporada). Save antigo não muda ao
    reabrir (a migração só cria o que falta), mas o teto novo da C vale para o alvo semanal e para
    a base na virada: nos saves antigos a base da C encolhe aos poucos (3% por semana) e na próxima
    virada.
  - *Tempo da semana em máquina descarregada*: lado a lado com a `main` não há regressão
    (1,09–1,25 s contra 1,10–1,13 s numa máquina ~2× mais lenta que a da linha de base de
    0,56 s). O valor absoluto contra o limite de 0,6 s só vale medido sem carga (medido: ver *Tempo da semana (E3)*).
  - *Número com casa decimal vira inteiro em silêncio nas rotas de preço* — **feito (E1)**:
    decisão do Kauã, arredonda (meio para cima, 50,5 vira 51) e avisa no `recado`
    (`api/numeros.py`; preço, mensalidade, obra, crédito, contraproposta e a mesa do mercado).
    Texto, NaN e Infinity seguem recusados.
- **Economia longa (E4, decisão do Kauã em 2026-12-02)** — **feito**: carreira longa mostrou o overall médio
  das séries brasileiras subindo +9,5 (A) e +6,4 (B–D) em 12 anos e a folha/receita da B–D saturando em
  0,74–0,80 (`testes/economia_longa.py`, `testes/deriva_overall.py`, `testes/variantes_economia.py`).
  A fonte é o potencial das novas gerações, não a folga do mundo inicial. Regra: desconto de 12 no
  potencial só de quem nasce em clube/base A–D (`POT_DESCONTO_BR`) + teto de salário por clube da IA
  brasileira, 2,2 x alvo x receita do mês / 28, alvo 0,35 na A e 0,50 na B–D (`TETO_SALARIO_*`). Meta nova:
  alta do overall **≤ +4 em 12 anos** (a de +2 não fecha em nenhuma variante). Medido com a regra codada
  (seed 77, ano 12): alta +3,9 (A) e +4,5 (B–D), folha/receita A 0,29 e B/C/D 0,33–0,38, salário médio A BR/EU
  0,43, gols 2,67, ninguém no vermelho, Europa dentro do ruído (overall 78,2 contra 79,0). **Pendente**: no ano 20 o overall volta a subir (+8 a
  +10) porque a base mais fraca é reposta com compras do exterior; a trava de importação foi medida só no
  simulador e aguarda decisão. O bot que gasta e o jogador rico ficaram de fora de propósito.
- **Desempenho do motor (D3, decisão do Kauã em 2026-12-02)** — **feito (versão conservadora)**: medido em uma
  temporada (seed 11, `testes/desempenho.py` e `cProfile`), a semana de Europa **não** é a mais cara (0,76 s contra 0,77 s
  de uma semana de liga: as 22 ligas jogam juntas) e as ligas de fora são 35% do tempo (4260 jogos por temporada). Agora o
  jogo de liga das 12 ligas de fora **menores** (USA, ARG, SAU, NED, URU, PAR, CHI, COL, EQU, PER, BOL, VEN) usa
  `partida_leve`: XI barato, gols por binômio da mesma conta de força (`JOGO_LEVE_XG = 1,11` calibra os gols do jogo
  completo) e os efeitos que importam (jogos, gols, cartões, lesões, moral, fadiga, bilheteria). RNG próprio por
  (mundo, temporada, semana, liga): o rng do jogo não é consumido por esses jogos. Seguem completos: o clube do jogador,
  a liga inteira do clube dele (a nota de cada jogador só existe no jogo completo), quem pode cruzar com ele numa copa naquela semana, as seis grandes (ENG, ESP, GER, ITA, FRA, POR), as séries
  brasileiras e toda copa. Não há mais saída bit a bit igual à de antes: o gate é `testes/liga_leve.py` +
  `balanceamento.py`. Fora desta rodada: reaproveitar a escalação da IA e gravar o save a cada 2 avanços.
- **Situação inicial dos clubes (2026-12-03, pedido do Kauã)** — **feito**: carreira nova abre com a moral do elenco e o caixa de cada clube brasileiro pela realidade (tabela e forma do Brasileirão 2026, dívida líquida da EY): boa fase, moral alta; rebaixado ou abaixo da reputação, moral baixa; endividado, caixa menor. O Santos abre com moral de boa fase (+4) sem virar o mais rico. Sem sorteio, sem mexer em overall/receita/folha; gates da E4 e balanceamento sem regressão (4 sementes, ano 12). Detalhe, fontes, limites (Corinthians -1 pelos dados, SAFs endividadas, receita do jogo fora da escala real) em `docs/situacao-inicial.md`.
- **E4 com os elencos reais de 2027 (2026-12-04, achado do Mosaico)**: depois dos elencos reais da A e da B 2027 (#127, #132), a alta de overall da Série A em 12 anos mede **+4,9**, acima da meta de +4 (idêntica na `main` antes do #132). Sem mexer ainda: rodar `testes/economia_longa.py` e `testes/deriva_overall.py` com o mundo de 2027 e decidir com o Kauã se o desconto de potencial (`POT_DESCONTO_BR`) sobe.
- **Save antigo**: cada onda adicionou migração em `migrar`; carreira nova é sempre a referência dos testes.

### Decisão do Kaua: Baiano e Paraense no jogo (auditoria BR, 2026-12-04)
Hoje Bahia e Vitória (2 clubes do jogo) e Paysandu, Remo e Águia de Marabá (3) não têm estadual próprio: `MIN_ESTADUAL = 4` manda os dois estados para a Copa do Nordeste e a Copa Verde, e o Ba-Vi e o Re-Pa só existem lá. **Feito** (`fix/classicos-copa-regional`): os dois pares ficam sempre em grupos diferentes na fase de grupos da Copa do Nordeste (a Copa Verde é todos contra todos), em qualquer sorteio e em qualquer reputação (`test_classicos_copa_regional.py`). **Não feito, decisão do Kaua** (mexe em calendário, prêmios e economia):
1. **Baiano e Paraense próprios**, com clubes novos só para o estadual (Jacuipense, Juazeirense, Bahia de Feira...; no Pará, Tuna Luso, Cametá...), o que também resolve MT, AM, MA, PI e RO (1 clube cada) e AL e RN (2). Custo: clubes novos com elenco gerado, calendário do estadual maior, prêmio por porte (`PREMIO_ESTADUAL`) e folha/receita desses clubes na economia.
2. **Baixar `MIN_ESTADUAL` para 2 ou 3**, com mata-mata curto (Ba-Vi e Re-Pa como "final" ou ida e volta). Custo: estadual de 2 clubes é só um confronto; prêmio e calendário do estadual de Bahia/Pará passam a existir, e os dois clubes saem da Copa regional (a Copa do Nordeste e a Copa Verde perdem dois grandes).

## 5. Como verificar uma mudança (antes de abrir a PR)

```
cd testes && python -m unittest            # suite, ~3 min (o CI roda o mesmo)
python balanceamento.py --gravar antes.json  # na main, e depois --comparar: partidas
python desempenho.py --gravar antes.json     # idem: tempo por semana (roda sem demissao)
python economia.py --gravar antes.json       # idem: caixa dos clubes em 12 temporadas
cd web && npm run build                      # e commitar web/dist
```

Convenções de branch, título e PR estão no `CLAUDE.md` (seção "Git e PRs").
