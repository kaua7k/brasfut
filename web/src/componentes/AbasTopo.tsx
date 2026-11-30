// As abas do topo no lugar do menu lateral: seis abas e, embaixo, uma segunda
// fileira discreta com as telas da aba aberta (o mosaico de cada aba so chega
// na fase 3 do redesign; ate la a sub-aba e o caminho para as telas).
//
// Navegavel por teclado (Tab e Enter), aria-current na aba e na tela abertas e
// foco visivel. No celular a fileira rola na horizontal sem barra de rolagem e
// a aba ativa fica sempre a vista.

import { useEffect, useRef } from 'react'
import { ABAS, NOME_DA_TELA, abaDaTela, telasProntas, type Aba } from '../navegacao'
import type { ItemMenu } from '../tipos'

interface Props {
  menu: ItemMenu[]
  /** o id da tela aberta (o mesmo do hash) */
  atual: string
  /** o que o Espaco faz agora, como no botao ("Avancar semana") */
  acaoEspaco: string
  aoAba: (aba: Aba) => void
  aoTela: (id: string) => void
}

/** Tocar com o dedo ou o mouse tira o foco do botao: o Espaco seguinte avanca a semana. */
function aoTocar(e: React.MouseEvent<HTMLButtonElement>, acao: () => void) {
  // detail 0 e o clique feito pelo teclado (Enter): o foco fica onde esta
  if (e.detail > 0) e.currentTarget.blur()
  acao()
}

export function AbasTopo({ menu, atual, acaoEspaco, aoAba, aoTela }: Props) {
  const abaAtual = abaDaTela(atual)
  const telas = abaAtual ? telasProntas(abaAtual, menu) : []
  const trilho = useRef<HTMLDivElement>(null)
  const subtrilho = useRef<HTMLDivElement>(null)

  // a aba (e a sub-aba) ativa nunca fica escondida na rolagem lateral
  useEffect(() => {
    for (const raiz of [trilho.current, subtrilho.current]) {
      const ativa = raiz?.querySelector<HTMLElement>('[aria-current="page"]')
      ativa?.scrollIntoView({ inline: 'center', block: 'nearest' })
    }
  }, [atual])

  return (
    <div className="navtopo">
      <nav className="abas-topo" aria-label="Telas do jogo">
        <kbd className="tecla" aria-hidden="true" title="Aba anterior">Q</kbd>
        <div className="abas-topo-trilho" ref={trilho}>
          {ABAS.map((aba) => {
            const abertas = telasProntas(aba, menu)
            const ativa = aba.id === abaAtual?.id
            return (
              <button
                key={aba.id}
                type="button"
                className={`aba-topo${ativa ? ' ativa' : ''}`}
                disabled={abertas.length === 0}
                aria-current={ativa ? 'page' : undefined}
                onClick={(e) => aoTocar(e, () => aoAba(aba))}
              >
                {aba.nome}
              </button>
            )
          })}
        </div>
        <kbd className="tecla" aria-hidden="true" title="Próxima aba">E</kbd>
        <span className="abas-topo-dica" aria-hidden="true">
          <kbd className="tecla tecla-larga">Espaço</kbd>
          {acaoEspaco.toLowerCase()}
        </span>
      </nav>

      {abaAtual && telas.length > 1 && (
        <nav className="subabas-topo" aria-label={`Telas de ${abaAtual.nome}`}>
          <div className="subabas-topo-trilho" ref={subtrilho}>
            {telas.map((id) => (
              <button
                key={id}
                type="button"
                className={`subaba-topo${id === atual ? ' ativa' : ''}`}
                aria-current={id === atual ? 'page' : undefined}
                onClick={(e) => aoTocar(e, () => aoTela(id))}
              >
                {NOME_DA_TELA[id] ?? id}
              </button>
            ))}
          </div>
        </nav>
      )}
    </div>
  )
}
