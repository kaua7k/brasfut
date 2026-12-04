# BRASFUT no navegador — arquitetura

Documento de trabalho da migração da janela tkinter para uma interface web.
Não é manual de jogo (esse é o `COMO-JOGAR.md`): é o mapa para quem vai
continuar migrando as telas.

## O desenho em uma frase

O motor não mudou. `brasfut.py` continua sendo o jogo inteiro e continua sem
saber que existe interface. O que entrou foi uma casca de três camadas entre
ele e o navegador.

```
brasfut.py            o jogo. Um dict G, nenhuma regra de tela.
  |
  +-- api/sessao.py   segura o G vivo no processo, salva, e é o único dono do cadeado
  +-- api/dto.py      traduz G no que UMA tela precisa. Uma função por tela.
  +-- api/mercado.py  o Mercado e as mesas de negociação (maior que o resto junto)
  +-- api/competicoes.py  estaduais, séries e copas com rodadas e chaveamento
  +-- api/avanco.py   avançar em ritmos: jogo, semana, mês, janela, temporada
  +-- api/campo.py    vaga (GOL, ZAG, LAT...) -> ponto no campo. Vale para as 6 formações.
  +-- api/rotas.py    URL -> função. Zero regra de jogo aqui dentro.
  |
server.py             http.server da stdlib. Serve a API e o web/dist.
  |
web/                  React + TypeScript (Vite). Só desenha.
```

Duas regras que sustentam o resto:

1. **A tela nunca recebe `G` cru.** O save passa de 2 MB e quase nada dele
   interessa a uma tela; pior, mandar o mundo aberto faria o React
   reimplementar regra do motor para saber o que exibir. Cada tela tem o seu
   DTO: o motor decide, o `dto.py` traduz, o React desenha.
2. **Toda ação devolve a tela já recalculada pelo servidor.** O React nunca
   tenta adivinhar sozinho o que mudou depois de avançar a semana. É o que
   mantém os vários pontos da interface dando o mesmo veredito — a mesma razão
   pela qual `diagnostico_escalacao` existe no motor.

## Como rodar

**Jogando** (não precisa de Node):

    iniciar-web.bat

Sobe o servidor Python e abre o navegador em `http://127.0.0.1:8770`.

> Um BRASFUT por pasta. Janela, navegador e terminal gravam no mesmo
> `brasfut_save.json`; o segundo a abrir recusa com um aviso (ver *Trava do
> save*).

**Testando** (sem Node, sem pip):

    cd testes && python -m unittest -v

Uns 20 s. Ver *Testes* abaixo.

**Desenvolvendo** (duas janelas):

    python server.py --sem-abrir      # API no 8770
    cd web && npm run dev             # Vite no 5173, com proxy do /api

**Publicando uma mudança de interface:**

    cd web && npm run build           # gera web/dist, que o server.py serve

O `web/dist` é versionado de propósito: quem só quer jogar não precisa ter
Node instalado.

## Decisões e o porquê

**`http.server` da stdlib, não FastAPI/Flask.** O jogo inteiro é "sem
dependências externas" — é o que deixa o `build-windows.bat` empacotar tudo num
`.exe` só e o que faz o `iniciar.bat` funcionar em qualquer Python. Custou umas
120 linhas de roteamento na mão; comprou a promessa de volta.

**Ouve só em `127.0.0.1`.** É um jogo de uma pessoa na própria máquina, não um
servidor. Não há login nem sessão por usuário, e isso é de propósito.

**Fontes hospedadas localmente** (`web/public/fontes/`, 114 KB de woff2). Manrope
(corpo) e Barlow Condensed (títulos, abas e números; pesos 600 e 700, subconjuntos
latin e latin-ext, com a licença OFL e o `LEIAME.txt` de origem na mesma pasta)
vêm do design. A Barlow Condensed substituiu a Space Grotesk na fase 1 do redesign
FIFA 17. Buscá-las no Google a cada abertura quebraria o jogo offline. O orçamento
de peso (`web/orcamento.json`, `fontes_kb`) limita a soma dos woff2.

**Uma sessão só, com cadeado.** O navegador abre várias conexões em paralelo;
sem o `threading.RLock` de `api/sessao.py`, dois pedidos de avançar semana
jogariam a rodada duas vezes.

**O aviso de time quebrado mora na tela, não na API.** `POST /api/avancar` com
diagnóstico crítico não avança: devolve o texto do aviso e espera um segundo
pedido com `confirmar: true`. A regra de deixar o usuário ver o estrago antes
de entrar em campo vem da janela tkinter e se perderia se a API simplesmente
obedecesse.

**Demissão virou pendência.** No tkinter, `eng.trocar_de_clube` abria um
diálogo modal. Aqui o hook grava uma pendência na sessão e a próxima leitura da
tela conta que há uma escolha travando o jogo. As ofertas seguem a regra do
motor (4 clubes das Séries B/C/D entre os 30 de maior reputação, nunca o que
demitiu), mais *encerrar a carreira*. A pendência vai no save
(`G["pendencia_web"]`), sai quando o clube é escolhido, e `POST /api/avancar`
recusa andar enquanto ela existir.

> Erro que passou numa leva anterior: a pendência nunca era limpa e as ofertas
> eram os 12 maiores clubes do mundo (inclusive o que demitiu). Resultado: a
> janela de demissão voltava a cada semana. O teste parou em "a janela abre" e
> não seguiu até "escolhi o clube e o jogo continua" — `testa_virada.py` agora
> faz esse caminho inteiro com a demissão forçada.

**A virada do ano espera o clique.** `eng.VIRADA_MANUAL = True` (só a web liga):
a semana 38 encerra a temporada e para — topo "Temporada N encerrada", botão
*Começar o ano N+1*, prévia do resumo pelo Painel (`GET /api/resumo`, que usa
`apurar_temporada`, só leitura). O clique aplica a virada e devolve o resumo
completo, que abre antes de tudo (antes até da janela de demissão, porque é ele
que explica a demissão). A pré-temporada continua existindo — mercado aberto,
renovar contrato vencido — e o botão dela virou *Começar o estadual*, com os
avisos do tkinter (quem sai de graça, elenco curto, base pronta). O resumo do
último ano fica no Painel durante a pré-temporada. Terminal e tkinter continuam
virando na mesma chamada.

## O que já migrou

**As 12 telas**: Painel, Elenco, Base, Treino, Escalação, Classificação,
Copas, Mercado, Finanças, Estádio, Infraestrutura e Notícias. A janela tkinter
continua funcionando e continua sendo o único lugar de alguns diálogos (ver
Pontas soltas).

**Escalação.** A troca é em dois cliques explícitos e só então o botão
*Trocar*: titular + reserva (um sai, o outro entra) ou dois titulares
(`POST /api/escalacao/inverter`, trocam de lugar). Marca-se pelo disco do
campo ou pela linha da lista (titulares em roxo, `--titular`). Na mesma vaga
a troca é de lado no campo (a ordem do XI decide quem fica em cima); em vagas
diferentes depende do motor aceitar vaga fixada — enquanto
`eng.vagas_manuais` não existir, a API recusa com o motivo e a tela avisa
antes (`troca_entre_vagas`). A rota já grava `c["vagas_manuais"]` (lista de
`[pid, vaga]` do XI inteiro) para quando o motor ler. Trocar alguém desliga a
alavanca automática, e o recado diz isso. O disco mostra o overall. Leiaute:
campo + lista primeiro, uma barra só com alavanca, formação, *Editar
formação*, *Tática* (mentalidade e plano de jogo, recolhidos) e *Montar
melhor time*. O XI
sai do mesmo `diagnostico_escalacao` do Painel — as duas telas mostram sempre
o mesmo time. O botão da faixa do Painel e o aviso de *time quebrado* ao
avançar levam direto à Escalação.

Decisões de formação (tomadas com um agente de UX, princípios Certainty /
Fluency / Meaning / Forgiveness):

- **Mentalidade nunca remonta o XI** — só mexe nos multiplicadores.
- **Formação no Manual mantém os mesmos 11** e só reorganiza as vagas; no
  Automático a máquina remonta. Quem mudou de vaga pisca no campo e ganha o
  selo *nova vaga* na lista (texto, não só cor).
- **Toda troca de formação tem Desfazer** por 8 s no recado do topo
  (`POST /api/escalacao/desfazer`). O retrato vive em `SESSAO.desfazer_esquema`
  e morre na próxima mexida no time ou ao avançar a semana.
- **Formação personalizada**: botão *Editar formação* transforma o campo numa
  prancheta com −/+ por linha (ZAG 1–5, LAT 0–2, VOL 0–4, MEI 0–5, ATA 0–4,
  total 10), prévia ao vivo sem gravar (`POST /api/escalacao/previa`, 300 ms de
  respiro), Aplicar/Cancelar, Esc cancela com confirmação leve. Steppers e não
  arrastar: funcionam no teclado, no toque e no leitor de tela. Um slot só por
  clube (`c["formacao_custom"]`); contagem igual à de uma pronta vira a pronta.
- **"Limite do elenco"** em vez de *time quebrado* quando a formação pede uma
  posição que o elenco não tem apta (o caso real: zero laterais). O nível não
  baixa — 57% é rendimento real —, mas a faixa diz a causa, avisa que o
  automático já fez o melhor possível e oferece a melhor formação pronta que
  resolve, com ataque/defesa calculados pelo servidor, mais o atalho para o
  Mercado. A classificação mora no motor (`estrutural` no diagnóstico), então
  Painel, Escalação e aviso de avançar dizem o mesmo.
- O select agrupa por linha de defesa (Linha de 4 / 3 / 5), mostra a contagem
  de cada esquema e marca os *sem laterais*.

**Formações no motor.** Eram 6, agora são 18 distintas por contagem (o motor só
enxerga contagem por vaga, então 3-4-1-2 e 3-5-2 seriam o mesmo esquema). Dois
erros antigos corrigidos junto: o 4-5-1 somava **12** jogadores, e o 5-3-2 tinha
a contagem de um 5-4-1 (que agora existe com o próprio nome; o 5-3-2 virou
3 ZAG + 2 LAT + 3 VOL + 2 ATA). Todo lugar do motor que decidia vagas lê agora
`formacao_de(c)`, que também entende a personalizada. Clubes da máquina
continuam no 4-4-2.

**Treino.** Os seis regimes viram cartões clicáveis com evolução, físico e
lesão já julgados pelo servidor (lesão subindo é vermelho). O treino
individual para no primeiro nome que o CT não comporta e conta o porquê. O
botão *Treino individual* da Base usa a mesma rota.

**Estádio.** Preço do ingresso e obra de ampliação. A prévia da obra é só
leitura; quem cobra é o servidor, que refaz a conta e pede confirmação.

**Mercado.** Quatro abas visíveis (Comprar, Empréstimos, Agentes livres, Vender —
antes *Minha vitrine*). A aba Vender junta quem está à venda, as propostas da semana (aceitar /
recusar em lote, com confirmação) e os acertos feitos com a janela fechada
(cancelar). Diálogos migrados:

- **Mesa de negociação** (`componentes/Mesa.tsx`) — compra, empréstimo e
  renovação num componente só. A cada mexida o servidor relê a proposta e
  devolve o semáforo do outro lado (`POST /api/mercado/mesa`); o envio vai
  inteiro (`POST /api/mercado/propor`) e o motor decide.
  **Mudança de regra:** as 3 tentativas por mesa agora vivem na sessão e valem
  pela semana. No tkinter o contador morava no diálogo: fechar e reabrir zerava,
  inclusive a mesa que o outro lado tinha encerrado por proposta ofensiva.
- **Taxa de empréstimo.** O motor cobra taxa quando a conta do dono passa de
  100% do salário (`taxa_emprestimo`), mas o diálogo tkinter nunca a enviava — o
  empréstimo desses jogadores era impossível pela janela. A mesa web mostra a
  taxa e a manda junto.
- **Pôr à venda / reprecificar** em lote (`DialogoVitrine.tsx`) com os
  percentuais do valor de mercado calculados no servidor e ajuste por linha.
- **Ceder por empréstimo** (`DialogoCeder.tsx`): uma linha por par
  jogador/clube, já com a melhor de cada um marcada. O percentual é relido do
  motor na hora de ceder, nunca aceito do cliente.
