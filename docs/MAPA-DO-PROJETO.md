# Mapa do projeto — BRASFUT

> **Para quem (Claude Code) for trabalhar neste repo**: leia este arquivo
> primeiro. Ele existe pra evitar reler `brasfut.py` (10k linhas) e
> `brasfut_app.py` (4,5k linhas) inteiros toda vez. Abra os arquivos-fonte só
> na faixa de linha indicada abaixo para a sua tarefa. Ao terminar um
> trabalho que muda estrutura, adiciona arquivo, fecha um item do roadmap ou
> descobre algo que devia estar aqui, **edite a seção correspondente deste
> mapa** (não regenere o arquivo inteiro) — é assim que ele se paga.

Última atualização: 2026-11-30 · commit de referência: `e525474` (+ sócios e mensalidade)

## O que é

BRASFUT é um simulador de carreira de técnico de futebol brasileiro
(campeonatos estaduais, Brasileirão, copas nacionais e continentais,
mercado de transferências, base, treino). Projeto pessoal do Kauã, em
GitHub (`kaua7k/brasfut`). Nasceu como jogo de terminal, ganhou uma janela
desktop (tkinter) e está migrando para interface web (React + TypeScript no
front, `http.server` da stdlib no back). **O motor (`brasfut.py`) é o
mesmo para as três interfaces** — não sabe que existe tela.

Doc de regras do jogo (não arquitetura): `COMO-JOGAR.md`.
Doc de arquitetura da migração web (bem mais detalhado que este mapa nessa
parte): `ARQUITETURA-WEB.md` — leia-o antes de mexer em `api/` ou `web/`.
Atas de decisão de roadmap: `docs/three-amigos/`.

## Mapa de arquivos

