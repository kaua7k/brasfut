// O menu de utilidades do jogo, no canto do topo: Salvar, Ajuda e Menu
// principal. Era o rodape do menu lateral; com as abas no topo ganhou este
// botao de tres pontos. Esc fecha e devolve o foco ao botao; tocar fora tambem
// fecha; escolher um item fecha e executa.

import { useEffect, useRef, useState } from 'react'
import { porque, AGUARDE } from '../motivo'
import { IconeAjuda, IconeMais, IconeMenu, IconeSalvar } from '../icones'

interface Props {
  aoSalvar: () => void
  /** salva e volta ao menu principal (trocar de slot) */
  aoMenu: () => void
  aoAjuda: () => void
  salvando: boolean
}

export function MenuJogo({ aoSalvar, aoMenu, aoAjuda, salvando }: Props) {
  const [aberto, setAberto] = useState(false)
  const raiz = useRef<HTMLDivElement>(null)
  const botao = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    if (!aberto) return
    const fora = (e: PointerEvent) => {
      if (raiz.current && !raiz.current.contains(e.target as Node)) setAberto(false)
    }
    const tecla = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return
      setAberto(false)
      botao.current?.focus()
    }
    document.addEventListener('pointerdown', fora)
    document.addEventListener('keydown', tecla)
    return () => {
      document.removeEventListener('pointerdown', fora)
      document.removeEventListener('keydown', tecla)
    }
  }, [aberto])

  const escolher = (acao: () => void) => () => {
    setAberto(false)
    acao()
  }

  return (
    <div className="menu-jogo" ref={raiz}>
      <button
        ref={botao}
        type="button"
        className="bt-icone"
        aria-label="Mais opções do jogo"
        aria-haspopup="true"
        aria-expanded={aberto}
        aria-controls="menu-jogo-lista"
        title="Salvar, Ajuda e Menu principal"
        onClick={() => setAberto(!aberto)}
      >
        <IconeMais />
      </button>
      {aberto && (
        <div className="menu-jogo-lista" id="menu-jogo-lista">
          <button type="button" disabled={salvando} title={porque([[salvando, AGUARDE]], 'Salvar o jogo agora')} onClick={escolher(aoSalvar)}>
            <IconeSalvar />
            {salvando ? 'Salvando…' : 'Salvar'}
          </button>
          <button type="button" onClick={escolher(aoAjuda)} title="Ajuda e atalhos">
            <IconeAjuda />
            Ajuda
          </button>
          <button
            type="button"
            disabled={salvando}
            title="Salva e volta ao menu principal (trocar de slot)"
            onClick={escolher(aoMenu)}
          >
            <IconeMenu />
            Menu principal
          </button>
        </div>
      )}
    </div>
  )
}