- **Renovar**: a mesa de renovação, uma por vez quando há vários marcados.
- A **ficha** aberta no Mercado traz *Negociar* / *Pedir emprestado* junto.

Os botões *Pôr à venda*, *Ceder empréstimo* e *Renovar* do Elenco abrem esses
mesmos diálogos, e a resposta traz de volta a tela de quem pediu (Elenco ou
Mercado).

**Competições** (item *Competições* do menu, antigo *Copas*; o hash continua
`#copas`). Cada torneio com a profundidade que tem: pontos corridos mostra a
tabela inteira, o navegador de rodadas (abre na próxima) e a faixa *Seus
jogos* com placar e V/E/D; mata-mata mostra fase por fase com ida, volta,
agregado e pênaltis, a próxima fase já sorteada e as que faltam, e numa frase
onde o seu clube está ("Vivo. Segunda fase contra Fluminense na semana 4, ida
fora"). Para isso o motor passou a guardar o que antes descartava:

- `liga["resultados"]` e `est["resultados"]`: o placar de cada rodada (antes
  só a última, em `ultimos`).
- `cp["historico"]`: existia no save mas nunca era preenchido. Agora cada fase
  jogada entra com os confrontos.
- `cp["sorteio"]`: **o sorteio da fase seguinte sai quando a anterior acaba**,
  e não mais na hora do jogo (`sortear_confrontos` / `sorteio_da_copa`). Com
  isso o Painel mostra o adversário da copa em vez de "definido no sorteio".
  Save antigo ganha o sorteio na primeira leitura; rodadas e fases jogadas
  antes da mudança aparecem como "sem registro", sem placar inventado.

**Simular.** Botão *Simular…* ao lado de *Avançar semana* (que continua sendo
uma semana só, para nunca pular meio ano por engano). Ritmos: jogo a jogo (até
o próximo jogo do seu clube), 1 semana, 1 mês, até a janela abrir/fechar e a
temporada toda, com as paradas da janela tkinter (lesão de titular, janela,
proposta, time quebrado). O navegador roda o laço uma semana por pedido
(`POST /api/avancar` com `paradas` e `leve`), então a barra anda, o relato de
cada semana aparece na hora e *Parar* vale no fim da semana. Quem diz quantas
semanas cada opção cobre e por que parar é o servidor (`api/avanco.py`).

**Correções desta leva.** Barra de ações das listas (Mercado, Elenco, Base,
Treino) presa no rodapé com `position: sticky` — antes ficava depois do último
dos 60 jogadores; `overflow: clip` no painel porque `hidden` anula o sticky.
Mesa de negociação: depois do sim o formulário sai e fica só o cartão do
negócio fechado. Com a janela fechada, quem tem acerto agendado aparece
*acertado* na lista e a mesa não reabre (antes dava para agendar o mesmo
reforço duas vezes). E um bug que derrubava a tela inteira: no Chromium novo
`scrollIntoView()` devolve uma Promise, e um `useEffect(() => ref.scrollIntoView())`
sem chaves entregava essa Promise ao React como função de limpeza. **Regra:
efeito de uma linha sempre com chaves.**

**Estaduais reais.** Acabou o turno único de 7 rodadas (`RODADAS_ESTADUAL`
saiu). Cada estadual tem o formato da vida real, em `FORMATOS_ESTADUAL`
(brasfut.py): primeira fase (`turno`, `returno` ou `cruzado` — grupos em que
cada clube enfrenta os dos outros grupos) e mata-mata até a final em ida e
volta. Paulistão com 4 grupos cruzados e quartas dentro do grupo; Carioca com
Taça Guanabara e semifinal; Copa do Nordeste com 2 grupos cruzados. Mata-mata
de jogo único é na casa de quem fez melhor campanha; empate vai para os
pênaltis, sem gol fora. Estado com poucos clubes cai num formato menor
(`_formato_estadual`). Na tela, a Competições mostra os grupos, a primeira
fase como pontos corridos e o mata-mata por cima (`_estadual` em
`api/competicoes.py`), com a frase da campanha (`campanha_estadual`). Quem
pergunta se o estadual acabou usa `estadual_terminado(est)`, não mais
`est["campeao"]`.

**Verba para contratar e contraproposta.** O caixa deixou de ser o limite de
compra. Do caixa sai uma reserva de `RESERVA_MESES` (3) meses de folha e
custos, sem contar receita (`reserva_custos`); o que sobra é a verba
(`verba_contratacao`). O salário do reforço entra na reserva antes do passe,
então a mesa de negociação recusa pela verba *com* o salário proposto. Painel,
Finanças (bloco `mensal`: receitas, folha, estrutura, saldo e quanto tempo o
caixa aguenta no vermelho) e Mercado mostram a mesma verba. O Painel ganhou o
aviso de **contratos acabando** (último ano ou vencido), com os ids indo para
a fila de renovação. A aba *Minha vitrine* virou **Vender**, e com uma única
proposta marcada dá para mandar **contraproposta** (`POST
/api/mercado/propostas/contra`, `eng.contraproposta`): um número limitado por
oferta por semana (`contrapropostas_restantes`), depois a oferta fica como
está.

**Ordenar listas.** Clicar no cabeçalho de uma coluna da `<Grade>` ordena:
número do maior para o menor, texto de A a Z; o segundo clique inverte e o
terceiro volta à ordem do servidor. A chave sai do texto da célula
(`chaveDeOrdem`: "R$ 1.20 mi", "450 mil", "65%", "3 ano(s)"; posição na ordem
do campo, GOL→ATA), então toda coluna já nasce ordenável. Na coluna, `ordem`
só é preciso quando o texto engana (`null` desliga); `ordenavel={false}`
desliga a grade inteira (tabela de campeonato), `memoria` guarda a escolha no
navegador e `aoMarcarTodos` põe a caixa de marcar todos no cabeçalho. Vale
para Mercado, Elenco, Base e Treino.

## Versão 2.5: carreira e mundo

**Menu principal** (`telas/Abertura.tsx`): Iniciar, Configurações e Sobre.
Iniciar leva a *Continuar* (o menu já diz treinador, clube e temporada do
save, lidos por `GET /api/estado` sem adotar o mundo) ou a *Carreira nova*,
que pede o nome do treinador e as opções da carreira antes de criar o mundo.
A escolha de clube mostra as quatro séries.

**Opções da carreira** ficam no save, em `G["opcoes"]` (`opcoes_carreira`,
`definir_opcoes_carreira` no motor): `dificuldade` (`DIFICULDADES`: risco de
demissão e caixa do primeiro clube), `sem_demissao` (`avaliar_diretoria`
nunca demite) e `investidor` (`APORTE_INVESTIDOR` por série, aplicado em
`comecar_no_clube`). Save antigo joga com `OPCOES_PADRAO`, que é o jogo de
sempre. **Configurações** globais (escala da interface, reduzir animações e os
padrões da carreira nova) moram fora do save, em `brasfut_config.json`
(`api/config.py`, `GET/POST /api/config`); só chaves conhecidas são gravadas.

**Carreira do treinador** (bloco CARREIRA DO TREINADOR em brasfut.py):
- `G["tecnico_rep"]` (1–99) anda com meta cumprida (+6) ou não (−5),
  acesso/rebaixamento e títulos (`PESO_TITULO`). Save antigo começa em
  35 + 3 por temporada de histórico, até 70.
- `G["carreira"]`: uma passagem por clube com jogos, V/E/D, gols, títulos e
  marcos. **Toda troca de clube passa por `assumir_clube`**, que fecha a
  passagem com o motivo da saída; título de qualquer clube passa por
  `dar_titulo`, e jogo do meu clube por `contar_jogo_na_carreira` (dentro de
  `registrar_placar`). Não troque `G["clube"]` na mão.
- **Propostas de emprego**: `sondar_treinador` roda uma vez por mês no
  Brasileirão. Chance maior com o time em cima da meta e reputação alta;
  time afundando (6+ posições abaixo da meta) não atrai ninguém. Quem liga
  cabe em `max(rep + 8, rep do clube atual + 6)`. Valem 4 semanas, até 3 de
  uma vez; `POST /api/carreira/proposta` aceita ou recusa.
- **Pedir demissão** (`POST /api/carreira/demitir`) vira a mesma pendência
  da demissão, com `saida: "pediu demissao"` e ofertas de
  `ofertas_ao_demissionario`. A demissão pela diretoria segue a regra antiga.
- Tela **Carreira** (`telas/Carreira.tsx`, `GET /api/carreira`): reputação,
  sala de troféus somada, cada passagem e o botão de pedir demissão (com
  segundo clique).

**Pelo mundo** (`G["feed"]`, bloco PELO MUNDO): `manchete()` registra goleada
(4+ gols), zebra (20+ de reputação), troca de líder das Séries A e B, grande
brasileiro eliminado, título de qualquer clube, contratação de R$ 8 mi ou
mais e lesão de 4+ semanas de craque (78+). No máximo 4 manchetes de
resultado por semana (as maiores). Nenhuma manchete inventa fato: tudo sai de
algo que o motor decidiu. Aparece no Painel (*Pelo mundo*) e na aba de
Notícias.

**Lesões**: `RISCO_LESAO_JOGO` 0.026 → 0.015 e `SEMANAS_LESAO` com lesão
longa rara. Média de lesionados por clube da Série A caiu de 0,81 para 0,29.

**Libertadores e Sul-Americana com fase de grupos** (bloco FASE DE GRUPOS):
32 clubes em cada (8 brasileiros + 24 estrangeiros; mundo sem estrangeiros
bastantes completa a Sul-Americana com brasileiros), 8 grupos de 4 sorteados
por potes de reputação evitando compatriotas, 6 rodadas em `SEMANAS_GRUPOS`.
Cada grupo é uma mini-liga (`registrar`/`classificacao` das séries). Durante
os grupos os 32 estão em `cp["vivos"]` e `sorteio_da_copa` devolve vazio;
`fechar_grupos` (fim da semana 16) transforma o resultado no mata-mata de
sempre: Libertadores com 1º e 2º nas oitavas e o 3º no playoff da
Sul-Americana; Sul-Americana com 2º x 3º da Libertadores no playoff e o 1º
esperando em `cp["espera"]` até entrar nas oitavas. Quem pergunta pelo estado
da copa usa `fase_da_copa`, `vivo_na_copa`, `proxima_semana_copa` e
`jogo_de_grupo` — `nome_fase(len(vivos))` erra durante os grupos e o
playoff. Vitória de brasileiro nos grupos paga `PREMIO_VITORIA_GRUPO`. Save
antigo termina a temporada corrente no formato velho, ganha os 16 clubes
estrangeiros novos em `migrar` e pega os grupos na virada.

**Europa e elencos reais de fora.** `ferramentas/importar_elencos.py` baixa
da football-data.org (chave em `FOOTBALL_DATA_KEY`, no `.env`, fora do git)
as 5 grandes ligas, a Libertadores e o Santos, e gera `dados_mundo.py`
(embutido em base64, como os elencos brasileiros; quem joga não precisa de
internet). A API não dá nota: o ovr sai da reputação do clube (classificação
da temporada anterior), da idade e de uma variação fixa por nome; craques têm
nota estimada em `ferramentas/notas_manuais.json`. Quem já estava no jogo
mantém a nota. Cache das respostas em `ferramentas/cache/` (fora do git);
`--baixar` busca de novo.

No motor (bloco O RESTO DO MUNDO): **as ligas de fora são jogáveis**. O
clube tem `divisao` igual ao código da liga (`ENG`, `ESP`, `GER`, `ITA`,
`FRA`, `POR`, `NED`, `USA`, `SAU`) e a liga mora em `G["ligas"]` ao lado das
séries — `ligas_ext(G)` devolve só as de fora, e `nome_da_liga(G, div)` o
nome para qualquer texto (nunca escreva "Serie %s" direto). Com isso o clube
entra na economia, no mercado (compra e vende com o Brasil), na base e nas
propostas de emprego, e o técnico pode escolhê-lo na carreira nova. Cada liga
tem `PERFIL_LIGA_EXT`: TV (calibrada para saldo semanal pouco acima de zero,
como nas séries), premiação, caixa inicial, peso no valor e teto de evolução
— injetados em `TV`/`PREMIO`/`PESO_DIVISAO`/`TETO_CREDIVEL` por
`perfil_liga`. Só é brasileiro quem `brasileiro(c)`: estadual e Copa do
Brasil ficam para as séries. Jogos das ligas de fora usam comp `"liga"` (a
suspensão bate com o diagnóstico) e o expoente europeu vem da divisão do
mandante. Sem acesso/rebaixamento lá fora: objetivo vira "fugir das últimas
posições" e a tabela não pinta zona de queda. Na virada só as séries são
remontadas; as de fora passam por `fechar_ligas_ext` (campeão e
`class_ext_anterior`). Save antigo com `G["ligas_ext"]` tem as ligas movidas
para `G["ligas"]` e os clubes viram divisão em `migrar`. Mundo novo recebe tudo (`aplicar_mundo(sul=True)`);
save antigo recebe só as ligas europeias em `migrar`, sem trocar elenco
sul-americano nem brasileiro. Competições e Classificação listam as ligas
como `ext:ENG`, `ext:ESP`... A temporada simulada ficou ~40% mais lenta e o
save de mundo novo tem ~5 MB. MLS e liga saudita vêm da API-Football
(`API_FOOTBALL_KEY`, `LIGAS_AF` no importador): o plano grátis só abre
2022–2024, então clubes e classificação são de 2024 e o elenco
(`/players/squads`) é o atual. São ~51 pedidos (limite de 100 por dia). A MLS
tem 29 clubes e joga só o turno (`nova_liga_ext`). `notas_manuais.json`
aceita `{"ovr": 80, "pos": "ATA"}` para corrigir posição genérica.

**Copas europeias e clubes novos.** Entraram Liga Portugal e Eredivisie (7
ligas), os clubes da Champions fora delas (`c["europeu"]`, sem liga, elenco
real por `/teams/{id}`) e os 15 sul-americanos da Libertadores real que o jogo
não tinha (`sul_novos`, reputação por país; entram na disputa das vagas das
copas sul-americanas pela reputação). Champions e Europa League
(`montar_copas_europeias`) usam o formato de 2024: fase de liga de 36 em
`SEMANAS_FASE_LIGA` (um "grupo" único, mesma máquina da fase de grupos, com
`cp["formato"] = "suico"`; o sorteio é simplificado: 8 rodadas do rodízio,
sem potes), 1º–8º esperando nas oitavas, 9º–24º no playoff, e o mata-mata da
Sul-Americana em `SEMANAS_EURO`. Primeiro ano: os 36 reais da Champions.
Depois: `VAGAS_CHAMPIONS` por liga pela classificação anterior
(`class_ext_anterior`), o campeão, os europeus sem liga e o resto completado
por posição intercalada entre as ligas; a Europa League pega os 36 seguintes.
Jogos de ligas e copas europeias usam `EXP_FORCA_EUROPA` (3.4): com o 2.20
brasileiro o City fazia 65 pontos e o LASK ganhava a Champions. Temporada
simulada ~15 s.

**Inflação de notas (corrigida).** O mundo caminhava para 99: em 8
temporadas simuladas o número de jogadores 90+ ia de 6 para 453. Quatro
causas: `teto_maximo` devolvia `max(limite, ovr + 2)` (quem batia no teto
ganhava 2 de folga todo mês — uma catraca com `estourar_teto`), a loteria de
`sortear_potencial` dava joia 97–99 a cada ~17 garotos de academia boa, a base
crescia como quem joga tudo (`PISO_BASE`, era 1.0) e o garoto de base ganhava
revisão de teto sem jogar. Hoje: revisão/estouro só até `TETO_REVISAO` (91),
joia rara com teto 96, base a 0.72 e sem revisão. Save antigo passa uma vez por
`corrigir_inflacao` (percentil a percentil contra `CURVA_SAUDAVEL`, só para
baixo). `test_balanco.py` segura as regras. Livres: `contratar_livres_ia`
(semanal) leva os melhores para quem os teria de titular e paga o salário — a
IA antiga pegava livre ao acaso e `limpar_livres` guardava justamente os
melhores, que ninguém contratava.

**Partida com o XI escalado.** `simular` usava `montar_escalacao` para os dois
lados: o time manual do técnico nunca entrava em campo. Agora usa
`escalacao_valida` (a máquina segue no automático), e `atribuir_vagas` aceita
as vagas fixadas pela troca entre titulares (`vagas_manuais`).

**Base: peneira, faixa que estreita, revelações.** Aba *Peneira* na Base: região
(`REGIOES_PENEIRA`: talento, posições típicas, custo semanal) e posição
opcional; a cada `PENEIRA_A_CADA` semanas chegam candidatos que esperam
`CANDIDATO_VALE` semanas (`POST /api/base/peneira`, `/api/base/candidato`). Só o
clube do jogador usa. `j["obs"]` conta os meses que o clube observa o jogador
e aperta a margem de `scout()` (EA FC / Football Manager). `c["revelados"]`
guarda quem subiu (aba *Revelações*). Pesquisa de referências (FM, EA FC,
Brasfoot, Hattrick, Top Eleven) e próximos passos possíveis: olheiro de base
contratável, dia da safra como evento, empréstimo de desenvolvimento, Copinha
sub-20, assédio a garotos, mentor.

**Casca.** O endereço guarda a tela no hash (`/#elenco`): F5 não volta ao
Painel, e agora o Voltar/Avançar do navegador também troca de tela.
Marcações nas grades usam `alternarMarca` com setter funcional (dois cliques
rápidos não se apagam) e zeram quando a tela volta do servidor, para nenhuma
ação em lote apontar para quem já saiu. `[hidden]` ganhou `display:none
!important` e `.tela > *` não encolhe — era isso que cortava a lista do Elenco
sem dar scroll.

## Rodada de melhorias (Onda 1)

Decisões em `docs/three-amigos/2026-09-24-rodada-de-melhorias.md`.

**Regras que o jogo desobedecia.**
- **Agente livre assina na hora**, com a janela aberta ou fechada, para quem
  fechar primeiro — técnico ou IA (`assina_na_hora`). Antes o acerto do técnico
  ficava agendado e a IA levava o jogador na semana seguinte. Quem tem acerto
  agendado (`presos_em_acerto`) não é contratado por ninguém; acerto com livre
  de save antigo se cumpre na próxima semana (`executar_agendadas`).
- **Guard de posse na API** (`_exigir_posse` em `api/rotas.py`): rescindir,
  tirar da vitrine, subir e liberar da base, chamar de volta e treino
  individual só aceitam jogador do meu clube; um id alheio devolve 400 com o
  nome e nada muda. Dava para rescindir jogador de rival descontando a multa
  do caixa dele.
- **Troca de clube limpa o clube antigo** (`largar_clube`, chamada por
  `assumir_clube`): vagas fixadas, treino individual, peneira e candidatos.
- **Prazo em semanas absolutas** (`G["semana_abs"]`, `semana_absoluta`):
  `G["semana"]` fica em 0 o estadual inteiro, e a proposta de 6 semanas feita
  na virada durava ~20. Proposta de emprego e candidato da peneira guardam
  `vence`; `migrar_prazos` converte save antigo.
- **Barra de forças** compara o duelo que a partida joga: meu ataque x defesa
  dele e minha defesa x ataque dele, os dois com o XI da competição do jogo.
- **Textos**: nome da liga em vez de "Serie ENG" (`liga_do_resumo`); a Série D
  não rebaixa (`tem_rebaixamento`, e a diretoria deixou de somar risco de
  queda na D); `scout` devolve "~75" (a tela já escreve "teto"); "nas
  quartas"; empréstimo de livre diz o motivo; corpo que não é objeto JSON,
  `alvo`, `contagem` e id de ficha malformados viram 400.

`testes/test_regras.py` tem um teste por critério de aceite.

**Desempenho sem mudar o jogo.** `atribuir_vagas` ganhou um memo exato
(`_MEMO_VAGAS`): a chave leva formação, vagas fixadas e, de cada titular na
ordem do XI, posição, overall, condição, forma e moral — tudo o que
`rendimento()` lê. Acerta quando o mesmo XI é medido de novo no mesmo estado
(posse, forças do primeiro tempo, diagnóstico). `montar_escalacao` e
`atribuir_vagas` calculam a linha de notas uma vez por posição, não uma vez
por vaga repetida. Um memo de `forcas_de` foi testado e saiu: a fadiga muda a
condição a cada período e ele quase nunca acertava. Ficou de fora de
propósito: tirar a semana do `esc_stamp` (muda a regra do rodízio) e gravar o
save em thread (mais lento e com risco de corromper).

`testes/desempenho.py` é o gate: 3 seeds x 20 semanas pelo mesmo caminho da
tela, sha256 do mundo inteiro, do log e dos jogos a cada semana (`--gravar`
na versão de referência, `--comparar` depois). Rode com `PYTHONHASHSEED=0` e
intercale referência e versão nova: o tempo entre execuções varia ~20% na
mesma máquina. Medido nesta leva: motor −25% (39,3 s → 29,6 s nas 60
semanas), pedido inteiro −19%, saída idêntica.

**Interface: layout, acessibilidade e linguagem.**
- *Topo*: os chips somem por classe (`chip-elenco` em 1440px, `chip-folha`
  em 1320px), nunca o Caixa nem a Verba. O `nth-of-type` contava escudo e
  título e escondia justamente o CAIXA em 1320px. O subtítulo (com a semana)
  quebra em duas linhas antes de cortar.
- *Uma rolagem por página*: o Painel tem altura natural (`.corpo` rola, as
  colunas não); acabou o cartão rolando por dentro e as Notícias vazando por
  cima do Pelo mundo. `.tela` perdeu o padding de baixo (o sticky conta a
  partir dele e a barra de ações presa ficava 24px acima do rodapé, com linhas
  passando por baixo); o respiro veio para o `::after`.
- *Grade*: largura mínima somada das colunas; abaixo dela a grade rola de lado
  dentro dela. Linha que abre ficha é focável e abre com Enter, e o texto diz
  "duplo clique (ou Enter)", que é o gesto de verdade.
- *Finanças*: `.linha-valor` em grade de duas colunas; a linha do saldo usa
  `total`, não `destaque` (que é o cartão do Painel e entortava a linha).
- *Acessibilidade*: zona da tabela com forma e texto (`componentes/Zona.tsx`,
  `zona_texto` vindo de `dto.rotulo_zona`) e legenda; legenda das cores de
  nome (`LegendaCores`); menu só de ícones com `aria-label`/`title`; todo
  botão desabilitado diz o motivo (`porque()` em `web/src/motivo.ts`); borda
  de controle `--borda-controle` (3,3:1); `prefers-reduced-motion` vale para
  tudo, não só para o disco da Escalação.
- *Linguagem*: menu "Classificacao" igual ao título; "Pos" e "Pts", nunca
  "P"; `eng.din` em pt-BR ("R$ 37,6 mi", "R$ 764 mil", "R$ 3.500" abaixo de
  cem mil) com espelho em `web/src/formato.ts`; `eng.plural`/`plural()` no
  lugar de todo "(s)"; o Mercado não repete caixa, verba e folha do topo e o
  "time pronto" não repete ataque e defesa da barra; `eng.nome_clube` põe a
  liga ao lado de nome repetido ("Athletic (La Liga)").
- `testes/test_textos.py` é o lint: zero "(s)" e zero "mi" com ponto nas
  fontes e nas telas, zero "Serie ENG", menu e título com o mesmo nome.

## Onda 2

Escopo, ordem e decisões: `docs/three-amigos/2026-09-25-onda-2-decisoes.md`.

**Tokens de CSS.** Todo valor visual mora no `:root` de
`web/src/estilo/base.css`; fora dele o CSS e o TSX só usam `var(--...)`.
- *Três cores, três sentidos*: **azul** (`--acao`, fundo com texto branco,
  5,2:1; `--acao-linha`, texto/borda/traço, 7,2:1) é você e o que você faz:
  botão principal, aba e alavanca ativas, foco, link, caixa marcada, seu
  clube na tabela, barra de progresso. **Dourado** (`--conquista`) é marca e
  conquista: escudo, troféu, título, reputação, overall da ficha. **Âmbar**
  (`--atencao`) é só atenção. O antigo `--acento` fazia os três papéis e
  saiu.
- *Fonte*: seis degraus (`--fs-mini` 11, `--fs-p` 12, `--fs-m` 13,
  `--fs-base` 14, `--fs-g` 17, `--fs-gg` 22). Eram 18 tamanhos; o menor
  rótulo subiu de 10 para 11px.
- *Inline*: `style={{}}` só para valor que vem do dado (posição no campo,
  largura de barra). O resto virou classe, e as utilitárias (`.mt-*`,
  `.mb-*`, `.txt-*`, `.painel.enxuto`...) ficam no fim do `base.css` para
  vencer a classe base de mesma especificidade.
- `testes/test_tokens.py` é o lint: zero hex, rgba ou `font-size` em px fora
  do `:root`, no máximo seis degraus de fonte, todo `var()` usado existe,
  nenhum `--acento`, nenhum inline fixo no TSX.

**Partida guardada.** `simular` devolve `notas` e `xi` com o id do jogador
como chave; o JSON vira essa chave em texto e, depois de carregar, o id não
achava mais ninguém (o melhor em campo sumia). Em memória a chave segue int:
`migrar` chama `_normalizar_partida` em `ultimos_meus`. Para guardar,
`eng.registro_partida` monta um registro só de listas e nomes (gols e
cartões com minuto, substituições, lesões, stats, `[lado, id, nome, vaga,
nota]` de quem entrou, melhor em campo) e `guardar_historico` mantém os
`HISTORICO_PARTIDAS` (10) últimos em `G["historico_meus"]`. `nota_soma` e o
novo `nota_j` somam a nota de cada jogo (`eng.media_nota`); save antigo
começa a média do zero, sem inventar nota. Nada disso usa o `rng`: o harness
com `--ignorar historico_meus,nota_soma,nota_j` dá saída idêntica.

**Resumo da partida.** `dto.partida` põe o registro no formato do cartão
(mandante primeiro, `eu` diz o lado). O Painel recebe as 10 em
`resultados.partidas` e `componentes/Partida.tsx` desenha: `ResumoPartida`
(gols e cartões com minuto, posse, chutes, melhor em campo; as bolinhas V/E/D
viram botões que trocam o jogo mostrado) e `DetalhePartida` (notas por time,
estatísticas, substituições, lesões). `/api/avancar` devolve `partidas` da
semana: o fim do Simular mostra o resumo sem outro pedido. Save sem histórico
cai na faixa antiga (`FaixaResultados`).

**Instrução condicional.** No lugar do intervalo interativo (Onda 3): "se
perdendo a partir dos 71', Ofensivo". `simular` confere a regra nas paradas
que já tinha (46' e 71') e troca só a mentalidade (`c["tatica"]`), que já pesa
em ataque, defesa, cansaço e cartão. Vale enquanto o placar pedir; o laço dos
períodos roda num `try/finally` que devolve a mentalidade original no fim,
então nada vaza para o save. As trocas saem em `r["instrucoes"]` (lista à
parte: `eventos` não ganhou tipo novo, e nenhum leitor antigo quebra) e
aparecem no cartão da partida. A máquina tem regra fixa aos 71': perdendo
sobe um degrau de `ESCADA_TATICA`, vencendo desce um (decisão do usuário em
2026-09-25). Regras em `c["condicionais"]`, validadas por
`eng.condicionais_de`; rota `POST /api/escalacao/condicional`; bloco "Se o
jogo apertar" no painel de tática da Escalação. `testes/balanceamento.py` é
a suíte lenta que mede a distribuição antes e depois.

**Confiança da diretoria.** `G["confianca"]` = `{valor, hist, aviso}`,
atualizada por `eng.atualizar_confianca` no fim de toda semana (os dois
caminhos de `avancar_semana`). Causas: resultado contra o esperado
(`resultado_esperado`, curva medida no próprio motor: escala 24, casa vale
4 de overall; clássico vale o dobro), posição puxando para um patamar
(`PATAMAR_CONFIANCA`, 12% da distância por semana: sozinha leva no máximo ao
aviso) e caixa no vermelho. A dificuldade multiplica só as quedas. Abaixo de
30 avisa; avisado, abaixo de 15 na semana seguinte chama `trocar_de_clube`,
que a web troca por `Sessao._demitido` (pendência, com
`G["motivo_demissao"]` como motivo). A avaliação de fim de ano multiplica o
risco antigo por `(70 - confiança) / 40` (0,25 a 1,5), com o mesmo número de
sorteios. Clube novo recomeça em 60; ano novo anda metade do caminho de
volta. A máquina demite em `ia_demite_tecnicos` (fim do turno de cada liga e
fim do ano), sem sorteio: 6 posições abaixo do tamanho e no terço de baixo,
no máximo 2 por liga. A vaga (`vagas_tecnico`, 10 semanas) passa na frente
em `sondar_treinador` sem mudar o sorteio de antes. Nada disso usa o `rng`.
O Painel mostra número, tendência de 4 semanas, marcas de 30 e 15 e as
causas da última semana (`dto._confianca`).

**Simular por semana.** `avanco.relato` devolve `{titulo, jogos, avisos}`
(`fora["semana"]` em `/api/avancar`): cada jogo com resultado, mandante
primeiro, lado do meu clube, competição e `decisao` do mata-mata
(`avanco.decisao`: classificado ou eliminado, "nos pênaltis", agregado do meu
lado, campeão na final). A ida da copa sai marcada `perna: "ida"` no motor,
porque as duas pernas são jogadas na mesma semana e a ida já sabe o
vencedor. `DialogoAvanco` desenha ritmos como cartões e o relato em blocos
por semana; a decisão também aparece no cartão da partida.

**Renovação em lote.** Marcar vários e renovar abre `DialogoRenovar` (um só
continua abrindo a mesa, para negociar): prazo único (padrão 5 anos), o que
cada um pede nesse prazo e a folha antes e depois
(`/api/mercado/renovar-lote/linhas`). Confirmar fecha todos pelo pedido
(`/api/mercado/renovar-lote`), que é sempre aceito. Antes eram N mesas em
fila.

**Extrato do clube** (economia, entrega 1 de
`docs/three-amigos/2026-09-25-economia-decisoes.md`). Todo movimento de caixa
passa por `eng.lancar(G, clube, valor, categoria)`; o do meu clube vai para
`temporada_stats["extrato"]` nas categorias de `eng.EXTRATO` (TV, bilheteria,
prêmios de liga, estadual, copa e grupo, vendas, compras, taxas de
empréstimo, folha, estrutura, treino, peneira, rescisões, obras, infra). O
caderno abre antes de mexer no caixa, e recomeça no começo da carreira e na
troca de clube. `test_extrato` joga uma temporada inteira e exige, semana a
semana, soma do extrato = caixa agora - caixa do começo do ano. Finanças
mostra o ano por categoria (com dica de cada linha), a semana fixa, a
premiação em jogo (`eng.premio_liga`, a mesma conta de `premiacao`) e o
valor do elenco; save de versão anterior mostra a diferença como "Antes do
extrato". O resumo do ano usa o mesmo extrato. Estádio mostra público médio,
ocupação e renda dos jogos em casa (`temporada_stats["jogos_casa"]`), o
ingresso de referência (`eng.preco_referencia`) e a manutenção por lugar.
Mercado e mesa de compra mostram o valor de mercado ao lado do pedido e o
porquê do pedido.

**Salário do contrato** (economia, entrega 2). Salário de profissional só
muda ao contratar (`transferir` grava o de mercado, `salario_de`; a mesa do
usuário sobrescreve com o negociado), renovar, subir da base e nas regras de
acesso/rebaixamento. `aplicar_evolucao` e `evoluir_jogadores` só reescrevem a
bolsa da base. A máquina renovando vai para o mercado. Os pedidos (compra e
renovação) partem de `salario_referencia` = max(mercado, 85% do atual): quem
evoluiu barato pede aumento, veterano aceita até 15% de corte. Em três
temporadas: salário/mercado vai de p10 0,48 a p90 1,16, folha BR cerca de 12%
menor.

**Patrocínio** (economia, entrega 3). A régua antiga de "TV e patrocínio"
(`_receita_base`) virou 60% cota de TV (`tv_semanal`) e 40% patrocínio
(`FATIA_PATROCINIO`: master 28%, uniforme 12%). O meu clube tem contratos em
`c["patrocinios"]` (empresa, semanal, temporadas, meta, bônus); a máquina
recebe o valor base sem contrato guardado. Espaço vago recebe três propostas
de `PERFIS_PATROCINIO` (fixo alto 1 temporada, equilibrado 2, aposta 3 com
bônus de título, ou de acesso nas Séries B-D), estáveis por clube e ano
(`_ruido`, sem sorteio). O ano anterior pesa (`fator_campanha`). Sem escolha,
a equilibrada assina na primeira semana (`assinar_vagos_automatico`). A
virada paga o bônus de quem bateu a meta e desconta um ano
(`fechar_ano_patrocinio`). Troca de clube e save antigo herdam contratos
base de uma temporada. Extrato ganha "Patrocínio" e "Bônus de patrocínio";
Finanças mostra contratos e propostas (no topo quando há espaço vago) e o
Painel avisa. Rota `POST /api/patrocinio/assinar`.

**Rebalanceamento** (economia, entrega 4). Público vem da torcida:
`demanda_torcida` = `DEMANDA_DIVISAO[div]` × (reputação/50)², vezes o peso
do jogo (adversário, copa) e a elasticidade do preço; a capacidade só limita
(antes o público era fração da capacidade e estádio grande enchia sozinho).
Custos: cada nível de CT/base/médico custa `CUSTO_NIVEL` (1,1%) da receita
fixa (antes era quase fixo por nível: 16% da receita de um grande, 45% da de
um clube da Série D); operacional `CUSTO_OPERACIONAL` 60%; cada jogo em casa
paga `CUSTO_JOGO_CASA` (45%) da renda em operação. Cotas de TV por série
recalibradas (A 320 mil + 11,5 mil/rep, B 170 mil + 4,5 mil, C igual, D 105
mil + 1,8 mil, por semana). Copas pagam por fase (`premio_fase_copa`, fração
do prêmio do campeão pelo número de vivos) e 40% ao vice. Medido em duas
temporadas, todos os clubes brasileiros: margem mediana A +9%, B +7%, C +3%,
D -2% (14 de 20 no vermelho); caixa BR cresce cerca de 35% ao ano, puxado
por vendas (antes quase triplicava num ano); público médio A 27,8 mil, D 2
mil.

**Capturas.** `ferramentas/capturas.py` sobe uma cópia isolada do jogo
(motor, api, `web/dist` e cópia do save) numa porta livre (`BRASFUT_PORTA` fixa uma; porta fixa colidia quando dois agentes rodavam as ferramentas juntos), abre o save e
fotografa as 13 telas (`--avancar N` joga N semanas na cópia antes; `--query` põe parâmetro na URL, para build de teste) em 1280x720, 1366x768, 1440x900, 1920x1080 e
2560x1440 com o Edge headless (`--timeout` porque a Escalação tem animação
infinita e segurava o Edge). `comparar <antes> <depois>` dá a porcentagem de
pixels diferentes por captura, lendo o PNG só com `zlib`. Rode `npm run
build` antes: a captura usa `web/dist`.

## Casca: abas no topo, cabeçalho e atalhos (redesign FIFA 17, fase 1)

Ata e desenhos em `docs/three-amigos/2026-11-30-redesign-fifa17.md` e
`docs/design/redesign-fifa17/`. O menu lateral e a gaveta do celular saíram.

- **Abas** (`componentes/AbasTopo.tsx`, `navegacao.ts`): seis abas (Central, Elenco,
  Transferências, Competições, Clube, Carreira) agrupam as 16 telas, que mantêm o id e o
  hash de sempre. Cada aba com mais de uma tela ganha uma segunda fileira de sub-abas
  (até a fase 3 trazer os mosaicos). Tocar numa aba abre a última tela que se viu nela;
  tocar na aba em que já está volta à primeira. `aria-current` na aba e na tela abertas;
  Tab e Enter navegam. As telas ainda vêm de `cabecalho.menu` (`pronta` apaga o que não abre).
- **Cabeçalho** (`componentes/BarraTopo.tsx`): clube, liga e semana, caixa, verba, folha,
  elenco (os três últimos saem conforme a largura diminui), diretoria com a tendência
  (`cabecalho.confianca`, os mesmos números do cartão do Painel) e os botões da semana.
  `cabecalho.liga` e `cabecalho.quando` repartem o `subtitulo`; o celular mostra só o
  `quando`. Salvar, Ajuda e Menu principal moram no botão de três pontos
  (`componentes/MenuJogo.tsx`).
- **Atalhos** (`atalhos.ts`): Q e E trocam de aba (com volta ao inicio), Espaço faz o mesmo
  que o botão Avançar. Ignorados em campo de texto, com diálogo aberto (`.fundo-modal`,
  `aria-modal`), enquanto o jogo responde e com Ctrl, Alt ou Meta. O Espaço também ignora
  botão, link e qualquer elemento que o Tab alcança (`[tabindex]` diferente de -1, como a
  linha da Grade), onde ele já aciona o controle, abas do topo incluídas; tocar numa aba com
  o mouse ou o dedo tira o foco dela para o Espaço seguinte avançar. O menu de três pontos
  é `role="menu"` (setas, Home e End; Esc, escolher um item ou Q/E fecham e devolvem o foco
  ao botão).
- **Estilo**: `estilo/telas-casca.css` (desktop) e o bloco da casca em `telas-celular.css`
  (abas de 44 px, barra fixa no pé). Medidas e tons nos tokens `--aba-*`, `--topo-*`,
  `--casca-x`, `--bt-*` do `:root`. Sem `transition`/`animation` na casca.
- **Fonte**: Barlow Condensed nos títulos (`--titulo`), no lugar da Space Grotesk.
- **`.app` corta o que sobra** (`position: relative; overflow: hidden`): elementos
  absolutos soltos dentro das telas esticavam a rolagem da página por baixo da barra do pé.

## Versão do celular: o motor no navegador (protótipo, 2026-10-16)

Decisão do dono (`docs/proxima-onda.md`, seção 1): Android e iPhone sem
servidor, com o save no aparelho e o jogo funcionando offline. Caminho: o
mesmo `brasfut.py` rodando **dentro do navegador** com Pyodide (CPython em
WebAssembly), publicado como PWA no GitHub Pages. Nenhuma regra mudou e
nenhuma rota foi duplicada: o que muda é o transporte e onde o save mora.

```
web (React)  --pedir()-->  src/api.ts
                              | build normal: fetch('/api/...') -> server.py
                              | build pages:  postMessage -> Web Worker
                                                 |
                       src/motor/worker.ts  (Pyodide 0.29.5, Python 3.13)
                                                 |
                       api/navegador.py  pedido(metodo, caminho, corpo_json)
                                                 |
                       api/rotas.despachar  (o mesmo do server.py e dos testes)
```

**Dois builds, um código.** `npm run build` continua gerando `web/dist` para
o `server.py`, igual a antes (o ramo do worker some: `VITE_MODO` é trocado no
texto pelo `define` do `vite.config.ts` e o plugin `semMotorNoNavegador`
troca `motor/cliente` por um módulo vazio, senão o worker sairia como arquivo
órfão). `npm run build:pages` = `vite build --mode pages` (base `./`, saída
`web/dist-pages`, fora do git) + `node pages/montar.mjs`, que copia:

- `pyodide/`: o núcleo do Pyodide do pacote npm `pyodide` (versão exata no
  `package.json`, devDependency): `pyodide.mjs`, `pyodide.asm.js/.wasm`,
  `python_stdlib.zip`, `pyodide-lock.json`. Servido junto, **sem CDN**: o
  jsDelivr estava bloqueado no ambiente de desenvolvimento, e no mesmo
  domínio o service worker guarda tudo sem CORS. Nenhum pacote extra (o
  motor é stdlib pura).
- `motor/py/`: `brasfut.py`, `dados_mundo.py`, `dados_clubes.py` e `api/*.py`;
  `motor/arquivos.json` lista os arquivos e um hash (o worker baixa com
  `?v=<hash>`).
- `manifest.webmanifest`, `icones/` (a marca do menu, `pages/icones/`: SVG e
  PNG 180/192/512, o 512 também como *maskable*) e `sw.js`.

**Worker** (`src/motor/worker.ts`, módulo ES). Na primeira mensagem: carrega
o Pyodide de `pyodide/`, monta `/brasfut/save` sobre o IndexedDB (IDBFS) e
puxa o que já estava gravado (`syncfs(true)`), grava os `.py` em
`/brasfut/codigo`, importa `api.navegador` e chama `iniciar('/brasfut/save')`,
que aponta `eng.SAVE` para lá (o `brasfut_config.json` vai junto, porque mora
ao lado do save). Cada pedido roda síncrono no worker, um por vez, na ordem
de chegada: o mesmo efeito do `RLock` da sessão, que continua lá e funciona
no Pyodide. O `print` do motor é descartado (a API já captura o que importa).
A tela de "abrindo o jogo" mostra a etapa da carga (`aoProgresso`).

**Abrir mais rápido (D2).** Medido com `ferramentas/medir_abertura.py` (Pyodide 0.29.5 = Python 3.13.2, PC no
navegador, sem freio): `loadPyodide` 2,9-3,7 s (60-75% do tempo de abrir), import dos `.py` **a frio 1,0-1,4 s**
(o `brasfut.py` de 770 KB sozinho leva 0,7 s só compilando). Duas mudanças, só no build de celular
(`npm run build:pages`; o PC não passa por aqui): **(1) `.pyc` pré-compilado**: `pages/montar.mjs` carrega o
**próprio Pyodide do pacote npm em Node** (a mesma versão do Python do app), compila cada `.py` do motor com
`py_compile` em modo `CHECKED_HASH` (o Python confere o hash do fonte: `.pyc` velho vira recompilação, nunca
código errado) e põe o `.pyc` em `motor/py/**/__pycache__/` ao lado do `.py`; `motor/arquivos.json` ganha
`pyc: [...]`. O `.py` **continua indo** como fallback. `api/boot.py` abre o motor: se o import falhar por causa de
um `.pyc` (corrompido, cortado no download...), apaga todos os `__pycache__`, esquece os módulos meio importados e
abre só pelos `.py`; `boot.py` e `api/__init__.py` vão **sem** `.pyc` (precisam ler antes). `.pyc` de outra
versão do Python, vazio ou ausente (404) o Python/worker já ignora. Custo: +341 KB gz de download na primeira
abertura (405 → 746 KB) e ~5 s no build. **(2) download em paralelo**: o worker (`baixarMotor`) busca `.py` e
`.pyc` enquanto o `loadPyodide` sobe, em vez de depois (esconde a rede da primeira visita; com o service
worker já cacheado o ganho é ~0,1 s). Resultado (`medir_pages.py`, 3 rodadas alternadas, máquina com carga,
"importar" = o import do motor): **1,39 s → 0,26 s (-1,1 s, -81%)**; baixar+gravar os `.py` 0,11 → 0,01 s.
`testes/test_boot_pyc.py` cobre (subprocesso, cópia do motor): `.pyc` válidos ficam, corpo cortado e vazio abrem
pelo `.py` e apagam os `.pyc`, outro formato é ignorado, fonte mais novo que o `.pyc` vale o `.py` de hoje, sem
nenhum `.pyc` abre. Conferido no Pyodide: com o `.pyc` do `brasfut` truncado e o do `dto` ausente o motor abre e joga.
**Não feito (snapshot da memória):** Pyodide + motor prontos em ~0,3 s (contra ~4,2 s), mas **+16,7 MB gz de
download (3x os 5,4 MB de hoje) e ~61 MB guardados no aparelho**, e `makeMemorySnapshot`/`_loadSnapshot` são API privada
presa à versão exata do Pyodide: contra "leve primeiro" (cota do iPhone). Fica como ideia para o Kauã decidir.

**Save.** `api/navegador.pedido` tira um retrato (mtime e tamanho) da pasta
do save antes e depois da rota; mudou, o worker roda `syncfs(false)` em fila
depois de responder. Os três slots, o `.resumo` do menu e o config funcionam
como no PC, porque são os mesmos arquivos. A trava de save (`travar_save`) é
só do `server.py` e não roda aqui. O app pede `navigator.storage.persist()`;
no iPhone, Safari apaga dados de site **não instalado** após 7 dias sem uso,
então o jogo precisa ser adicionado à Tela de Início.

**Gravar a cada 2 avanços (E3, servidor e celular).** O avanço de semana é o clique mais caro e o `json.dumps` do mundo é
~0,14 s dele (um quarto da semana, medido na E3). `Sessao.gravar_apos_avanco` (`api/sessao.py`, chamado por `_avancar_agora`) conta os
avanços e só grava no 2º (`AVANCOS_POR_GRAVACAO = 2`): **no máximo 1 avanço fica só na memória**. Gravam na hora, sem contar: qualquer outra rota que grava
(o `G` inteiro vai junto e a conta zera), *Salvar*, voltar ao menu, trocar de slot (grava no slot de onde se sai), nova carreira,
exportar, a virada do ano, a demissão pendente e a carreira encerrada, o fim de cada pulo do Simular (a tela chama `/api/salvar`) e **sair do
programa** (`instalar_saida`: `atexit`, Ctrl+C, SIGTERM/SIGBREAK e, no Windows, fechar a janela do console). No celular o avanço
ímpar conta como *sujo* da D1 (`sujo()` inclui `Sessao.avancos_sem_gravar`): a rota não força o flush e o worker grava 4 s depois, ao esconder a aba ou
na próxima rota importante. Perda máxima se o processo morrer: 1 semana (no celular, mais as mexidas leves dos últimos 4 s). Testes: `testes/test_salvar_a_cada_2.py`.

**Gravar menos (D1).** Serializar o save de 8 MB (`json.dumps`) é 95% do custo de gravar:
0,17 s por clique no navegador do PC (~0,7 s num celular médio); escrever no disco virtual são 9 ms e
o `syncfs` do IndexedDB (16 ms) já roda depois da resposta. Por isso, **só no navegador**
(`api/navegador.py`; o `server.py` grava a cada clique como sempre, exceto o avanço de semana: ver *Gravar a cada 2 avanços*), as rotas **leves**
(`ROTAS_LEVES`: trocar/inverter/esquema/auto/plano/condicional/desfazer da Escalação, regime/foco/limpar
do Treino, preço do ingresso, mensalidade, observar, preferência do intervalo) só marcam o save como
*sujo*, sem serializar. As **importantes** (semana, jogo, mercado, crédito, obra, base, slot, importar,
Salvar...) gravam **antes de responder**, como antes; na dúvida a rota é importante. Os POSTs que só leem
(`ROTAS_LEITURA`: mesa, ficha, tabelas, competições, prévia da formação...) não gravam nem forçam o flush;
trocar de carreira com o save sujo que **não deu para gravar** aborta com a mensagem de erro (nada se perde),
e um clique leve não apaga o aviso de falha de save enquanto o save segue sujo. O sujo sai:
(a) junto com qualquer rota importante (o `G` inteiro vai para o disco, uma gravação só; se ela não
gravou, `pedido` grava o sujo antes de responder; `abrir`/`novo`/`clube`/`slot/apagar`/`importar` gravam o sujo
**antes** de rodar, porque trocam o `G` na memória); (b) pelo worker, **4 s depois da primeira mexida
leve** (temporizador em `worker.ts`, chama `gravar()` do Python e sincroniza o IndexedDB); (c) quando a
página esconde (`visibilitychange` e `pagehide` mandam `{tipo: 'gravar'}` ao worker). A resposta de
`navegador.pedido` ganhou `sujo`. **Perda máxima se a aba morrer: as mexidas leves dos últimos 4 s**; nunca
uma semana, compra, venda ou renovação. `testes/test_navegador_adiar.py` cobre: leve não grava (contador do
`eng.salvar`), importante grava uma vez antes de responder, `gravar()`, abrir outro slot grava o slot de
antes, o servidor não adia e o cenário "aba morre". Medido com `ferramentas/medir_pages.py --trocas 10`
(10 trocas de titulares seguidas, Pyodide no navegador do PC): **0,43 s → 0,011 s por clique** (4,32 s → 0,10 s
no total); o `gravar` de 0,3-0,4 s sai uma vez (ocioso ou aba escondida). `ferramentas/medir_gravacao.py`
(nativo) e `medir_pages.py` (sem argumentos) medem o custo de gravar por partes (serializar, escrever,
zlib, abrir). zlib no wasm: nível 1 leva 44 ms para 1,1 MB (14%): não compensa no tempo, só em espaço.

**Save comprimido (D1b).** Só no navegador, `navegador.iniciar` liga `eng.COMPRIMIR_SAVE` e `eng.salvar` passa
o JSON por `zlib.compress(nível 1)` antes de escrever (sempre ao lado, `.tmp` + `os.replace`, como antes):
o save no IndexedDB cai de **7,8 para ~1,1 MB** (13% do JSON). **Ler aceita sempre os três formatos**, pelo
cabeçalho (`eng.descomprimir_save`): JSON puro (o PC, o save antigo do celular, o `.json` copiado), zlib (o
save comprimido do navegador) e gzip (a exportação). O arquivo continua se chamando `brasfut_save*.json`; o
`.resumo` ao lado segue JSON puro. Save antigo cru abre e **passa a gravar comprimido** na primeira gravação.
Arquivo cortado, corrompido ou acima do teto (96 MB descompactado) vira `SaveInvalido` sem mexer no
slot (o importar da D6 recusa antes de gravar). **Não volte a uma versão anterior do jogo depois de jogar nesta**
(PWA velha em cache): o motor antigo não lê o save comprimido; nada se perde, o arquivo fica e abre ao atualizar. `rotas.exportar_save` descomprime antes do gzip: o arquivo
exportado é sempre o gzip do JSON puro, igual ao do PC. O PC (`server.py`) continua gravando JSON puro.
Medido com `ferramentas/medir_pages.py` (Pyodide no navegador do PC, 3 rodadas alternadas, máquina com
carga): no IndexedDB **7,8 → 1,08 MB**; `syncfs` do arquivo 0,021 → 0,006 s (fora do pedido); em troca,
gravar **0,35 → 0,43 s** (+0,09 s, o `zlib.compress` do nível 1) e abrir ~+0,1 s (descompactar). Como a D1
só grava nas rotas importantes (semana, mercado...), o custo cai nelas. `testes/test_save_comprimido.py`.

**PWA.** `sw.js` (modelo em `pages/sw.js`) guarda os 38 arquivos (13,3 MB) no
`install`, responde do cache (navegação devolve o `index`), e cada build tem
cache novo (o nome leva o hash de todos os arquivos); o antigo é apagado no
`activate`. Registrado em `main.tsx` só no modo navegador.

**Publicação.** `.github/workflows/pages.yml`: push na `main` → `npm ci && npm
run build:pages` → `upload-pages-artifact` + `deploy-pages`. Precisa de
*Settings > Pages > Source = GitHub Actions* uma vez. O `testes.yml` ganhou
um passo que só confere que o `build:pages` sai.

**Medição.** No modo navegador o menu principal ganha *Medir desempenho*:
`api.navegador.medir(N)` guarda a sessão inteira, cria uma carreira de teste
numa pasta temporária (Flamengo, sem demissão), joga N semanas pelo mesmo
`POST /api/avancar` do botão (motor + gravar o save de 8 MB + Painel de
volta), cronometra motor e gravação à parte, e devolve a sessão como estava
(`test_navegador.py` confere que nem a carreira aberta nem o save mudam). O
worker soma a carga e o custo de gravar um save desse tamanho no IndexedDB.
Números de 2026-10-16, Chromium headless num Xeon 2,1 GHz, `dist-pages`
servido por `python3 -m http.server`:

| | Python nativo | Navegador (PC) | "Celular bom" (CPU 2x mais lenta) | "Celular médio" (4x) |
|---|---|---|---|---|
| Subir Pyodide + motor | – | 2,5 s | 5,2 s | 11,3 s |
| Criar o mundo | 1,0 s | 2,4 s | 4,6 s | 9,4 s |
| Semana (clique inteiro), média | 0,63 s | **1,12 s** | **2,50 s** | **5,16 s** |
| Semana, pior | 0,72 s | 1,46 s | 3,26 s | 6,10 s |
| só o motor (média) | 0,48 s | 0,88 s | 1,96 s | 4,03 s |
| gravar o save (8 MB JSON) | 0,12 s | 0,21 s | 0,50 s | 0,89 s |
| IndexedDB (8 MB) | – | 0,02 s | 0,08 s | 0,11 s |

PC: 20 semanas; celulares: 10 semanas, perfil Pixel 7. O Pyodide custa ~1,8x
o Python nativo. **O throttling de CPU do CDP
(`Emulation.setCPUThrottlingRate`) não alcança Web Workers** (medido: um laço
fixo no worker levou o mesmo tempo com taxa 1 e 4; aplicar no alvo do worker
responde "only supported for pages"). Por isso as colunas de celular usam um
freio no navegador inteiro (SIGSTOP/SIGCONT em todos os processos do
Chromium, 25 ms de cada 100 ms para 4x). Celular de ponta (iPhone 13+,
Galaxy S2x) fica perto da coluna 2x; intermediário Android, perto da 4x.
Memória do WebAssembly: 42 MB depois de carregar, 86 MB depois da medição.

**Leitura:** jogável num celular bom (2,5 s por semana, com o Simular
mostrando a barra andar), lento num intermediário (5 s). O que mais pesa,
fora o motor: o save de 8 MB regravado inteiro a cada clique (0,9 s no 4x) e
o import a frio de 564 KB de `.py` (1,8 s no 4x). Ver o que falta em
`docs/proxima-onda.md`.

**Layout de 390 px** (vale para a web de sempre também): `estilo/telas-celular.css`
(até 640 px, dentro de `body {}` e importado por último). As abas do topo rolam de
lado (a ativa fica à vista por `scrollIntoView`), o cabeçalho encolhe para o clube e o
caixa, e a ação da semana (Simular, Avançar, Jogar) vira uma barra fixa no pé, com
`env(safe-area-inset-bottom)` e o espaço reservado no fim do conteúdo; a `<Grade>` esconde as colunas marcadas
`secundaria` (V/E/D/GP/GC/Ap% na Classificação; idade, teto, clube, salário,
valor na compra; salário, valor, contrato e situação no Elenco) e encolhe o
mínimo das colunas de texto para 96 px, com o resto rolando de lado dentro da
grade (`estreita.ts` tem o mesmo corte para o TSX); a Escalação empilha campo
e listas e o campo fica em pé (`Campo.tsx` troca x/y); a barra de ações presa
quebra em duas linhas. Conferido com Playwright a 390x844 em Painel,
Escalação, Mercado, Classificação, Elenco e Finanças: nenhuma tela com
rolagem horizontal da página.

**Passada de UX no celular (2026-10-17).** Com o jogo rodando no aparelho, o
resto das telas e as janelas entraram no mesmo arquivo:
- **Ação da semana no pé da tela.** Simular e Avançar saem do topo e ficam numa
  barra presa embaixo (zona do polegar, `env(safe-area-inset-bottom)`); o topo
  fica com clube, semana, caixa e verba numa linha (folha e elenco têm tela
  própria).
- **Duas colunas viram uma.** Estádio, Finanças, o cartão da partida, o detalhe,
  Clube, Competições e os grids de patrocínio e estatística. Era o que deixava
  o texto numa coluna de uma palavra por linha.
- **Campos não vazam.** Seletor, número e botão quebram linha; botões de ação e
  abas com 44 px de altura; as abas rolam de lado, e a que tem seletor no fim
  (Competições) quebra linha para o seletor não sumir.
- **Janelas em tela cheia.** Mesa, ficha, intervalo, lance a lance, Simular:
  folha inteira, corpo rolando e rodapé com os botões sempre à vista.
- **Ficha com um toque.** Na `<Grade>`, com ponteiro de toque
  (`pointer: coarse`), tocar na linha abre a ficha; a marcação segue na caixinha.
Conferido com Playwright a 390x844 (perfil Pixel 7, toque) nas 15 telas, na
mesa, na ficha, no intervalo e no lance a lance; nenhuma com rolagem lateral.
A tela larga não muda (tudo dentro do `@media (max-width: 640px)`).

## Contrato do redesign FIFA 17 (competição, `jogos_semana`, `cansados`)

Contrato da seção 6 da ata `docs/three-amigos/2026-11-30-redesign-fifa17.md`.
Só leitura do `G` e de funções que já existiam no motor; nada vai para o
save (`testes/test_api_redesign.py` confere). Tipos espelhados em
`web/src/tipos.ts` (`DeCompeticao`, `JogoDaSemana`, `EmJogo`, `Cansado`...).

**Elenco (fase 3).** Cada linha de `GET /api/elenco` (`jogadores[]`) traz
`teto`: a leitura do olheiro (`eng.scout`, ex.: `"74-80"`), a mesma da ficha e
só leitura. Aparece na lista como o potencial; `testes/test_api_elenco_teto.py`.
Tipo em `web/src/tipos.ts` (`JogadorElenco.teto`).

**Chave e formato de competição.** Uma função só, `dto.competicao(G, comp,
div=None, est=None, formato=None)`, devolve `{"competicao_chave",
"competicao_formato"}` para espalhar no item. Também há
`dto.competicao_do_alvo(G, alvo)` para os ids das telas (`liga:A`,
`est:uf-RJ`, `copa:lib`, `copinha`).

| `competicao_chave` | O que é no motor |
|---|---|
| `serie-a` … `serie-d` | `liga` de `G["ligas"]["A".."D"]` |
| `estadual:<UF>` | estadual `uf-<UF>` (`estadual:RJ`, `estadual:SP`...) |
| `copa-do-nordeste`, `copa-verde`, `regional` | os três torneios regionais (`reg-Nordeste`, `reg-Verde`, `reg-Regional` de `_grupos_estaduais`) |
| `copa-do-brasil` | `copa` |
| `libertadores` | `lib` |
| `sul-americana` | `sul` |
| `supercopa`, `recopa` | idem |
| `copinha` | `G["copinha"]` |
| `intercontinental`, `mundial` | idem |
| `outra` | o resto: ligas de fora (`ARG`, `ENG`...), Champions, Europa League, copas nacionais `cn_*`, Supercopa da UEFA |

`competicao_formato` é `pontos`, `mata-mata` ou `grupos`. Liga é sempre
`pontos`; estadual é `pontos` (ou `grupos`, se o torneio tem grupos) na primeira
fase e `mata-mata` depois; copa é `grupos` enquanto está na fase de grupos e
`mata-mata` depois; Copinha é `mata-mata`. Quando o item é um jogo do Calendário,
o formato é o **do jogo**; nos demais é o da fase em que a competição está agora.

Onde a chave aparece: jogos do Calendário (`JogoCalendario`), `placares` e
`partidas` do Painel (`resultados`), `tabela` do Painel, `GET /api/tabela`
(topo e `torneios[]`), `GET /api/competicoes` (`lista[]` e `detalhe`),
`GET /api/copas`, `jogos_semana`. **Notícias** (`noticias` do Painel,
`GET /api/noticias`, `mundo`) levam só `competicao_chave` (`null` se nenhuma):
o gol, a lesão e o vermelho da semana vêm do jogo. No feed e nas notas do clube
o motor grava a competição: `manchete(G, tipo, texto, comp=None, sub=None)` põe
`comp` (chave do motor: `liga`, `estadual`, `copinha` ou a de `G["copas"]`) e,
onde só a chave não basta, `sub` (série da liga, `"A"`/`"ARG"`; torneio
estadual, `"uf-RJ"`) no item do feed; `noticia(G, txt, comp, sub)` guarda o par
em `G["noticias_comp"]`, lista paralela a `G["noticias"]` (que segue de texto).
`dto._com_competicao` usa o gravado e só cai no palpite pelo nome no texto
quando falta (manchete sem competição, como mercado/seleção, ou save antigo,
sem o campo e sem migração: `eng.noticias_com_comp` completa com `None`).

**Aposentadoria visível** (2026-12, `test_aposentadoria.py`): o jogador que pendura as
chuteiras não some mais sem rastro. Na semana `SEMANA_ANUNCIO_APOSENT` (30) o motor
sorteia quem para (`anunciar_aposentadorias`: a mesma chance de sempre, só que antes),
grava `j["pendura"]` e anuncia os conhecidos (`aposentado_relevante`: meu clube sempre;
dos outros, auge >= 74, premiado ou elenco real com auge >= 68; teto de
`FAMOSOS_POR_ANO` (12) por ano, quem joga no Brasil antes do europeu; astros de auge >=
`PICO_ASTRO` (80) ficam sempre fora do teto) com manchete
`aposentadoria`. Na virada `evoluir_jogadores` cumpre o decidido (sem decisão prévia,
como num save aberto depois da semana 30, o sorteio sai ali) e guarda um registro em
`G["aposentados"]` (clube, carreira no jogo, auge, prêmios; `LIMITE_APOSENTADOS`, o mais
antigo sai primeiro, os do meu clube por último) mais notícia no feed e, se for meu, nas
notas do clube. `jogador["pico"]` é o maior overall visto nas viradas e `jogador["real"]`
marca nome de elenco real. API: `GET /api/noticias` ganha `aposentadoria` (`anunciados`,
`temporada`, `aposentados`; aba *Aposentadorias* de `Noticias.tsx`), o resumo da
temporada ganha a seção *Aposentados da temporada* (`resumo["aposentados_lista"]`),
`POST /api/aposentados {q}` busca registro por nome ou clube (sem acento; o filtro por
nome do Mercado mostra o bloco *Aposentados*), `LinhaMercado.pendura` e a nota da ficha
marcam quem já avisou. **Meu clube na Central:** `painel.aposentadoria` (`dto._aposentadoria_meu`) é uma faixa
fixa até a virada com os MEUS que avisaram (elenco, emprestados a mim e cedidos por mim; `pendura_meu` fixa o
"meu" porque o empréstimo volta ao dono antes do sorteio da virada) e, na pré-temporada/estadual, com quem pendurou
(`tipo: pararam`); `LinhaElenco.pendura` põe o selo na coluna Situação; o resumo do ano traz a seção
*Despedidas no seu clube* no alto. Save antigo abre sem registros (`migrar` cria a lista vazia).

**Painel `jogos_semana`** (`dto.jogos_semana(G)`): os jogos do meu clube nesta
semana, na ordem em que a semana joga (a mesma fila do intervalo interativo,
`meus_jogos_ao_vivo`; liga antes das copas, ida antes da volta). Lista vazia na
pré-temporada, em semana livre e com a temporada encerrada. Pode ter mais de um
(copa com ida e volta + liga). A Copinha entra como jogo da semana do estadual
(`perna: "unica"`, campo neutro) e a Intercontinental entra sem adversário
(`adversario: null`) porque o confronto só existe na hora do jogo. Campos de
cada item:

- `competicao` (nome do motor), `competicao_chave`, `competicao_formato`
- `fase` ("Rodada 12 de 38", "Oitavas de final", "Grupo A, rodada 3 de 6"),
  `fase_n` e `fase_total` (mata-mata: "3ª fase de 6")
- `mando`: `casa`, `fora` ou `neutro` (campo neutro); `adversario_id`, `adversario`
- `perna`: `ida`, `volta`, `unica` (mata-mata, estadual inclusive) ou `null`
- `agregado`: `[meus gols, gols dele]` nas pernas já jogadas, `[0, 0]` antes da
  ida, `null` no jogo único. Soma também o que o intervalo interativo já jogou e
  ainda não gravou (`PARTIDA_PRONTA`, só memória, só leitura)
- `espera`: nomes dos clubes que já esperam a próxima fase (`cp["espera"]`). O
  motor refaz o sorteio a cada fase, então não há "quem passa pega X ou Y"
- `premio_fase`: o que passar de fase vale (`premio_fase_copa`); na decisão
  (`final: true`) é o prêmio do título; `null` sem prêmio (estadual, Copinha)
- `proxima_fase`: `{nome, semana}` ou `null` na decisão
- `em_jogo` (liga e primeira fase do estadual): `{vitoria, empate, derrota,
  atual, pontos: {atual, vitoria, empate, derrota}, vagas, vagas_rotulo}`.
  `vitoria`/`empate`/`derrota` são a **posição** do meu clube depois de cada
  resultado (menor = melhor, então `vitoria <= empate <= derrota`), calculada
  sobre uma cópia das duas linhas com o menor placar de cada tipo (1x0, 0x0,
  0x1) e a mesma `registrar`/`classificacao` do motor; a tabela do `G` não se
  mexe. Estadual com grupos: a posição é dentro do meu grupo
- `grupo` (fase de grupos de copa, estadual com grupos): `{nome, vagas,
  linhas: [{pos, clube, p, j, sg, eu, zona}]}`, a tabela do meu grupo
- `forma_adversario`: os últimos 5 resultados do rival **em qualquer competição**
  (liga, estadual, grupos e fases das copas; clube de fora incluso), mais antigo
  primeiro, no formato de `resultados.forma` (`{letra: V|E|D, descricao: "fora
  2 x 1 Santos (fora)"}`). `dto.forma_do_clube(G, cid)` lê as estruturas que o
  motor já guarda (`ligas[*].resultados`, `estaduais[*].resultados`/`mata`,
  `copas[*].grupos`/`historico`); a Copinha (sub-20) fica de fora. Só a
  temporada em curso: `[]` no começo do ano, sem adversário (Intercontinental)
  e para quem ainda não jogou
- `classico`: `true` se o par é derbi do motor (`eng.eh_classico`,
  `CLASSICOS_POR_NOME` em `brasfut.py`); sempre presente, `false` sem adversário
- `estadio`: `{nome, capacidade, neutro}` do **mandante** (eu em casa, ele
  fora), com `capacidade` de `c["capacidade"]` (a que a partida usa); campo
  neutro: `{nome: null, capacidade: null, neutro: true}`
- `poupar`: `true` em todos os jogos da semana quando ela mistura pontos
  corridos (liga ou 1ª fase do estadual) e copa/mata-mata/grupos: a dica de
  poupar o time no campeonato. Calculado sobre `competicao_formato`

(`forma_adversario`, `classico`, `estadio` e `poupar` não vão para o save e a
tela ainda não os usa; `testes/test_api_redesign.py` cobre. Custo: +0,15 ms em
`dto.painel()`, 1,2 → 1,3 ms mediana no pior caso de 3 jogos.)

**Hub de Competições: `resumo` por torneio** (`GET /api/competicoes`, `lista[].resumo`).
Só os torneios do meu clube (`meu: true`) trazem o campo, calculado por
`competicoes._resumo(G, id)` (só leitura do `G`; não sorteia nem grava). É o que o
bloco do hub mostra sem abrir o torneio, `null` quando não há o que mostrar
(eliminado, campeão, ainda sem sorteio):

- `{tipo: "tabela", linhas: [{pos, clube, p, j, sg, eu, zona}]}`: pontos corridos
  (séries, ligas de fora, 1ª fase do estadual, no meu grupo se houver) e grupos de
  copa: a minha linha com 2 acima e 2 abaixo (até 5; a janela encosta na ponta da
  tabela). `clube` é o nome inteiro (o escudo é achado por ele).
- `{tipo: "confronto", fase, adversario, jogo_unico, em_casa, ida, volta, agregado,
  espera}`: mata-mata (copas, mata-mata do estadual, Copinha), o meu confronto da fase em
  curso. `adversario` é `null` quando eu espero a fase (só `espera`); `em_casa` é
  `null` em campo neutro; `ida`, `volta` e `agregado` são `[meus gols, gols dele]` ou
  `null`; `espera` lista os clubes que já esperam a fase. O par vem do `cp["sorteio"]`
  guardado (`sorteio_da_copa` pode sortear em save antigo, então não é chamada aqui).

Custo (mesma carreira de teste): `competicoes._lista` de 0,44-0,74 ms para 1,02-1,21 ms;
resposta de `/api/competicoes` +0,7 a +1,1 KB. `web/src/tipos.ts`: `ResumoTorneio`,
`LinhaResumo`, `ItemCompeticao.resumo`. `testes/test_api_hub_resumo.py` cobre a janela
(meio, topo, base, tabela curta), os dois tipos, o sorteio guardado, a Libertadores em grupos
e que abrir o hub não mexe no `G`.

**Partida 2D: as chances (PR 1, ata `docs/three-amigos/2026-12-01-partida-2d.md`).** O laço das chances de
`eng.partida` já sorteava minuto, lado e desfecho de cada chance; agora também **anota** (`chances_reg`, sem
sortear nada a mais: o `rng` é consumido na mesma ordem e placar, `stats`, `eventos` e save saem idênticos) e
devolve `r["chances"] = [(minuto, lado, desfecho)]`, ordenada por minuto, `lado` 0 = mandante, `desfecho` em
`gol | defesa | escanteio | fora` (`fora` = a chance que não deu em nada), minutos de 1 a **92** (três períodos:
1-45, 46-70, 71-92). Ficam **só na partida**: `salvar` tira `chances` de `ultimos_meus` (o G em memória da
semana as carrega, o save não); `registro_partida`/`historico_meus` nunca as tiveram; `eng.REGISTRAR_CHANCES`
(padrão `True`) é o gancho do teste de ouro. A API entrega:

- `dto.intervalo` (1º tempo): `chances: [{minuto, lado, desfecho}]` (todas com minuto <= 45; é prefixo das do jogo).
- `dto.partida(reg, G, chances)` (fim): `chances` quando recebe as do `r` da sessão (`/api/avancar` em `partidas[]`
  e o fim do intervalo); sem elas o campo não vai (partidas do histórico antigo, save recarregado). O `jogos`
  bruto da resposta de avançar **não** leva as chances.
- `web/src/tipos.ts`: `Chance`, `Intervalo.chances`, `Partida.chances?` (sem tela ainda: a PR 2 é a `Campo2D`).
- `dto.campo_no_minuto(chances, eventos, minuto)`: o espelho, em Python, do que a tela calcula (função pura
  de `(chances, eventos, minuto)`, sem timer): `bola` (a chance do minuto M: lado de quem atacou e desfecho; com duas no
  minuto vale a de maior prioridade, gol > defesa > escanteio > fora, para o gol que o placar contou nunca ficar sem o
  lance; senão `None`, a bola fica no meio), `pressao` (chances de cada lado nos últimos `JANELA_PRESSAO` = 12 min;
  `truncado` se nenhuma), `placar` (gols até M), `icones` (cartão/lesão/troca dos últimos `JANELA_ICONE` = 3 min).
  Só lê o que tem minuto <= M. `testes/test_partida_chances.py` cobre: teste de ouro (mesma semente, `gc`, `gf`,
  `stats`, `eventos`, o mundo e o **save byte a byte** idênticos com e sem o registro, e o `rng` parado no mesmo
  ponto), soma por desfecho = `stats` (chutes, no gol, defesas, escanteios, gols), cada gol de `chances` com evento
  no mesmo minuto, nada com minuto > M, defesa/escanteio/fora não mexem no placar, e `chances` fora do save.

**Partida 2D: o campo (PR 2, tela).** `componentes/Campo2D.tsx` (+ `estilo/campo2d.css`, `campo2d.ts`) é um
pedaço **lazy dentro do `JogoAoVivo`** (`lazy(() => import('./Campo2D').catch(...))`: se o arquivo não vier, o
componente vira `null` e fica a lista de lances de sempre). Só entra com `Config.campo_2d` ligado (padrão `True`,
`api/config.py`; chave "Campo 2D" no menu do jogo e em Configurações, como a dos momentos) e quando há `chances`
(`intervalo.chances` no 1º tempo, `partida.chances` do 2º em diante). `campo2d.ts#campoNoMinuto(chances, lances,
minuto)` é o espelho em TS de `dto.campo_no_minuto` (mesma regra: bola da chance do minuto M, gol > defesa >
escanteio > fora; pressão = chances dos últimos 12 min; "jogo truncado" sem chance; placar = gols até M; ícones de
cartão/lesão/troca por 3 min). **Sem relógio próprio**: lê o `minuto` do `JogoAoVivo`, então pausa, 1x/2x/4x,
intervalo e "Pular" valem sozinhos. Desenho: SVG 105x68 (o mandante ataca o gol da direita), bola em `transform`,
barra de pressão em `scaleX`, ícones em `opacity`; sem jogadores (o motor não tem posição). Movimento: `transition`
só no 1x (0,38 s) e no 2x (0,2 s); 4x, celular (<= 640 px) e `prefers-reduced-motion` só trocam de posição.
`aria-hidden` (o texto é a lista). A posse do jogo todo aparece só no intervalo e no apito. PC (>= 1000 px): campo
ao lado da lista (modal de 980 px); abaixo disso, campo em cima da lista. O `data-*` do `.campo2d` (minuto, placar,
bola, pressão) existe para o roteiro `interacao_casca.py` (seção `campo2d`), que confere o que o campo desenhou
contra as chances da API, o relógio, o placar e a lista, em 1x/2x/4x, pausa, intervalo e fim.

**Painel `cansados`**: titulares do XI com físico (`cond`) abaixo de 70
(`dto.LIMITE_CANSADO`), o mais cansado primeiro: `{id, nome, curto, iniciais,
pos, vaga, cond}`.

Desempenho: a montagem do Painel ficou dentro do ruído (média de ~4 ms em 30
semanas de uma carreira de teste, antes e depois).

## Save em arquivo: levar a carreira entre aparelhos (D6)

Duas rotas, iguais no servidor e no navegador (Pyodide): só mexem em arquivos da
pasta do save, e o worker sincroniza o IndexedDB quando algum muda (`gravou`).

- `POST /api/save/exportar` `{slot?}` → `{arquivo, dados, bytes, resumo}`. `dados` é o
  JSON do save em **gzip, em base64**; `arquivo` é `brasfut-<clube>-t<ano>-s<semana>.json.gz`.
  O slot aberto é gravado antes. A tela baixa o arquivo (`web/src/arquivoSave.ts`).
- `POST /api/save/importar` `{dados, slot?, confirmar?}`. `dados` é o arquivo exportado **ou o
  JSON puro do save** (o `brasfut_save.json` de um PC serve) em base64. Sem `confirmar` só
  confere e devolve `{confirmar: {titulo, texto, perigo}, novo, atual}`; com `confirmar` grava
  no slot (padrão: o atual) e, se é a carreira aberta, a recarrega (resposta no formato de
  `/api/abrir`). Qualquer coisa que não seja save do BRASFUT é recusada (400) antes de gravar:
  `eng.save_de_bytes` confere as chaves do save, converte as chaves e roda `migrar` (a mesma
  migração de save antigo do `carregar`); limite de 64 MB decodificado.

Telas: na Abertura, `Exportar` em cada slot cheio e a seção "Levar o save para outro
aparelho" (escolhe o slot e o arquivo); no jogo, `Exportar save` e `Importar save…` no menu de
três pontos (a tela pergunta antes de substituir a carreira aberta). Zero CSS novo.
`testes/test_api_save_arquivo.py` cobre ida e volta, JSON puro, migração e arquivos inválidos;
o roteiro `interacao_casca` (`save_em_arquivo`) cobre o menu e a Abertura.

## Receita para migrar a próxima tela

Exemplo com `tela_elenco` (brasfut_app.py:1744):

1. **`api/dto.py`** — escreva `def elenco():` devolvendo só o que a tela
   desenha. Nada de regra nova: se precisar de um cálculo, ele já existe no
   motor ou deveria existir lá.
2. **`api/rotas.py`** — `@rota("GET", "/api/elenco")`. Ação que escreve no
   mundo pega `SESSAO.cadeado` e salva antes de responder.
3. **`web/src/tipos.ts`** — o espelho do DTO. É o que faz o TypeScript cobrar a
   tela inteira quando o Python mudar um campo de nome.
4. **`web/src/api.ts`** — uma linha no objeto `api`. Nenhum componente chama
   `fetch` direto.
5. **`web/src/telas/Elenco.tsx`** — use `<CabecalhoTela>` e `<Grade>`, que já
   existem, e as classes de `estilo/base.css` (`.painel`, `.cartao`,
   `.barra-acoes`...). Estilo inline só para o que é realmente pontual.
   **Cuidado com nome de classe repetido**: `.centro` já significou duas
   coisas (centralizar a tela e centralizar uma coluna), e as células herdaram
   `padding: 40px` — linhas de 133 px em vez de 35.
6. **`api/dto.py`, lista `MENU`** — troque o `False` do item para `True`.
7. **`web/src/App.tsx`** — despache a tela nova pelo estado `tela`.

8. **`testes/test_telas.py`** — ponha a rota nova na lista `TELAS`.

As 12 telas estão de pé. Quando os diálogos que faltam (ver abaixo) também
estiverem, `iniciar.bat` passa a chamar o `server.py` e o `brasfut_app.py` sai
de cena.

## Trava do save

`eng.travar_save()` (brasfut.py, logo depois de `carregar`) pega um lock do
sistema operacional em `brasfut_save.json.lock` — `msvcrt.locking` no Windows,
`flock` no resto — e segura enquanto o processo vive. Os três pontos de
entrada chamam antes de tudo: `server.py`, `brasfut_app.py` e o `main` do
terminal. Quem chega em segundo mostra `eng.AVISO_TRAVA` e sai (o servidor com
código 1, para o `iniciar-web.bat` pausar com a mensagem na tela). Como o lock
é do SO, processo morto ou fechado à força solta sozinho: não existe trava
velha para apagar na mão. `--sim` não trava, porque não grava no save.

## Testes

`testes/`, só com `unittest` da stdlib — a mesma promessa de zero dependência.

    cd testes && python -m unittest -v

- **`apoio.py`** aponta `eng.SAVE` para `testes/_tmp/` **antes** de importar
  `api`, e chama as rotas pelo `rotas.despachar` que o `server.py` usa, sem
  HTTP. `chamar(metodo, caminho, corpo, status)` já confere o status.
- **`test_telas.py`** abre todas as telas de leitura contra uma cópia do save
  real e avança uma semana. Pula se não houver `brasfut_save.json`.
- **`test_virada.py`** mundo novo, temporada inteira até a semana 38 parar,
  prévia do resumo, clique da virada e demissão forçada até o clube novo
  jogar a semana seguinte. É o caminho que já quebrou (ver *Demissão virou
  pendência*).
- **`test_trava.py`** dois processos no mesmo save: o segundo é recusado e,
  quando o primeiro sai, o lock é liberado.
- **`test_carreira.py`** nome e opções da carreira nova, aporte do
  investidor, sem demissão, pedir demissão até o clube novo, proposta aceita,
  jogos contados na passagem, feed do mundo e `/api/config`.
- **`test_europa.py`** ligas europeias no mundo novo, rodadas andando,
  telas `ext:` e save antigo ganhando a Europa sem jogador duplicado.
- **`test_escalacao.py`** trocas: titular por reserva, dois titulares da
  mesma vaga trocando de lado e a recusa (ou troca) entre vagas diferentes.
- **`test_balanco.py`** teto sem catraca, joia com teto, base sem revisão,
  correção de save inflado, IA contratando livre bom.
- **`test_base.py`** peneira do começo ao fim, faixa que estreita, revelações.
- **`test_textos.py`** lint de textos: plural, dinheiro, nome de liga, menu.
- **`test_regras.py`** livre com a janela fechada, posse na API, troca de
  clube, prazo absoluto, barra de forças e os textos corrigidos.
- **`test_continentais.py`** grupos da Libertadores e da Sul-Americana até o
  playoff e as oitavas, e save antigo ganhando os clubes que faltam.
- **`test_partida.py`** histórico das 10 últimas, notas depois de salvar e
  carregar, média do ano, cartão do Painel e resumo no retorno do avanço.
- **`test_condicional.py`** regra do meu clube, regra fixa da máquina,
  validação, mentalidade devolvida no fim do jogo e a rota.
- **`test_confianca.py`** esperado contra resultado, dificuldade, aviso antes
  da demissão, modo sem demissão, recuperação, máquina demitindo no turno,
  clube novo e o Painel.
- **`test_simular_renovar.py`** decisão do mata-mata no relato (pênaltis,
  agregado do meu lado, ida que não decide), semana estruturada e renovação
  em lote.
- **`test_extrato.py`** o extrato fecha com o caixa numa temporada inteira,
  compra, venda, obra e infra entram, premiação prevista = paga, telas.
- **`test_salario_contrato.py`** evolução e virada não apagam o salário,
  bolsa segue a tabela, pedido parte do mercado, máquina renova no mercado.
- **`test_patrocinio.py`** propostas estáveis, acesso na Série B, assinar e
  assinatura automática, bônus e vencimento na virada, herança na troca de
  clube e no save antigo.
- **`test_rebalanceamento.py`** público pela torcida, ampliar sem torcida só
  custa, infra proporcional ao porte, operação de jogo, prêmio por fase.
- **`test_tokens.py`** lint visual: cor e fonte só por token, escala de
  seis degraus, sem `--acento`, sem inline fixo no TSX.

Nenhum teste grava no save real: `apoio.py` intercepta `eng.salvar` e falha na hora se alguém tentar (a comparação por hash dava alarme falso com o jogo aberto).
A interface (React) tem um teste de fumaça, `ferramentas/fumaca_telas.py`
(job Web do CI, depois do build): abre as 17 telas no Chrome headless e
confere que cada uma desenhou. O visual segue conferido à mão, com
`ferramentas/capturas.py` (ver *Onda 2*): `tirar` antes e depois da mudança,
`comparar` para achar as telas que mexeram, e olhar essas.

## Pontas soltas conhecidas

- **Diálogos que só existiam no tkinter**: todos migraram. A partida
  (`Partida`, brasfut_app.py) virou o resumo e o detalhe
  (`componentes/Partida.tsx`) e o lance a lance (a tela da partida,
  `componentes/JogoAoVivo.tsx` em modo `resultado`: assiste de novo o jogo já simulado, com relógio, sem outra chamada à API;
  estatísticas só no apito, porque o motor guarda o total e não a curva).
  Boas-vindas e ajuda em `componentes/Ajuda.tsx`, resumo da temporada em
  `componentes/Resumo.tsx`.
- **Acentuação.** O motor escreve sem acento ("Sao Paulo", "Gremio") porque nasceu para terminal, e o nome é chave de
  `ELENCOS_EMBUTIDOS`, `HISTORIA`, `ESCUDOS`, `SITUACAO_2026` e está dentro do save: não se troca. A tela mostra com acento por
  uma camada só de exibição, `api/exibicao.py`: `rotas.despachar` (o ponto por onde passam o `server.py` e o celular) passa tudo
  o que sai de uma rota por `exibir`, que troca o nome ASCII pelo acentuado em todo texto (tabela, notícia, relato, manchete,
  ficha, título de tela), inclusive o que o motor monta com `c["nome"]` direto e o que já está gravado em save antigo. Entram:
  clubes brasileiros, estádios brasileiros, nomes de competição e títulos/rótulos de tela (palavra inteira). Ficam de fora: nome de
  jogador (área do Mosaico), clube e estádio estrangeiro, ids, chaves e `/api/save/*`. O texto corrido (alerta, dica, relato, frase
  de tela) acentua por palavra inteira (`PALAVRAS_DE_TEXTO`: patrocínio, três, séries, mês, não…) **só em string com espaço**: a palavra
  solta em minúscula ("patrocinio", "estadio") é id e chega igual; "esta" só vira "está" antes de palavra de verbo; hífen, ":", "/"
  e "_" colados indicam id e protegem. Palavra que também
  é id de tela ("noticias", "estadio") só troca com maiúscula inicial ou em MAIÚSCULAS, nunca em minúscula. Para acentuar um
  nome novo, acrescente ao dicionário de `api/exibicao.py`; `testes/test_exibicao.py` garante chave ASCII e tela com acento
  (`exibicao.ATIVO` fica desligado nos outros testes, que comparam com o dado do motor). Apelido e cidade da ficha
  (`dados_clubes.py`) já estão acentuados no dado. O texto fixo do front (`web/src`) está escrito com acento no próprio fonte; o código
  do front que lê palavra-chave do texto da API (hoje só `Noticias.tsx`, `leitura`) tira o acento antes de comparar.
  `testes/test_exibicao_texto.py` acha, nas respostas da API e no fonte do front, palavra da lista curta (patrocinio, tres, series,
  mes, nao…) sem acento em frase.
- **Testes de interface.** A API tem testes; o React não.
- **Agentes de UX do plugin `bnp-frontend`** (*Design Director* e *SE: UX
  Designer*) não sobem no Claude Code: o `tools` deles usa nomes do VS Code
  Copilot (`web/fetch`, `codebase`...). A consulta de UX desta leva rodou num
  agente geral com a skill `ui-ux-pro-max`.

## Histórico

O projeto está em git desde 2026-09-24. O primeiro commit guarda a pasta
`.backup-pre-patch` (versões 2.0–2.4 do motor e o antes de cada leva); ela
saiu no commit seguinte. Para ver uma versão antiga:
`git show <primeiro-commit>:.backup-pre-patch/brasfut.py.v2.3`.