| Arquivo / pasta | Tamanho | O que é | Quando abrir |
|---|---|---|---|
| `brasfut.py` | 13273 linhas | O motor inteiro + a interface de terminal original (`main()`, `loop()`, `tela_*`) | Só a faixa de linha da seção que precisa (ver índice abaixo) |
| `brasfut_app.py` | 4552 linhas | Janela desktop (tkinter). Uma classe `Dialogo` por tela/ação | Só se a tarefa for na janela desktop — a maioria do trabalho novo vai para a web |
| `dados_mundo.py` | 1181 linhas | Dados estáticos: clubes, ligas, seleções, nomes | Ao adicionar/corrigir liga, clube ou país |
| `dados_clubes.py` | ~420 linhas | História real dos clubes brasileiros até 2026 (fundação, apelido, cidade, títulos com ano, soma do estadual) e `ESCUDOS` (cores, padrão e sigla do escudo genérico de ~100 clubes). Editável à mão; só aparência | Ao corrigir um título, uma cor ou incluir um clube |
| `server.py` | 156 linhas | `http.server` da stdlib; serve a API e `web/dist` | Infra do servidor, não regra de jogo |
| `api/rotas.py` | ~350 linhas | `URL -> função`. Todas as rotas HTTP registradas com `@rota(metodo, caminho)` | Para achar/adicionar um endpoint |
| `api/numeros.py` | ~30 linhas | `arredondar(v) -> (inteiro, arredondou)`: o número que chega do cliente arredonda meio para cima (50,5 vira 51) e a rota avisa no `recado` ("Arredondado para R$ 51."); texto, NaN e Infinity levantam. Usado por `_inteiro` em `rotas.py` e por `mercado._inteiro` | Mexer em como a API lê preço, salário, mensalidade, lugares |
| `api/sessao.py` | — | Mantém o `G` vivo em memória, salva, dono do `threading.RLock`. **Grava a cada 2 avanços de semana** (E3: `gravar_apos_avanco`, `gravar_pendente`, `instalar_saida`; `testes/test_salvar_a_cada_2.py`). Três slots de save (`caminho_slot`, `usar_slot`, `slots`; o slot 1 é o `brasfut_save.json`), e o motor grava um `.resumo` pequeno ao lado de cada save para o menu | Concorrência, save, trava de sessão |
| `api/dto.py` | — | Traduz `G` no formato de cada tela (uma função por tela) | Ao mudar o que uma tela recebe |
| `api/mercado.py` | — | Mesa de negociação e regras de mercado do lado da API (maior arquivo de `api/`) | Compra/venda/empréstimo/renovação na web |
| `api/exibicao.py` | ~110 linhas | Camada de exibição dos nomes e do texto corrido com acento (clubes e estádios BR, competições, títulos de tela, palavras de frase): `despachar` passa a resposta por `exibir`; chave e save seguem ASCII | Ao incluir clube/estádio novo, palavra de título ou de frase (teste: `testes/test_exibicao_texto.py`) |
| `api/competicoes.py` | — | Estaduais, séries, copas e a Copinha (`_copinha`, alvo `copinha`) — montagem e leitura pela API | Telas de Classificação/Competições |
| `api/avanco.py`, `web/src/componentes/DialogoAvanco.tsx` | — | Avançar em ritmos (jogo/semana/mês/janela/temporada). Cada semana do relato traz `tabela` (minha posição na liga, só liga) e `rodada` (placares da rodada inteira da liga ou do estadual), de `tabela_e_rodada` em `api/avanco.py` (Onda G, G1b; `test_simular_tabela_rodada.py`). No ritmo *Jogo a jogo* (Onda G, G2) o pulo para no jogo do meu clube e abre a tela da partida em modo resultado (`AbrirPartida`). O Simular (Onda G, G1a) guarda as partidas do meu clube **por semana** (alinhadas ao relato); cada jogo é clicável (`role=button`) e abre o detalhe (`ResumoPartida`) ao lado da lista no PC e embaixo no 390; acima da lista, o resumo do pulo (V/E/D e gols somados do relato); o último jogo já vem aberto | Botão *Avançar*/*Simular* |
| `api/campo.py` | — | Vaga (GOL, ZAG...) → ponto no campo, para as formações | Desenho do campo na Escalação |
| `api/navegador.py` | — | Modo navegador (versão do celular): `pedido(metodo, caminho, corpo_json)` para o Web Worker do Pyodide, sobre o mesmo `rotas.despachar`; `iniciar(pasta)` aponta o save para o IndexedDB; `medir(N)` = carreira de teste fora do save (`test_navegador.py`) | Versão do celular, medição de desempenho no navegador |
| `web/src/telas/*.tsx`, `web/src/telas/sobDemanda.ts` | 19 arquivos | Uma tela por arquivo (Painel, Elenco, Escalação, Mercado, Financas, Clube, Estatísticas, etc.); `sobDemanda.ts` carrega cada uma por `React.lazy`; `Central.tsx`: o hero do dia de jogo, os blocos e o mosaico do Painel (CSS em `estilo/central.css`, no chunk do Painel; exemplo em dev: `vitrine.html?ver=central&caso=serie\|liberta\|grupos\|mosaico`) | Ao mexer numa tela específica |
| `web/src/telas/Calendario.tsx` + `estilo/telas-calendario.css` | — | A temporada do meu clube semana a semana (`GET /api/calendario`, `dto.calendario`): estadual e 38 semanas da liga, jogos com placar depois de jogados, copas vivas (adversário quando já saiu do grupo/sorteio), janela abre/aberta/fecha e datas FIFA. Só lê o motor (`test_calendario.py`) | Ao mexer no calendário |
| `web/src/componentes/*.tsx` | 35 arquivos (`CartaoSocios.tsx`: cartão Sócios das Finanças — número, causas, seletor de preço com prévia pela curva e histórico; `POST /api/financas/mensalidade`, `dto.financas()["socios"]`; `Ajuda.tsx`: ajuda e boas-vindas; `Partida.tsx`: resumo e detalhe da partida; `JogoAoVivo.tsx`: a partida em tela, ao vivo (1º tempo, intervalo, 2º tempo) e em modo resultado (o lance a lance, que antes era o `AoVivo.tsx`); `PecasDoJogo.tsx`: as peças que ela usa; `Intervalo.tsx`: as decisões do intervalo (mentalidade e trocas); `DialogoRenovar.tsx`: renovação em lote; `Celulas.tsx`: selo de posição, selo de overall e barra de físico das listas; `Resumo.tsx`: resumo da temporada; `Escudo.tsx`: escudo SVG de cada clube pelo nome, com o mapa de `/api/escudos`; `Plantao.tsx`: boletim do modo caos; `CartaFut.tsx`, `Avatar.tsx` e `Competicao.tsx` (Pele, Chip, Emblema): peças da fase 2 do redesign, CSS em `estilo/pecas.css`, vitrine só em dev em `web/vitrine.html`) | Diálogos e peças reusáveis (Mesa, Grade, CampoTime, Ficha...) | Componente compartilhado entre telas |
| `web/src/api.ts`, `tipos.ts`, `formato.ts` | — | Cliente HTTP, tipos TS espelhando os DTOs, formatação (dinheiro, número) | Contrato front↔back |
| `web/src/motor/` (`worker.ts`, `cliente.ts`, `protocolo.ts`), `web/src/modo.ts`, `web/pages/` (`montar.mjs`, `sw.js`, `icones/`), `.github/workflows/pages.yml` | — | **Versão do celular**: motor no navegador (Pyodide num Web Worker, save no IndexedDB), PWA offline e publicação no GitHub Pages. `npm run build:pages` gera `web/dist-pages` (não versionado). Detalhes e números em `ARQUITETURA-WEB.md`, seção *Versão do celular* | Mexer no modo navegador, na PWA ou no deploy do Pages |
| `web/src/momentos.ts`, `componentes/CamadaMomentos.tsx`, `Momentos.tsx`, `momento.ts`, `estilo/momentos.css` | `api/dto.py` (`carta_do_jogador`, `titulos_novos`), `api/rotas.py` (`reforco` em `/api/mercado/propor`, `titulos` em `/api/avancar`) | **Momentos-chave (redesign FIFA 17, fase 4)**: carta do reforço (Mesa), faixa de GOL (`JogoAoVivo`, nos dois modos, só em minuto que avança 1 a 1) e taça do título (resposta do avanço). `momentos.ts` é um store de módulo leve; o desenho carrega sob demanda. Opção `momentos` (padrão ligado) em Configurações; som é só a prop `som` (mudo). Só `transform`/`opacity`, `prefers-reduced-motion` mostra o estado final | Mexer em animação de destaque ou nos dados de contratação e título |
| `web/src/componentes/JogoAoVivo.tsx`, `partida.ts`, `componentes/PecasDoJogo.tsx` (lances, ritmo do relógio, placar, barra do tempo, velocidades, lista de lances e estatísticas do apito), `estilo/telas-a.css` (`.partida-tela`), `estilo/campo2d.css`; Onda G, `docs/three-amigos/2026-12-02-onda-g-simular-partida.md` | `App.tsx` (trava o topo e as abas, esconde a tela de baixo), `atalhos.ts` | **Partida em tela (Onda G, G3b)**: o jogo ao vivo e o "Ver lance a lance" são **uma tela do jogo** (o `AoVivo.tsx` antigo saiu; o replay é o modo `resultado`) (`<section class="partida-tela">`), não uma janela: ocupa a área de conteúdo, `main` fica `hidden` e `header.topo` e `.navtopo` ficam `inert` (aba, Simular, Avançar, Jogar, Q, E e Espaço não agem) até ela fechar. Três modos: `intervalo` (ao vivo, com as decisões), `inteiro` (copa, sem intervalo) e `resultado` (partida já jogada; Esc ou Fechar volta). `AbrirPartida` (contexto em `partida.ts`) é como o cartão da partida e o Simular a abrem; o Simular fica guardado (`hidden`) por baixo. No PC o campo 2D ocupa a coluna da esquerda, com a altura limitada pela janela, e placar, controles e lances a da direita; no celular, uma coluna. Fica na entrada (extrair para `lazy` custa +2,6 KB no total, ver a ata) | Mexer na partida ao vivo, no replay ou no que trava com ela aberta |
| `web/src/componentes/Campo2D.tsx`, `web/src/campo2d.ts`, `estilo/campo2d.css` | `brasfut.py` (`r["chances"]`), `api/dto.py` (`chances_json`, `campo_no_minuto`), `api/config.py` (`campo_2d`) | **Partida 2D (fase 5)**: o campo do jogo ao vivo, pedaço lazy dentro do `JogoAoVivo` (falhou o arquivo = só a lista). Bola só no minuto de uma chance real (gol, defesa, escanteio, fora), pressão dos últimos 12 min ("jogo truncado" sem chance), ícones de cartão/lesão/troca, posse só no intervalo e no fim; sem jogadores. `campoNoMinuto` é a função pura (espelho de `dto.campo_no_minuto`), sem relógio próprio: lê o minuto do jogo. Chave `campo_2d` no menu do jogo e em Configurações; movimento reduzido, 4x e celular sem trajetória | Mexer no campo 2D ou nas chances da partida |
| `web/src/componentes/AbasTopo.tsx`, `MenuJogo.tsx`, `BarraTopo.tsx`, `web/src/navegacao.ts`, `atalhos.ts`, `estilo/telas-casca.css` | — | **A casca (redesign FIFA 17, fase 1)**: seis abas no topo com a segunda fileira de telas (`navegacao.ts` tem o mapa aba→telas), cabeçalho com diretoria e tendência, menu de três pontos (Salvar, Ajuda, Menu principal) e os atalhos Q/E/Espaço. Substituiu o `MenuLateral` e a gaveta do celular. Detalhes em `ARQUITETURA-WEB.md`, seção *Casca* | Mexer na navegação, no topo ou nos atalhos |
| `web/src/estilo/base.css` (`:root`), `telas-a/b/c.css` | — | **Pele das peças compartilhadas (redesign FIFA 17, fase 2)**: paleta azul-noite no `:root`, cantos de 4 px (`--raio*`), bloco com canto superior direito cortado (`--chanfro`, `clip-path` em `.painel`/`.cartao`), rótulos, botões, abas internas, selos e `CabecalhoTela` em Barlow Condensed (tokens `--rot-fs`, `--num-fs`, `--tela-fs`, `--bt-m-*`, `--selo-fs`, fora dos 6 degraus `--fs-*`). `@media (min-width: 2200px)` só troca valores de token. A Abertura ficou sem `blur`/`backdrop-filter` (fundo sólido + gradiente) | Mexer no visual de cartão, tabela, botão, chip ou cabeçalho de tela |
| `web/src/telas/Escalacao.tsx`, `componentes/CampoTime.tsx`, `estilo/telas-escalacao.css` | — | **Escalação (redesign FIFA 17, fase 3)**: campo grande em SVG/CSS (gramado listrado, só gradiente) com o XI na formação do motor (`x`/`y` de `api/campo.py`), uma ficha por titular (Avatar, sobrenome, vaga, overall, físico — âmbar abaixo de 70, `LIMITE_CANSADO`), reservas em linhas compactas (ordenáveis) e lista de atenção com o motivo por escrito. Em 1280x720 o XI inteiro cabe sem rolar: o título vira `so-leitor`, "time pronto" é um selo no cabeçalho do campo (só abre faixa quando pede decisão), a força do time e a barra da troca (presa) ficam no topo da coluna lateral. Troca por clique ou Tab/Enter (mesmas ações `trocar`/`inverter`); duplo clique ou *Ver ficha*/*Ficha* abre a ficha. O CSS só baixa com a tela (lazy). o `Campo.tsx` antigo saiu com a Central (o Painel usa o `MiniCampo` dela e a prévia do editor usa o `CampoTime`) | Mexer na Escalação |
| `web/src/telas/Elenco.tsx`, `Mercado.tsx`, `componentes/PainelJogador.tsx`, `estilo/painel-jogador.css` (leva o CSS de Elenco, Mercado e do painel num chunk só) | — | **Elenco e Mercado com layout próprio (redesign FIFA 17, fase 3)**: filtros por setor/posição em chips, busca por nome, linhas compactas com `Avatar`, `Situação` (jogo+mercado) só quando há o que dizer, oportunidades do Mercado (à venda, livre, pré-contrato) e, a partir de 1366 px, o `PainelJogador` ao lado (`CartaFut` grande pela `api.ficha`, sem campo novo). A `Grade` ganhou `destaqueId`/`aoSelecionar` (setas, Espaço e Enter nas linhas) sem mudar quem não usa. O CSS de cada tela vem no chunk dela. `.selo` (tons ok/atenção/crítico/info/ação/neutro) é genérico no `base.css` e também serve ao Calendário | Mexer na lista de jogadores do Elenco ou do Mercado |
| `web/src/telas/Competicoes.tsx` (`Mosaico`), `web/src/mosaico.ts`, `estilo/hub.css` (`.mosaico` e `.tile` genéricos ficam no `base.css`) | — | **Hub de Competições (redesign FIFA 17, fase 3)**: a tela abre num mosaico (direção A) com um bloco por torneio do meu clube (pele da competição, fase e se segue vivo), blocos para Classificação e Estatísticas e a lista curta dos torneios sem o meu clube; nada ganha foco sozinho (o 1º bloco é só a parada de Tab, então Espaço ainda avança a semana); setas em 2D por geometria (`mosaico.ts`, helper compartilhado que a Central adota ao entrar), Enter abre o detalhe de sempre (botão `← Mosaico` volta e devolve o foco). Só dados de `/api/competicoes` | Mexer na entrada da aba Competições |
| `web/src/estilo/telas-celular.css`, `web/src/estreita.ts` | — | Layout até 640 px (alvo 390): abas que rolam, barra fixa de ação no pé, colunas `secundaria` da `<Grade>` somem, campo em pé | Ajuste de layout no celular |
| `testes/*.py` | ~98 arquivos (`test_simular_tabela_rodada.py` cobre a posição e a rodada do relato do Simular; `test_socios.py`, `test_socios_preco.py` e `test_api_mensalidade.py` cobrem sócios e mensalidade; `desempenho.py`, `balanceamento.py`, `economia.py`, `economia_longa.py` (jogador, folha BR x Europa e compras da IA em 12+ temporadas) `deriva_overall.py` (de onde vem a variação do overall médio) e `variantes_economia.py` (mede alavancas de calibragem da economia por monkeypatch, sem mexer em regra: L1, L2a, L2b, L3, L3BR) e `liga_leve.py` (as 12 ligas de fora menores no jogo leve contra as de antes: pontos, gols e mando; gate da D3) são harness lentos, fora da suíte; `test_liga_leve.py` cobre o jogo leve (`partida_leve`, `LIGAS_LEVES`); `test_copinha.py` e `test_convocacoes.py` cobrem a Copinha e as datas FIFA) | `unittest` da stdlib, sem dependência externa. `cd testes && python -m unittest -v` (~7 min na CI, ~616 testes) | Rodar antes de qualquer PR |
| `docs/design/redesign-fifa17/` | — | Pranchas HTML do redesign FIFA 17 da web (dia de jogo, hubs, identidade das competições, celular). Decisões e fases em `docs/three-amigos/2026-11-30-redesign-fifa17.md` | Antes de mexer no visual da web |
| `docs/proxima-onda.md` | — | **Backlog da próxima onda**: o que espera decisão, o que espera exemplo do testador, o que está pronto para codar e como verificar | Antes de começar a próxima rodada |
| `.github/workflows/testes.yml` | — | CI (GitHub Actions): a cada push na `main` e em toda PR roda a suíte `unittest` e o `npm run build` da web; avisa se `web/dist` ficou velho | Ao mudar o que a suíte ou o build precisam |
| `ferramentas/orcamento_peso.py` + `web/orcamento.json` | — | **Orçamento de peso da web**: mede o gzip (nível 9) de `web/dist/assets` (JS total, CSS total e o chunk de entrada) e a soma dos `.woff2` de `web/dist/fontes` (sem gzip), e sai com código 1 se passar dos limites de `web/orcamento.json` (`js_kb`, `css_kb`, `entrada_kb`, `fontes_kb`). Roda no CI logo depois do `npm run build` e escreve o resumo em `$GITHUB_STEP_SUMMARY`. Subir limite só com motivo dito na PR | Depois de `npm run build`; ao somar dependência ou tela grande |
| `ferramentas/capturas.py` + `ferramentas/cdp_min.py` + `testes/test_capturas.py` | — | Capturas das 13 telas em 5 resoluções (Edge headless, cópia isolada) e comparação por pixel. Toda foto vai pelo CDP com viewport emulado (o `--screenshot` do Edge recorta abaixo de ~500 px e não espera a tela); só fotografa depois do cabeçalho da casca existir, repete se o arquivo sair em branco ou inválido e avisa rolagem horizontal | Antes/depois de mexer em CSS ou tela |
| `ferramentas/interacao_casca.py` + `testes/test_interacao_casca.py` | — | **Roteiro de interação da casca** (abas do topo, Q/E/Espaço, menu de três pontos, mesa e renovar, barra do pé em 390): dirige o Edge pelo CDP com tecla e mouse reais e viewport de celular emulado. Seções curtas, cada uma com navegador próprio e uma repetição se o Edge cair. Fora do CI (~2 min) | `python ferramentas/interacao_casca.py` (--secoes, --salvar) |
| `ferramentas/fumaca_telas.py` + `testes/test_fumaca_telas.py` | — | **Fumaça das 17 telas**: sobe a cópia isolada do `capturas.py`, abre cada tela no Chrome/Edge headless (`--dump-dom`) e confere que desenhou (texto que o servidor entregou e só ela mostra). Reprova chunk do `React.lazy` que não carrega. Roda no job Web do CI depois do build; o teste unitário cobre só as regras de decisão | `python ferramentas/fumaca_telas.py` (--telas, --salvar) |
| `baixar-nova-versao.bat` + `ferramentas/nova-versao.ps1` | — | Baixa a `main` já extraída em `Documents\bras2.0\<N>.0` (próximo número) e copia save, config e elencos da pasta anterior | Para atualizar a cópia local do Kauã |
| `docs/situacao-inicial.md`, `dados_clubes.SITUACAO_2026` | `brasfut.py` (`aplicar_situacao_inicial`) | **Moral e caixa iniciais dos clubes brasileiros pela realidade** (dez/2026, só carreira nova): posição e forma real (oGol) e dívida líquida (EY) viram deslocamento de moral (±10) e multiplicador do caixa; sem sorteio, sem mexer em overall, receita ou folha. O doc traz fontes, conta, tabela antes/depois e gates | Atualizar a situação dos clubes ou incluir clube (editar `SITUACAO_2026`) |
| `ferramentas/importar_elencos.py` | — | Importa elencos reais (football-data.org / API-Football) | Atualização de temporada real |
| `ferramentas/atualizar_elencos_br.py`, `docs/elencos-br-2026-12.md` | `brasfut.py` (`ELENCOS_EMBUTIDOS`) | **Elencos da Série A pela realidade** (dez/2026): plantel atual do Transfermarkt + modelo valor/idade → overall calibrado com as notas do EA FC 27 (clubes argentinos); só biblioteca padrão, cache em `ferramentas/cache/`. O doc traz fontes, método e a tabela antes/depois por clube | Atualizar os elencos brasileiros (Série B, C e D ainda não) |
| `ferramentas/elencos_desempenho.py`, `docs/elencos-serie-a-2027.md`, `docs/elencos-serie-b-2027.md`, `docs/elencos-acessos-serie-c-2027.md` | `brasfut.py` (`ELENCOS_EMBUTIDOS`) | **Elencos da Série A 2027 pelo desempenho de 2026** (etapa 1): a conta do Santos (mercado + nota do FotMob + G+A + minutos) aplicada a 19 clubes, plantel real do Transfermarkt; `coletar`/`calcular`/`aplicar` reproduzem o bloco (Santos fora). **Série B 2027** (etapa 2, `etapa2`): os mesmos 16 clubes da B com dado de 2026 + **etapa 3** (`etapa3`): os 4 acessos da C (Maringá, Ferroviária, Santa Cruz, Inter de Limeira) com elenco real do Transfermarkt e overall só por minutos e gols da Série C (FotMob), na curva do fundo da B: sem valor de mercado nem nota, nada inventado. Testes: `testes/test_elencos_serie_a_2027.py`, `testes/test_elencos_serie_b_2027.py` | Atualizar a conta ou trocar elenco de clube (editar `CLUBES`/`ETAPA1`/`ETAPA2` e rodar a ferramenta) |
| `AGENTS.md`, `.claude/agents/` (`motor`, `api-web`, `qa`, `game-design`), `docs/agentes/QUADRO.md`, `docs/MAESTRI-WORKSPACE.md`, `ferramentas/agentes-worktrees.sh`/`.ps1` | — | **Vários agentes em paralelo**: contexto único para qualquer agente, papéis com dono por área, quadro de recados, um git worktree por agente e o roteiro do workspace no Maestri | Antes de rodar mais de um agente ao mesmo tempo |
| `.github/pull_request_template.md` | — | Modelo de PR (o que muda, por que, testes, docs); convenções de branch e título no `CLAUDE.md` | Ao abrir PR |

