---
name: checkpoint
description: Checkpoint perto do limite de tokens no BRASFUT. Use quando aparecer aviso de uso a partir de 90% da janela de 5 h, de uso SEMANAL a partir de 50%, de cota do modelo, aviso de contexto quase cheio, ordem PAUSA do Maestro, ou quando o usuario pedir /checkpoint. Para o trabalho num ponto seguro e deixa a linha de retomada para continuar quando os tokens voltarem.
---

# Checkpoint (perto do limite de tokens)

Regra completa: secao "Checkpoint perto do limite de tokens" do `AGENTS.md`. Passo a passo:

1. **Termine so o comando que esta rodando.** Nao comece build, captura, suite, rebase, merge nem PR.
2. **Nada pela metade no git** (`git status`):
   - rebase/merge em andamento: conclua se falta um passo; senao `git rebase --abort` / `git merge --abort`;
   - codigo seu sem commit: `git commit -m "wip(escopo): <o que e>"` no SEU branch (nunca na `main`), sem push.
3. **Escreva o checkpoint em uma linha**: onde parou, branch e hash, o que falta (em ordem), e o que nao pode ser esquecido.
   - Com Maestro no canvas: `maestri ask "Maestro" "checkpoint: <linha>"`.
   - Sem Maestro: a mesma linha no corpo do commit `wip` (ou num comentario da PR aberta) e na resposta ao usuario.
4. **Fique parado** ate o limite renovar e alguem mandar retomar.

## Se voce e o Maestro

1. `PAUSA` para todos os terminais (peca o checkpoint deles) e espere as linhas.
2. Atualize a nota "Painel da rodada" (secao "Ao retomar") com o checkpoint de cada frente.
3. Grave o mesmo na memoria do projeto (um arquivo de memoria de "ponto de retomada").
4. Ao retomar: confira o estado real (`git log`, `gh pr list`, `maestri check`), retome cada terminal (Enter em "Usage limit has reset") e confirme que voltou a trabalhar. Vigias em segundo plano podem ter morrido: religue se precisar.
