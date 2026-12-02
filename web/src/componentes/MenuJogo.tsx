// O menu de utilidades do jogo, no canto do topo: Salvar, Ajuda, a chave dos
// momentos de destaque e Menu principal. Era o rodape do menu lateral; com as abas no topo ganhou este
// botao de tres pontos. Aberto, o foco vai para o primeiro item e as setas
// (cima, baixo, Home, End) andam pela lista. Esc fecha e devolve o foco ao
// botao; escolher um item tambem; tocar fora fecha; Q e E (trocar de aba)
// fecham o menu antes de a aba mudar por tras dele.

import { useEffect, useRef, useState } from 'react'
import { porque, AGUARDE } from '../motivo'
import { IconeAjuda, IconeCerto, IconeErro, IconeMais, IconeMenu, IconeSalvar, IconeSeta } from '../icones'

interface Props {
  aoSalvar: () => void
  /** salva e volta ao menu principal (trocar de slot) */
  aoMenu: () => void
  aoAjuda: () => void
  salvando: boolean
  /** os momentos-chave (contratacao, gol, titulo) estao ligados */
  momentos: boolean
  /** liga ou desliga os momentos-chave: o mesmo Config.momentos das Configuracoes */
  aoMomentos: (ligado: boolean) => void
  /** o campo 2D da partida ao vivo esta ligado */
  campo2d: boolean
  /** liga ou desliga o campo 2D: o mesmo Config.campo_2d das Configuracoes */
  aoCampo2d: (ligado: boolean) => void
  /** baixa o save deste slot como arquivo (D6) */
  aoExportar: () => void
  /** o arquivo escolhido para substituir esta carreira (o App pergunta antes) */
  aoImportar: (arquivo: File) => void
}

export function MenuJogo({ aoSalvar, aoMenu, aoAjuda, salvando, momentos, aoMomentos, campo2d, aoCampo2d, aoExportar, aoImportar }: Props) {
  const [aberto, setAberto] = useState(false)
  const raiz = useRef<HTMLDivElement>(null)
  const botao = useRef<HTMLButtonElement>(null)
  const arquivo = useRef<HTMLInputElement>(null)

  useEffect(() => {
    if (!aberto) return
    const fora = (e: PointerEvent) => {
      if (raiz.current && !raiz.current.contains(e.target as Node)) setAberto(false)
    }
    const tecla = (e: KeyboardEvent) => {
      const troca = !e.ctrlKey && !e.altKey && !e.metaKey && (e.key === 'q' || e.key === 'Q' || e.key === 'e' || e.key === 'E')
      if (e.key !== 'Escape' && !troca) return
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

  // ao abrir, o foco entra no primeiro item que nao esta desligado
  useEffect(() => {
    if (aberto) itens()[0]?.focus()
  }, [aberto])

  function itens(): HTMLButtonElement[] {
    return Array.from(raiz.current?.querySelectorAll<HTMLButtonElement>('[role^="menuitem"]:not(:disabled)') ?? [])
  }

  const aoTeclaNaLista = (e: React.KeyboardEvent) => {
    const lista = itens()
    if (lista.length === 0) return
    const i = lista.indexOf(document.activeElement as HTMLButtonElement)
    let proximo = -1
    if (e.key === 'ArrowDown') proximo = (i + 1) % lista.length
    else if (e.key === 'ArrowUp') proximo = (i - 1 + lista.length) % lista.length
    else if (e.key === 'Home') proximo = 0
    else if (e.key === 'End') proximo = lista.length - 1
    if (proximo < 0) return
    e.preventDefault()
    lista[proximo].focus()
  }

  // o foco volta ao botao antes da acao: se ela abrir um dialogo, ele toma o foco
  const escolher = (acao: () => void) => () => {
    setAberto(false)
    botao.current?.focus()
    acao()
  }

  return (
    <div className="menu-jogo" ref={raiz}>
      <button
        ref={botao}
        type="button"
        className="bt-icone"
        aria-label="Mais opções do jogo"
        aria-haspopup="menu"
        aria-expanded={aberto}
        aria-controls="menu-jogo-lista"
        title="Salvar, Ajuda, Momentos de destaque, Campo 2D e Menu principal"
        onClick={() => setAberto(!aberto)}
      >
        <IconeMais />
      </button>
      {aberto && (
        <div className="menu-jogo-lista" id="menu-jogo-lista" role="menu" aria-label="Opções do jogo" onKeyDown={aoTeclaNaLista}>
          <button type="button" role="menuitem" disabled={salvando} title={porque([[salvando, AGUARDE]], 'Salvar o jogo agora')} onClick={escolher(aoSalvar)}>
            <IconeSalvar />
            {salvando ? 'Salvando…' : 'Salvar'}
          </button>
          <button type="button" role="menuitem" onClick={escolher(aoAjuda)} title="Ajuda e atalhos">
            <IconeAjuda />
            Ajuda
          </button>
          {/* uma chave, nao uma acao: o menu fica aberto para ver o estado mudar */}
          <button
            type="button"
            role="menuitemcheckbox"
            aria-checked={momentos}
            aria-label="Momentos de destaque"
            title="Momentos de destaque: a carta do reforço, a faixa de gol e a taça do título"
            onClick={() => aoMomentos(!momentos)}
          >
            {momentos ? <IconeCerto /> : <IconeErro />}
            {`Momentos: ${momentos ? 'ligados' : 'desligados'}`}
          </button>
          <button
            type="button"
            role="menuitemcheckbox"
            aria-checked={campo2d}
            aria-label="Campo 2D"
            title="Campo 2D: a bola e as chances do jogo ao vivo, ao lado da lista de lances"
            onClick={() => aoCampo2d(!campo2d)}
          >
            {campo2d ? <IconeCerto /> : <IconeErro />}
            {`Campo 2D: ${campo2d ? 'ligado' : 'desligado'}`}
          </button>
          <button type="button" role="menuitem" disabled={salvando} title="Baixa a carreira como arquivo, para abrir em outro aparelho" onClick={escolher(aoExportar)}>
            <IconeSalvar />
            Exportar save
          </button>
          <button type="button" role="menuitem" disabled={salvando} title="Troca esta carreira pelo save de um arquivo (pergunta antes)" onClick={escolher(() => arquivo.current?.click())}>
            <IconeSeta />
            Importar save…
          </button>
          <button
            type="button"
            role="menuitem"
            disabled={salvando}
            title="Salva e volta ao menu principal (trocar de slot)"
            onClick={escolher(aoMenu)}
          >
            <IconeMenu />
            Menu principal
          </button>
        </div>
      )}
      <input
        ref={arquivo}
        type="file"
        accept=".gz,.json,application/gzip,application/json"
        hidden
        onChange={(e) => {
          const f = e.target.files?.[0]
          e.target.value = ''
          if (f) aoImportar(f)
        }}
      />
    </div>
  )
}
