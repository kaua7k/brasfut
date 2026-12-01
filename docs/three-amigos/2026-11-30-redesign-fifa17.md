# Redesign da web com cara de FIFA 17 — decisões

**Data**: 2026-11-30
**Base**: conversa com o Kauã sobre elevar a interface (mais interativa, mais visual, lembrando FIFA 15/17) e o canvas de design com as direções do Painel
**Desenhos**: `docs/design/redesign-fifa17/` (cópia do canvas; o canvas vivo é https://claude.ai/artifact/V5oAcFfGV3cMLP1WEcwDX7, privado do Kauã)
**Escopo**: só a web (`web/src`). Motor, terminal e tkinter não mudam. Algumas peças pedem campos novos em `api/dto.py` (seção 6).

## 1. Norte

O visual novo não pode deixar o jogo mais pesado. A agilidade no navegador e no celular
(que já roda o motor via Pyodide) é prioridade: **na dúvida entre bonito e leve, vai o leve**.
Hoje o front tem **133 KB de JS e 24 KB de CSS (gzip)**; a ideia é não passar muito disso.

## 2. Decisões do usuário

| Ponto | Decisão |
|---|---|
| Referência | Hub de blocos grandes do modo carreira do **FIFA 17** |
| Fundo | Escuro **sólido**; nada de blocos translúcidos nem `backdrop-filter` (é o que mais trava em celular fraco) |
| Cores | Manter o significado (azul = ação, dourado = conquista, âmbar = atenção) e só ajustar tons. **Tudo como variável CSS no `:root`**: redesenho é troca de valores |
| Navegação | **Abas no topo** no lugar do menu lateral; no celular (390 px) as abas cabem ou rolam na horizontal |
| Atalhos | **Q/E** trocam de aba, **Espaço** avança |
| Cartas | Estilo FUT (ouro/prata/bronze pela overall), **só com o que o motor já tem** (overall, posição, idade, país, potencial, físico). **Só CSS** (gradiente e `clip-path`, sem imagem). Carta grande nos destaques e no detalhe do jogador; nas listas de Elenco e Mercado seguem **linhas compactas** |
| Avatar | **SVG gerado pelo nome** (sempre o mesmo para o mesmo jogador), com a cor da camisa do clube. Sem arquivo de imagem |
| Fundo de estádio | SVG/gradiente nosso. Nada de foto |
| Movimento | Caprichado nos momentos-chave (contratação, gol, título) e sutil no resto. **Só CSS, animando apenas `transform` e `opacity`**, respeitando `prefers-reduced-motion` |
| Som | Opcional e **desligado por padrão**; os arquivos só carregam quando o jogador liga |
| Partida 2D | Fase própria, **depois** da casca visual, carregada só quando a partida abre |
| Bibliotecas | **Só CSS e React**: sem framer-motion nem outra lib de UI ou animação |
| Celular | ~~Desktop e celular juntos em cada tela~~ **Mudou em 2026-11-30**: foco na entrega para **PC (1280 a 2560)**; o celular (390) só **não pode quebrar** e o polimento fica pendente (seção 9) |
| Fonte | **Uma família condensada** (Barlow Condensed), woff2, subconjunto latino, no máximo 2 pesos (600 e 700), salva no projeto. Substitui a Space Grotesk nos títulos, para o total de fontes não crescer |
| Direção | **A e B juntas**: B no dia de jogo, A nos hubs (seção 3) |
| Competições | **Cada campeonato com identidade própria** na UX/UI (seção 4) |

## 3. Estrutura: B é o dia de jogo, A é o escritório

**Abas** (os 16 itens do menu atual, agrupados):

| Aba | Telas |
|---|---|
| Central | Painel, Calendário, Notícias |
| Elenco | Elenco, Escalação, Treino, Base |
| Transferências | Mercado |
| Competições | Classificação, Competições, Estatísticas |
| Clube | Finanças, Estádio, Infraestrutura, Clube |
| Carreira | Carreira |

- **Central em semana com jogo do meu clube (direção B)**: hero do confronto com a pele da
  competição, escudos grandes, botões "Jogar sem assistir" e "Jogar ao vivo"; abaixo, uma
  fileira de blocos sobre aquele jogo (XI, tabela ou chave, destaque, a semana e as
  próximas). Desenhos: `Central-Jogo-SerieA.html`, `Central-Jogo-Libertadores.html`,
  `Celular-Jogo-CopaDoBrasil.html`, `Celular-Jogo-Carioca.html`.
- **Hubs das outras abas e Central fora de temporada (direção A)**: mosaico de blocos de
  tamanhos diferentes, um levando a cada tela da aba, com o bloco em foco destacado em azul
  (o cursor do controle). Desenhos: `Competicoes-Hub.html`, `Celular-Competicoes.html` e as
  referências de mosaico `Painel-A-Mosaico.html` / `Celular-A-Mosaico.html`.
- **Celular**: "Avançar" e "Jogar" numa barra fixa no pé, ao alcance do polegar; blocos do
  dia de jogo em fileira que rola na horizontal.
- **Semana com mais de um jogo** (copa com ida e volta na mesma semana + liga): o dia de
  jogo mostra o próximo jogo no hero e um aviso de cansaço com os titulares abaixo de 70 de
  físico e atalho para a Escalação.

## 4. Identidade das competições

Referência: `Kit-Competicoes.html`. Emblemas desenhados por nós, **sem marca oficial**.
A cor de competição vive em variáveis próprias (`--comp-*`) e **nunca vira botão nem
estado**: azul continua ação, dourado continua conquista (um título estadual aparece em
dourado por cima da pele do estado).

| Competição | Cores | Emblema | O que o hero mostra |
|---|---|---|---|
| Brasileirão | A verde `#22c55e`, B azul-claro `#38bdf8`, C laranja `#fb923c`, D cinza `#cbd5e1` | hexágono com a letra | posição e pontos dos dois; o que vitória, empate e derrota mudam |
| Estaduais | cores da bandeira do estado (RJ azul/branco, SP preto/vermelho, MG vinho/branco, RS verde/amarelo) | losango com a sigla | fase (grupos, mata-mata) e quantos se classificam |
| Copa do Brasil | azul-noite `#0b1a3a` e amarelo `#facc15` | taça | as duas pernas, agregado, barra das 6 fases, prêmio, quem espera |
| Libertadores | preto e ouro velho `#d6a740` | estrela | grupos: tabela do grupo (2 avançam); mata-mata: pernas e chave até a final única |
| Sul-Americana | verde-petróleo `#14b8a6` | hexágono com triângulo | grupos, playoff contra o 3º da Libertadores, mata-mata |
| Supercopa e Recopa | prata `#cbd5e1` | taça dupla | decisão, sem tabela |
| Copinha | verde-limão `#a3e635` | escudo "20" | os garotos da base em vez do XI |
| Intercontinental e Mundial | branco, noite e ouro | globo | cidade-sede no lugar de casa/fora |
| Competições sem o meu clube | neutro, cor da região | globo cinza | — (lista compacta no hub) |

Cada competição aparece de três jeitos: **pele** (faixa com padrão de fundo e borda de
3 px na cor, no hero e no topo de tabelas/chaves), **chip** (emblema pequeno + borda
esquerda na cor, no calendário, nos resultados e nas notícias) e **emblema** solto.
O formato do motor manda no conteúdo: Copa do Brasil 6 fases com ida e volta na mesma
semana; Libertadores/Sul-Americana grupos de 4 (ida e volta) e mata-mata com final única;
estaduais com o formato real de cada estado; Intercontinental e Mundial em campo neutro.

## 5. Fases (uma PR por fase, com capturas de antes/depois por `ferramentas/capturas.py`)

0. **Sem mudança visível**: tokens de CSS completos no `:root` (inclui `--comp-*`), telas
   carregadas sob demanda (`React.lazy`) e **orçamento de peso no CI** que falha se o
   pacote passar do limite (JS e CSS gzip).
1. **Casca**: abas no topo no lugar de `MenuLateral`, Q/E/Espaço, cabeçalho novo, barra de
   ação no pé do celular. Muda todas as telas de uma vez.
2. **Peças compartilhadas**: cartão/bloco, tabela, chips, botões, faixas, carta FUT, avatar
   SVG, pele/chip/emblema de competição. Como as telas reusam as mesmas classes, as 17 ganham
   a pele nova aqui.
3. **Telas com layout próprio**: Central (dia de jogo e mosaico), Elenco, Escalação,
   Mercado e o hub de Competições. As outras ficam com o layout atual e a pele nova.
4. **Momentos-chave**: animações de contratação, gol e título; som opcional.
5. **Partida 2D**: fase própria, carregada sob demanda.

## 6. Contrato novo na API (sem regra nova no motor)

Precisam de campo em `api/dto.py` (e o tipo em `web/src/tipos.ts`):
- **Competição de cada jogo/tabela**: chave estável para escolher a pele (`serie-a`…`serie-d`,
  `estadual:<UF>`, `copa-do-brasil`, `libertadores`, `sul-americana`, `supercopa`, `recopa`,
  `copinha`, `intercontinental`, `mundial`, `outra`) e o formato (pontos, mata-mata, grupos).
- **O que está em jogo** num jogo de liga: posição com vitória, empate e derrota.
- **Mata-mata**: perna (ida/volta/única), agregado, quem espera na próxima fase, prêmio da fase.
- **Semana com mais de um jogo**: lista dos jogos da semana do meu clube e titulares abaixo de 70 de físico.

Os números dos desenhos (pontos, prêmios, físico) são de exemplo; na tela vêm do motor.

## 7. Guardas

- Orçamento de peso no CI desde a fase 0; cada PR diz quanto o pacote mudou.
- Política de peso (decidida com o Kauã em 2026-11-30): primeiro enxugar (remover o que a fase
  substitui e reaproveitar classes) e só depois subir o limite de `web/orcamento.json`, com
  antes/depois e o porquê no corpo da PR. Tetos do redesign inteiro: JS de entrada <= 115 KB,
  JS total <= 165 KB, CSS <= 32 KB (gzip) e fontes <= o total da `main` na fase 0 (122,9 KB de
  woff2). Passar de um teto pede aprovação do Kauã.
- Nada de `backdrop-filter`, `filter: blur`, sombra animada nem animação fora de
  `transform`/`opacity`.
- `prefers-reduced-motion` desliga as animações.
- Contraste de texto 4,5:1 (3:1 a partir de 24 px).
- `cd testes && python -m unittest -v` verde e `npm run build` com `web/dist` commitado em toda PR.

## 8. Em aberto

- Nenhuma decisão pendente para começar a fase 0.
- Antes da fase 3: o Kauã pode pedir capricho extra em telas além das quatro principais.
- Depois da rodada: o que sobrou (celular, ideias de PC, fase 5) está em `docs/proxima-onda.md`,
  nas listas *Redesign — pendente celular* e *Redesign — pendente PC/ideias*.

## 9. Mudanças durante a execução

Decisões tomadas depois da ata, ao longo das fases 0 a 4. Onde conflitam com as seções
acima, valem estas.

**Escopo (Kauã, 2026-11-30)**
- **PC primeiro.** A entrega é para 1280x720, 1366x768, 1920x1080 e 2560x1440. O celular
  (390x844) só não pode quebrar (sem rolagem horizontal nova, nada inacessível); o polimento
  de celular ficou pendente. Isso troca "desktop e celular juntos em cada tela" da seção 2.

**Teclado e foco**
- **Mosaicos sem foco automático.** Ao entrar numa aba de hub nada ganha foco sozinho; o 1º
  bloco só é a parada de Tab, com realce azul em `:focus-visible`. Assim **Espaço** continua
  avançando a semana (atalho da seção 2) e não abre um bloco por engano.
- **Setas em 2D, compartilhadas.** Seta para baixo vai ao bloco de baixo (por geometria, não
  por ordem da lista). A lógica vive em `web/src/mosaico.ts` e vale para o hub de Competições
  e para a Central (que adota o helper ao entrar). Enter e Espaço (num bloco focado) abrem; `← Mosaico` devolve o foco ao
  bloco que estava aberto.

**Telas**
- **Carta média na Ficha em janela baixa.** Em janela de pouca altura (1280x720) a carta da
  Ficha usa o tamanho médio, para as barras de atributo ficarem à vista sem rolar.
- **`momentos.css` na entrada.** As animações dos momentos-chave (fase 4) ficam no CSS de
  entrada, não no chunk de cada tela, porque disparam de qualquer lugar (contratação, gol,
  título).

**CSS e peso**
- **CSS consolidado** para pagar o peso do que entrou: `.selo` genérico no `base.css` (tons
  ok, atenção, crítico, info, ação e neutro) adotado em Elenco, Mercado e Calendário;
  `.mosaico` e `.tile` genéricos no `base.css` (o hub e a Central usam só eles);
  `elenco.css` e `mercado.css` dentro de `painel-jogador.css` (um chunk só); 17 regras de
  classes sem uso saíram do `base.css`, além do CSS antigo da Escalação.
- **`cssCodeSplit` mantido.** Cogitou-se juntar todo o CSS num arquivo só; não foi feito
  porque engordaria o 1º carregamento (o CSS de cada tela só baixa com a tela, por `lazy`).
- **Limites de peso finais** (gzip, `web/orcamento.json`, conferidos pelo CI): JS total
  **162,1 KB**, CSS **31,9 KB**, JS de entrada **105 KB**, fontes **122,92 KB**. Ficam
  abaixo dos tetos do redesign da seção 7 (JS total 165, CSS 32, entrada 115). Cada subida
  de limite veio com antes/depois no corpo da PR e só depois de enxugar.

**Fases**
- Fases 0 a 4 estão na `main` (fase 3: #74, #76, #77 e #80; fase 4: #78; lista completa em
  `docs/proxima-onda.md`). O `Campo.tsx` antigo saiu com a Central. Falta a **fase 5 (partida 2D)**, que a ata já previa como fase
  própria, carregada só quando a partida abre.

**Tetos novos (decisão do Kauã em 2026-12-01).** Com o redesign encostado nos tetos
(CSS 31,92 de 32 KB, JS total 164,2 de 165 KB) e as ondas B, C e D ainda por vir, os tetos
sobem para **CSS <= 34 KB** e **JS total <= 170 KB** (gzip). Entrada (<= 115 KB) e fontes
não mudam. Continua valendo: enxugar antes de crescer, antes/depois e o porquê no corpo da
PR, e passar destes tetos pede aprovação do Kauã.