## Índice do motor (`brasfut.py`) — por seção

Não liste as 391 funções; use `grep -n "^def \|^class " brasfut.py` para
achar o nome exato, ou abra só a faixa abaixo:

| Linhas | Seção |
|---|---|
| 1–630 | Utilitários, formações (`formacao_de`), perfis das ligas de fora (`PERFIL_LIGA_EXT`), calendário das copas (`SEMANAS_*`, `COPAS_NACIONAIS`, `SUPERCOPAS_NACIONAIS`, Intercontinental/Mundial), clubes brasileiros e sul-americanos |
| 630–870 | **Ligas sul-americanas**: `LIGAS_SUL`, `VAGAS_LIB`/`VAGAS_SULA`, `CLUBES_LIGAS_SUL` (clubes novos com nome real) |
| 870–1150 | Geração de jogador/clube (`novo_jogador`, `novo_clube`), elencos reais (`aplicar_elencos_reais`), `criar_mundo` |
| 1150–1345 | Mundo embutido (`mundo_embutido`, `aplicar_mundo`), ligas de fora, `montar_ligas_sul`, `vagas_continentais_sul` |
| 1345–1700 | Copas: `montar_copas`, **Intercontinental e Mundial** (`nova_intercontinental`, `montar_mundial`), **supercopas** (`montar_supercopas`), **copas nacionais de fora** (`montar_copas_nacionais`), Champions/Europa League, grupos continentais |
| 1700–2400 | Escalação: seleção automática (`_atribuicao_hungara`), `montar_escalacao`, `diagnostico_escalacao` |
| 2400–3500 | Táticas e **estilos da máquina** (`TATICAS`, `ESTILOS`, `estilo_de`, `tatica_do_jogo`), simulação de partida (`simular` sem pausa e o gerador `partida` com o intervalo interativo, `PARTIDA_PRONTA`), posse, moral com causa (`mexer_moral`), pênaltis |
| 3230–4240 | Classificação, clássicos, **estaduais reais** (`_formato_estadual`, `montar_estaduais`), semana de estadual (joga Supercopa/Recopa) |
| 4240–4680 | Economia semanal, manchetes, mata-mata (`jogar_fase_copa`: jogo único, campo neutro, segundo plano), `avancar_semana` |
| 4680–4790 | Mercado — transferência/empréstimo básicos, IA de mercado |
| 4788–5125 | **Sócios e mensalidade** (`SOCIOS_*` e `SOCIOS_PISO`/`SOCIOS_TETO`: todos os números da regra num bloco só; `socios_alvo`, `definir_mensalidade`, `mensalidade_nova_divisao`, `ia_mensalidade`, `socios_painel`; `economia_semanal` fecha o bloco; os eventos da base entram em `encerrar_temporada`) |
| 4790–6080 | Mercado — propostas, negociação (`Proposta`/`Resposta`), salário do livre e do veterano, agendadas, contraproposta, **pré-contrato e disputa** (`pode_precontrato`, `fechar_precontrato`, `rivais_assediam`, `disputa`, `rival_leva`) |
| 5960–6420 | Evolução de jogador (potencial, declínio, leitura do olheiro `scout`), **lista de observação** (`observar`, `observados`, `avisos_observados`, `observar_mes`), treino |
| 6734–7028 | Base: categoria de base, peneira regional, promoção |
| 7029–7550 | **Copinha** (`montar_copinha`, `jogar_fase_copinha` com sorteio próprio `_rng_copinha`, `semana_copinha` no estadual, `copinha_de_janeiro` na carreira nova, `destaques_copinha`) e **convocações** (`DATAS_FIFA`, `NAC_REAL`, `fixar_nacionalidades`, `convocar`, `liberar_convocados`, `datas_fifa` no fim de `avancar_semana`; o desfalque está em `disponivel`) |
| 7551–8020 | Teto de potencial (`teto_maximo`, `revisar_potencial`), IA (livres, investimentos, rebaixamento, premiação) |
| 8021–8685 | Diretoria (**confiança semanal**, `ia_demite_tecnicos`), opções da carreira, carreira do técnico |
| 8686–9855 | **Interface de terminal original** (`tela_elenco`, `tela_mercado`, `jogar_semana` do modo texto — não confundir com `brasfut_app.py`) |
| 9856–10748 | Estatísticas do ano, crédito, prêmios do ano, relatório e resumo de temporada (`premios_do_ano`, `campanhas_do_ano`, `titulos_da_temporada`, `apurar_temporada`, `encerrar_temporada`) |
| 11456–15801 | **Capitão** (`capitao_de`, `definir_capitao`) e **Modo Caos** (`MODOS`, `EVENTOS_CAOS` com 149 eventos `ev_*` — incluindo 12 sagas em capítulos — na liga do clube do jogador via `_liga`/`_gr`, bombas-relógio em `BOMBAS_CAOS`, 12 ondas em `ONDAS_CAOS` com `processar_ondas_caos`, `eventos_caos` chamado no fim de `avancar_semana`, `soltar_presos` na virada) |
| 12771–13273 | Save/load (`salvar` com o `.resumo` do menu, `carregar`, `migrar`), trava de save, `loop()` principal, `main()` |

