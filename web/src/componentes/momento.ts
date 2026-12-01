// O que os tres momentos-chave (Momentos.tsx) tem em comum.
//
// Um momento nao e dialogo: nao trava a tela, nao prende o foco e nao tem
// veu que pegue clique. Ele aparece por cima, se fecha sozinho depois de
// `duracaoMs`, ou na hora com Esc ou um clique nele, e (quando tomou o foco)
// devolve o foco a quem o tinha. O pai monta o componente so enquanto ele
// esta aberto e desmonta em `aoFechar`.

import { useEffect, useRef } from 'react'

export type NomeMomento = 'contratacao' | 'gol' | 'titulo'

/**
 * Ponto de extensao do som (fase 4): quem liga o som passa uma funcao que
 * toca o efeito do momento. Sem ela o momento e mudo, que e o padrao
 * (decisao do redesign: som desligado, e o arquivo de audio so carrega depois
 * que o jogador liga, por import dinamico dentro dessa funcao). Esta fase nao
 * traz nenhum arquivo de audio.
 */
export type TocarSom = (momento: NomeMomento) => void

export interface OpcoesMomento {
  /** chamado uma vez ao fechar (timer, Esc ou clique): o pai desmonta */
  aoFechar: () => void
  /** toca o efeito ao abrir; sem ele nao ha som */
  som?: TocarSom
  /** 0 = nao fecha sozinho */
  duracaoMs?: number
  /** leva o foco ao abrir e devolve ao fechar; o gol, que e rapido e frequente, nao leva */
  tomarFoco?: boolean
}

export function useMomento<T extends HTMLElement>(nome: NomeMomento, opcoes: OpcoesMomento, duracaoPadraoMs: number, tomarFocoPadrao: boolean) {
  const { aoFechar, som, duracaoMs = duracaoPadraoMs, tomarFoco = tomarFocoPadrao } = opcoes
  const alvo = useRef<T>(null)
  // o pai costuma passar uma funcao nova a cada render: o efeito nao pode reiniciar por isso
  const fechar = useRef(aoFechar)
  const tocar = useRef(som)
  useEffect(() => {
    fechar.current = aoFechar
    tocar.current = som
  })

  useEffect(() => {
    const anterior = document.activeElement instanceof HTMLElement ? document.activeElement : null
    if (tomarFoco) alvo.current?.focus({ preventScroll: true })
    tocar.current?.(nome)
    const timer = duracaoMs > 0 ? window.setTimeout(() => fechar.current(), duracaoMs) : undefined
    const aoTeclar = (e: KeyboardEvent) => {
      if (e.key === 'Escape') fechar.current()
    }
    document.addEventListener('keydown', aoTeclar)
    return () => {
      window.clearTimeout(timer)
      document.removeEventListener('keydown', aoTeclar)
      // so devolve se o foco ainda esta no momento (ou se soltou no corpo da pagina):
      // quem clicou em outro controle nesse meio tempo fica onde esta
      const atual = document.activeElement
      const noMomento = atual === document.body || atual === null || alvo.current?.contains(atual)
      if (tomarFoco && noMomento && anterior?.isConnected) anterior.focus({ preventScroll: true })
    }
  }, [nome, duracaoMs, tomarFoco])

  return alvo
}
