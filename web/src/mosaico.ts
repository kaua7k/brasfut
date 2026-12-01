// Setas em 2D para um mosaico de blocos (hub de Competicoes, Central).
//
// A seta anda para o bloco mais perto NAQUELA direcao, pelo centro de cada um
// (baixo = o bloco de baixo, e nao o proximo da ordem do DOM). So um bloco do
// mosaico e parada de Tab (tabIndex 0, o primeiro); os outros ficam em -1 e
// recebem o foco pelas setas. Nada ganha foco sozinho: o realce azul e o do
// :focus-visible, de quem chegou por Tab ou seta.

import type { KeyboardEvent } from 'react'

const SETAS = ['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown']

/** O bloco mais perto de `atual` na direcao da seta, pelo centro de cada um. */
export function vizinho(atual: HTMLElement, todos: HTMLElement[], seta: string): HTMLElement | null {
  const centro = (el: HTMLElement) => {
    const r = el.getBoundingClientRect()
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 }
  }
  const a = centro(atual)
  const horizontal = seta === 'ArrowLeft' || seta === 'ArrowRight'
  const sinal = seta === 'ArrowLeft' || seta === 'ArrowUp' ? -1 : 1
  let melhor: HTMLElement | null = null
  let custo = Infinity
  for (const t of todos) {
    if (t === atual) continue
    const p = centro(t)
    const ao = horizontal ? (p.x - a.x) * sinal : (p.y - a.y) * sinal
    if (ao <= 4) continue
    const lado = Math.abs(horizontal ? p.y - a.y : p.x - a.x)
    const d = ao + lado * 2
    if (d < custo) {
      custo = d
      melhor = t
    }
  }
  return melhor
}

/** Leva o foco ao bloco e o faz a unica parada de Tab do mosaico. */
export function focarBloco(todos: HTMLElement[], alvo: HTMLElement) {
  todos.forEach((t) => (t.tabIndex = -1))
  alvo.tabIndex = 0
  alvo.focus()
}

/** onKeyDown do mosaico: as setas andam entre os elementos `[data-tile]` dentro dele. */
export function andarPelasSetas(e: KeyboardEvent<HTMLElement>) {
  if (!SETAS.includes(e.key)) return
  const todos = [...e.currentTarget.querySelectorAll<HTMLElement>('[data-tile]')]
  const atual = (e.target as HTMLElement).closest<HTMLElement>('[data-tile]')
  if (!atual) return
  e.preventDefault()
  const prox = vizinho(atual, todos, e.key)
  if (prox) focarBloco(todos, prox)
}