`brasfut_app.py`: além dos helpers de UI (linhas 1–560), cada tela/diálogo
é uma classe (`class NomeDoDialogo(Dialogo)`) a partir da linha 566 — a
classe `Brasfut(tk.Tk)` (566–2994) é a janela principal; as demais
(`Negociar`, `Vitrine`, `Avancar`, `ResumoTemporada`...) são diálogos
modais. `main()` na linha 4531.

> **Começando uma rodada nova?** O backlog atualizado está em `docs/proxima-onda.md`.

## Status do roadmap (fonte: `docs/three-amigos/2026-09-24-rodada-de-melhorias.md`)

Decidido em reunião de alinhamento (Three Amigos) com base em 28 achados de
UX, 12 bugs confirmados e diagnóstico de game design.

**Onda 1 — concluída** (commits `107c079`, `95e33b3`, `26e90a8`):
bug do livre roubado pela IA, guard de posse único na API, limpeza de
`assumir_clube`, validade de proposta por semana absoluta, textos
mentirosos corrigidos, barra de forças comparando ataque×defesa certos,
memos exatos de desempenho (-23%/semana), layout estrutural sem corte,
acessibilidade básica, linguagem/números unificados.

**Onda 2 — concluída** (mergeada na `main` via PRs #1–#2; escopo, ordem e
decisões em `docs/three-amigos/2026-09-25-onda-2-decisoes.md`):
- ~~Tela da partida~~ — feito: `historico_meus` (10), notas sobrevivem ao
  save, `nota_soma`/`nota_j` somados, `componentes/Partida.tsx` no Painel e
  no fim do Simular (`test_partida.py`).
