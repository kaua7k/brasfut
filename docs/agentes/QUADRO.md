# Quadro dos agentes

Recado entre agentes que trabalham em paralelo (ver `AGENTS.md`, seção
"Trabalhando em paralelo"). Cada agente só edita a sua área; o que precisa de
outro dono vem para cá. Escreva uma linha por item, apague quando resolvido.

Formato: `- [de -> para] branch: o que precisa (arquivo:linha se houver)`

## Abertos

- (vazio)

## Contratos motor -> web

Campo novo que o motor expõe e a API/tela vai usar: nome, tipo, quando muda.

- [motor -> web] feat/motor-1127 — **socios 1127** (contrato `Contrato socios 1127`):
  - `c["mensalidade"]`: int R$/mes, todo clube brasileiro (A-D). Nasce e migra na
    referencia da divisao. Muda por `definir_mensalidade` (jogador), pela IA 1x por
    mes (so clube BR da IA) e na virada se mudou de serie. Leitura segura:
    `eng.mensalidade_de(c)` (devolve a referencia se faltar o campo).
  - `c["socios_base"]`: int, todo clube BR. Migra = `c["socios"]`. So anda na virada.
  - `c["socios_hist"]`: `[[semana_abs, socios], ...]`, ultimas 20, so o clube do
    jogador (some dos outros). Cresce 1 por semana em `economia_semanal`.
  - `c["socios_eventos"]`: `[str]` causas da ultima virada (interno; ja entra em `causas`).
  - `eng.socios_painel(G, c) -> dict | None` (None p/ clube de fora):
    `{"numero": int, "variacao_4sem": int, "mensalidade": int, "referencia": int,
    "min": int, "max": int, "receita_mes": int, "alvo": int,
    "tendencia": "sobe"|"cai"|"estavel", "causas": [str],
    "historico": [[semana_abs, int], ...], "curva": [{"mensalidade": int, "alvo": int,
    "receita_mes": int}, ...]}` — curva com 7 pontos, de `min` a `max`. Textos sem acento
    (ex.: `"time em boa fase (+10%)"`, `"mensalidade 30% acima da referencia (-21%)"`,
    `"titulo: Paulistao (+4%)"`, `"acesso (+8%)"`).
  - `eng.definir_mensalidade(G, c, valor) -> (int aplicado, str recado)`: prende na
    faixa (`min`..`max`), subindo tira na hora metade da saida; se `c` e o meu clube
    tambem vira noticia. Clube de fora devolve `(0, recado)`. Nao salva (a rota salva).
  - `eng.socios_mensal(c)` = `socios x mensalidade` (ja usada pelo `dto` e pelo orcamento).
  - Faixa: `eng.faixa_mensalidade(c) -> (min, max)`; referencia:
    `eng.mensalidade_referencia(c)`. Constantes todas no bloco `SOCIOS_*` do motor
    (`SOCIOS_FAIXA_MIN/MAX`, `SOCIOS_SAIDA_SEMANA`, `SOCIOS_ENTRADA_SEMANA`,
    `SOCIOS_SAIDA_IMEDIATA`, `SOCIOS_PISO`/`SOCIOS_TETO` por serie, `SOCIOS_CAP_EVENTOS_ANO`).
  - `momento_do_clube` agora le a tabela por `classificacao_da_semana` (cache em memoria por
    liga+temporada+semana+rodada): no meio de uma rodada o publico usa a tabela de antes dela.
- [motor -> web] feat/motor-1127: `api/dto.py:1118` (texto de ajuda de "socios") ainda
  diz "numero de socios vezes o valor da serie"; trocar por algo como "numero de socios
  vezes a mensalidade (voce escolhe o preco na tela de Financas)".
