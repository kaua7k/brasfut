# Quadro dos agentes

Recado entre agentes que trabalham em paralelo (ver `AGENTS.md`, seção
"Trabalhando em paralelo"). Cada agente só edita a sua área; o que precisa de
outro dono vem para cá. Escreva uma linha por item, apague quando resolvido.

Formato: `- [de -> para] branch: o que precisa (arquivo:linha se houver)`

## Abertos

- [api-web -> motor] feat/api-fifa-contrato: gravar a competição em cada manchete do feed (`manchete(G, tipo, texto)` guarda só `t`, `s`, `tipo`, `texto`) e na nota do clube (`noticia`). Hoje a API acha a chave lendo o nome da competição no texto (`dto._com_competicao`); um campo opcional `comp` (chave do motor: `liga`/`estadual`/copa) tira o palpite. Save antigo segue sem o campo.

## Contratos motor -> web

Campo novo que o motor expõe e a API/tela vai usar: nome, tipo, quando muda.

- **Redesign FIFA 17 (api-web -> web), feat/api-fifa-contrato.** Nada novo no
  motor: só leitura do `G`. Nomes e formato exatos (detalhe e tabela completa em
  `ARQUITETURA-WEB.md`, seção *Contrato do redesign FIFA 17*; tipos em
  `web/src/tipos.ts`):
  - `competicao_chave`: `serie-a`..`serie-d`, `estadual:<UF>`, `copa-do-nordeste`,
    `copa-verde`, `regional` (os três torneios regionais `reg-*`), `copa-do-brasil`,
    `libertadores`, `sul-americana`, `supercopa`, `recopa`, `copinha`,
    `intercontinental`, `mundial`, `outra` (ligas de fora, Champions, Europa
    League, copas nacionais). `competicao_formato`: `pontos` | `mata-mata` | `grupos`.
    Está nos jogos do Calendário, `placares`/`partidas` do Painel, tabela do
    Painel, `/api/tabela`, `/api/competicoes`, `/api/copas`; nas notícias só a
    chave (`null` se nenhuma).
  - Painel `jogos_semana`: lista (na ordem em que a semana joga) de
    `{competicao, competicao_chave, competicao_formato, fase, fase_n, fase_total,
    mando ('casa'|'fora'|'neutro'), adversario_id, adversario, perna
    ('ida'|'volta'|'unica'|null), agregado [eu, ele]|null, espera [nomes]|null,
    premio_fase, proxima_fase {nome, semana}|null, final, em_jogo, grupo}`.
    `em_jogo` = `{vitoria, empate, derrota, atual, pontos {atual, vitoria, empate,
    derrota}, vagas, vagas_rotulo}` com a POSIÇÃO do meu clube em cada resultado
    (vitoria <= empate <= derrota); `grupo` = `{nome, vagas, linhas[]}`.
  - Painel `cansados`: titulares do XI com físico (`cond`) < 70,
    `[{id, nome, curto, iniciais, pos, vaga, cond}]`, o mais cansado primeiro.