- ~~Tokens de CSS~~ — feito: azul = ação, dourado = conquista, âmbar =
  atenção; 6 degraus de fonte; inline só dinâmico (`test_tokens.py`).
- ~~Prêmios do ano~~ — feito: melhor (média de nota, mínimo metade das
  rodadas), artilheiro, revelação (até 21) e seleção 4-3-3 das quatro séries
  na virada; histórico `j["premios"]`, manchete e `premio_valor` no valor
  até o ano seguinte (`premios_do_ano`/`premiar_ano`, `test_premios.py`).
- ~~Confiança da diretoria~~ — feito: semanal com causa e tendência, aviso
  em 30, demissão em 15 depois do aviso, máquina demite nos marcos e a vaga
  alimenta as propostas (`test_confianca.py`).
- ~~Instruções condicionais pré-jogo~~ — feito: 46'/71', só a mentalidade,
  máquina sobe/desce um degrau aos 71' (`test_condicional.py`,
  `testes/balanceamento.py`).

**Onda 3 — em andamento** (os dois primeiros itens precisam de spike):
- ~~Intervalo interativo~~ — feito: `partida` é gerador que para aos 45'
  (`pausar_lado`), `simular` roda sem pausa; a API joga o 1º tempo antes da
  semana (`/api/avancar` com `intervalo`), `/api/partida/segundo-tempo` termina
  e guarda o resultado em `PARTIDA_PRONTA` (memória, nunca no save)
  (`test_intervalo.py`, `componentes/Intervalo.tsx`). Desde 2026-11-06 vale
  para todo jogo meu (liga, copa, estadual): `meus_jogos_ao_vivo` monta a fila
  da semana com o mando/campo que o motor usa, `PARTIDA_PRONTA` guarda um jogo
  por chave `(casa, fora, comp, semana_abs)` e o segundo tempo devolve o
  intervalo do próximo (`SESSAO.fila_ao_vivo`, `test_intervalo_todos.py`).
