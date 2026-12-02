// Atalhos de teclado da casca: Q e E trocam de aba (anterior e proxima, com
// volta ao inicio) e Espaco faz o mesmo que o botao Avancar.
//
// A tecla so vale quando ninguem esta usando o teclado para outra coisa:
// campo de texto (input, textarea, select, contenteditable), dialogo aberto e
// qualquer combinacao com Ctrl, Alt ou Meta ficam de fora. O Espaco ainda
// espera o foco sair de botao, link e de qualquer elemento que o teclado
// alcance com Tab (linha de grade, por exemplo), onde ele ja tem outro
// significado: acionar o controle. Quem clica numa aba com o mouse ou o dedo
// perde o foco do botao (AbasTopo), entao o Espaco seguinte avanca a semana;
// quem chegou na aba com Tab continua com o Espaco ativando a aba.

import { useEffect, useRef } from 'react'

export interface Atalhos {
  /** desligado enquanto a casca nao esta na tela (abertura, escolha de clube) */
  ativo: boolean
  /** ha uma tela carregando ou uma semana andando: nada de empilhar pedidos */
  ocupado: boolean
  aoTrocarAba: (passo: -1 | 1) => void
  aoAvancar: () => void
}

const CAMPO = 'input, textarea, select, [contenteditable=""], [contenteditable="true"]'
const CONTROLE =
  'button, a[href], summary, [role="button"], [role="tab"], [role="menuitem"], [tabindex]:not([tabindex="-1"]), .mom-palco'
const DIALOGO = '.fundo-modal, [aria-modal="true"], [role="dialog"], .partida-tela'

function emCampo(alvo: EventTarget | null): boolean {
  if (!(alvo instanceof Element)) return false
  return alvo.closest(CAMPO) !== null || (alvo instanceof HTMLElement && alvo.isContentEditable)
}

export function useAtalhos(a: Atalhos) {
  // a funcao de tecla e registrada uma vez so e le sempre o valor mais novo
  const vivo = useRef(a)
  vivo.current = a

  useEffect(() => {
    const aoTecla = (e: KeyboardEvent) => {
      const atual = vivo.current
      if (!atual.ativo || e.defaultPrevented) return
      if (e.ctrlKey || e.altKey || e.metaKey) return
      if (emCampo(e.target)) return
      if (document.querySelector(DIALOGO)) return

      const tecla = e.key.toLowerCase()
      if (tecla === 'q' || tecla === 'e') {
        e.preventDefault()
        if (e.repeat || atual.ocupado) return
        atual.aoTrocarAba(tecla === 'q' ? -1 : 1)
        return
      }
      if (e.key === ' ') {
        const alvo = e.target instanceof Element ? e.target : null
        if (alvo?.closest(CONTROLE)) return
        // o Espaco rolaria a pagina: aqui ele e a acao da semana
        e.preventDefault()
        if (e.repeat || atual.ocupado) return
        atual.aoAvancar()
      }
    }
    window.addEventListener('keydown', aoTecla)
    return () => {
      window.removeEventListener('keydown', aoTecla)
    }
  }, [])
}
