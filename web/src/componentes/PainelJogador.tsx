// O painel de detalhe ao lado da lista (Elenco e Mercado, tela larga): a carta
// FUT grande do jogador em foco, o que a tela ja sabe dele e o que a ficha
// acrescenta (selecao e leitura do olheiro).
//
// Nao ha campo novo na API: a carta le a mesma ficha que o dialogo abre
// (api.ficha), guardada por id enquanto a tela nao muda (`versao`), entao
// andar pela lista com as setas nao refaz o pedido de quem ja foi visto.

import { useEffect, useRef, useState, type ReactNode } from 'react'
import { api } from '../api'
import { CartaFut } from './CartaFut'
import type { FichaJogador } from '../tipos'
import '../estilo/painel-jogador.css'

interface Props {
  /** o jogador em foco; null mostra o texto de `vazio` */
  id: number | null
  /** muda quando a tela volta do servidor: a ficha guardada pode estar velha */
  versao: unknown
  vazio: string
  aoAbrirFicha: (id: number) => void
  /** o que a tela ja tem na linha: contrato, salario, pedido... */
  dados?: [string, ReactNode][]
  /** botoes de acao do jogador (opcional) */
  acoes?: ReactNode
}

export function PainelJogador({ id, versao, vazio, aoAbrirFicha, dados, acoes }: Props) {
  const guardadas = useRef(new Map<number, FichaJogador>())
  const [, repintar] = useState(0)
  const [falhou, setFalhou] = useState(false)

  useEffect(() => {
    guardadas.current.clear()
  }, [versao])

  useEffect(() => {
    if (id === null || guardadas.current.has(id)) return
    let vivo = true
    setFalhou(false)
    api
      .ficha(id)
      .then((r) => {
        if (!vivo) return
        guardadas.current.set(id, r.ficha)
        repintar((n) => n + 1)
      })
      .catch(() => vivo && setFalhou(true))
    return () => {
      vivo = false
    }
    // `versao` entra para refazer o pedido depois que a tela recarrega
  }, [id, versao])

  const ficha = id === null ? undefined : guardadas.current.get(id)

  return (
    <aside className="painel-jogador" aria-label="Detalhe do jogador" aria-live="polite">
      {id === null ? (
        <p className="pj-vazio">{vazio}</p>
      ) : !ficha ? (
        <p className="pj-vazio">{falhou ? 'Nao deu para carregar este jogador.' : 'Carregando…'}</p>
      ) : (
        <>
          <CartaFut
            tamanho="grande"
            nome={ficha.nome}
            overall={ficha.ovr}
            posicao={ficha.pos}
            idade={ficha.idade}
            pais={ficha.pais}
            potencial={ficha.teto}
            fisico={ficha.cond}
            clube={ficha.clube === 'sem clube' ? undefined : ficha.clube}
          />
          <p className="pj-papel">
            {ficha.posicao_nome} · {ficha.clube}
          </p>
          {dados && dados.length > 0 && (
            <dl className="pj-dados">
              {dados.map(([nome, valor]) => (
                <div key={nome}>
                  <dt>{nome}</dt>
                  <dd>{valor}</dd>
                </div>
              ))}
            </dl>
          )}
          {acoes}
          <button type="button" className="bt-fantasma pj-ficha" onClick={() => aoAbrirFicha(ficha.id)}>
            Ficha completa
          </button>
        </>
      )}
    </aside>
  )
}