- ~~IA com identidade tática e rebalanceamento~~ — feito: `ESTILOS` por clube
  (`estilo_de`, escola do país), `tatica_do_jogo` ajusta um degrau pela força,
  `TATICAS` recalibradas (`test_estilos.py`).
- ~~Moral com causa e clássico com peso~~ — feito: `mexer_moral`/`anotar_moral`
  guardam `j["moral_hist"]` (5, só do meu clube), clássico dobra a moral de
  resultado (`test_moral.py`).
- ~~Entrosamento~~ — feito: `j["entros"]` (padrão 80, chegada 35, volta 60,
  +5 por jogo), `PESO_JOGO_ENTROS` em `rendimento`, entra na chave do memo do
  XI (`test_entrosamento.py`).
- Economia com escolhas, mercado disputado, olheiros. História do clube: feita (tela Clube, `dados_clubes.py` + `titulos_hist`).
- ~~Copinha e convocações~~ — feito: Copinha de 32 academias nas rodadas 1–5 do estadual
  (prêmio, taça do clube, vitrine aos destaques) e três datas FIFA (semanas 8, 24, 33) com
  23 por seleção sul-americana, desfalque na semana e `j["convocacoes"]` na ficha
  (`test_copinha.py`, `test_convocacoes.py`).

**Economia 2 — concluída** (PRs #12–#13, 2026-09-26/28): crédito do clube
(3 meses de receita, 2% ao mês, `tomar_credito`), IA só renova se couber na
folha, e sete espaços de patrocínio (`espacos_do_clube`, naming rights com
estádio de 20 mil+) com título pesando até x1,70. Harness `testes/economia.py`.

**Feedback do testador (Okumura) — 2026-09-26**: cartões (expulso sai de
campo, 2º amarelo = vermelho), mercado (acerto trava propostas, estadual
renova ofertas, livre sem revenda por 8 semanas), confiança do líder,
público com momento, renovação com idade, avisos no Painel, e a folha da IA
(contratação só se couber em 85% da receita — acabou com as "contratações
fantasmas" e com a Série D quebrando em 5 anos). Em aberto: ver as
`docs/proxima-onda.md` (notícia de gol e o exemplo das contratações
fantasmas, com o testador).

**Sócios e mensalidade — feito** (PRs #51 motor, #52 web e a do QA, 2026-11-30;
contrato aprovado em 2026-11-27): o número de sócios reage ao preço da mensalidade
(faixa de 0,5× a 2,5× a referência da série), à fase do time e aos eventos da virada
(`socios_base` com piso e teto pela torcida); a IA ajusta o preço uma vez por mês; o
controle de preço é só da web (`CartaoSocios.tsx`, `POST /api/financas/mensalidade`).
Regra para o jogador em `COMO-JOGAR.md`, seção *Sócios e mensalidade*. Harness:
`testes/economia.py` e `testes/desempenho.py` (sem regressão contra a `main`).

**Mundo — concluído** (2026-09-26): nove ligas sul-americanas (ARG 20,
URU, PAR, CHI, COL, EQU, PER, BOL, VEN) com as vagas da Libertadores e da
Sul-Americana saindo da tabela de cada país; copas nacionais de todas as
ligas de fora (jogo único, em segundo plano); Supercopa do Brasil e Recopa
numa rodada do estadual; Supercopa da UEFA e 17 supercopas nacionais na
semana 1; Copa Intercontinental todo ano (semanas 37–38) e Mundial de 32 a
cada 4 anos desde 2029 (`test_ligas_sul.py`, `test_copas_nacionais.py`,
`test_supercopas.py`, `test_mundial.py`). Semana de liga ~0,48 s.
Ponto a acompanhar: o caixa das ligas sul-americanas menores ainda cai
25–45% no primeiro ano.

**Economia — concluída** (PRs #3–#6, `docs/three-amigos/2026-09-25-economia-decisoes.md`):
extrato e informação, salário fixo pelo contrato, patrocínio como contrato e
rebalanceamento (público pela torcida, custos proporcionais, prêmio por fase
nas copas).

**Perguntas em aberto**: nenhuma. Limite de livres da IA decidido em
2026-09-25: um por clube por semana (`LIVRES_POR_CLUBE`). Cor da ação
primária decidida: azul. Histórico = 10
partidas, demissão em qualquer semana após aviso e IA também usando
instruções condicionais foram decididos em 2026-09-25.

**Pontas soltas conhecidas** (`ARQUITETURA-WEB.md`): nenhum diálogo só no
tkinter (lance a lance: a tela da partida em `componentes/JogoAoVivo.tsx`; ajuda e boas-vindas:
`componentes/Ajuda.tsx`, `GET /api/ajuda`); motor escreve sem acento (a tela acentua nomes e títulos
por `api/exibicao.py`, inclusive a frase corrida); React não tem testes (só a API tem).

## Como rodar / testar

```
iniciar-web.bat                 # jogar (sobe server.py, abre o navegador)
cd testes && python -m unittest -v   # testes (609, ~7 min no CI), sem pip/npm
python server.py --sem-abrir    # API sozinha (dev)
cd web && npm run dev           # Vite com proxy /api (dev)
cd web && npm run build         # gera web/dist (versionado)
cd web && npm run build:pages   # versao do celular em web/dist-pages (Pyodide + PWA)
cd testes && python economia.py # caixa da IA em 12 temporadas (lento)
```

O CI (`.github/workflows/testes.yml`) roda a suíte e o build em toda PR; os
harness lentos (`balanceamento.py`, `desempenho.py`) continuam só locais.

## Como manter este mapa

- Terminou uma feature/fix que fecha um item da Onda 1/2/3? Mova o item
  para "concluída" com o número do commit, igual foi feito acima.
- Mexeu numa faixa de linha grande o suficiente para mudar a seção do
  índice do motor? Ajuste a linha inicial/final daquela linha da tabela.
- Criou um arquivo novo (tela, componente, módulo em `api/`)? Uma linha na
  tabela de "Mapa de arquivos".
- Decisão nova de arquitetura ou de roadmap? Isso vai em
  `ARQUITETURA-WEB.md` ou em uma nova ata de `docs/three-amigos/` — este
  mapa só referencia, não duplica.
- Nunca regenere o arquivo inteiro relendo o projeto do zero: edite só a
  seção que mudou.
