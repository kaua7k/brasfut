// A ajuda e a apresentacao da carreira nova, que ate aqui so existiam na
// janela tkinter. O texto vem da API (dto.ajuda / dto.boas_vindas): os numeros
// (janela, confianca) saem do motor e nao envelhecem quando a regra muda.

import { useEffect, useRef, useState } from 'react'
import { Escudo } from './Escudo'
import type { Ajuda as DadosAjuda, BoasVindas as DadosBoasVindas, ItemAjuda } from '../tipos'

function Lista({ itens }: { itens: ItemAjuda[] }) {
  return (
    <dl className="ajuda-lista">
      {itens.map((i) => (
        <div key={i.nome}>
          <dt>{i.nome}</dt>
          <dd>{i.texto}</dd>
        </div>
      ))}
    </dl>
  )
}

/** Os atalhos de teclado da casca (atalhos.ts). Texto daqui: nao depende do motor. */
const ATALHOS: ItemAjuda[] = [
  { nome: 'Q', texto: 'Vai para a aba anterior (Central, Elenco, Transferências, Competições, Clube, Carreira). Na primeira, volta para a última.' },
  { nome: 'E', texto: 'Vai para a próxima aba. Na última, volta para a primeira. Cada aba abre na tela em que você estava; tocar na aba em que já está volta à primeira tela dela.' },
  { nome: 'Espaço', texto: 'Faz o mesmo que o botão de avançar do topo: joga a semana (ou a rodada) sem assistir. Com o foco num botão, aba ou linha de lista (chegando por Tab), o Espaço aciona esse item em vez de avançar.' },
  { nome: 'Tab e Enter', texto: 'Percorrem as abas e as telas de cada aba; a aba aberta fica marcada.' },
  { nome: 'Esc', texto: 'Fecha a janela aberta.' },
  { nome: 'Quando não valem', texto: 'Com o cursor num campo de texto ou lista, com uma janela aberta, enquanto o jogo responde ao último pedido e junto de Ctrl, Alt ou Cmd.' },
]

/** O foco vai para a janela ao abrir, e Esc fecha - igual ao Resumo. */
function useFoco() {
  const caixa = useRef<HTMLDivElement>(null)
  useEffect(() => {
    caixa.current?.focus({ preventScroll: true })
  }, [])
  return caixa
}

interface PropsAjuda {
  ajuda: DadosAjuda
  aoFechar: () => void
}

export function Ajuda({ ajuda, aoFechar }: PropsAjuda) {
  const [aba, setAba] = useState<'telas' | 'termos' | 'atalhos'>('telas')
  const caixa = useFoco()
  return (
    <div
      className="fundo-modal"
      role="dialog"
      aria-modal="true"
      aria-label="Ajuda"
      onKeyDown={(e) => e.key === 'Escape' && aoFechar()}
    >
      <div className="modal modal-largo dlg" ref={caixa} tabIndex={-1}>
        <header className="dlg-cab">
          <div className="dlg-textos">
            <div className="dlg-kicker">Manual do técnico</div>
            <h2>Ajuda</h2>
            <div className="dlg-sub">O que cada tela faz, o que os termos querem dizer e os atalhos do teclado.</div>
          </div>
        </header>
        <div className="dlg-corpo">
        <div className="abas mb-2" role="tablist">
          {(
            [
              ['telas', 'As telas'],
              ['termos', 'Termos do jogo'],
              ['atalhos', 'Atalhos'],
            ] as const
          ).map(([k, rotulo]) => (
            <button
              key={k}
              type="button"
              role="tab"
              aria-selected={aba === k}
              className={aba === k ? 'bt-acao bt-mini' : 'bt-fantasma bt-mini'}
              onClick={() => setAba(k)}
            >
              {rotulo}
            </button>
          ))}
        </div>
        <Lista itens={aba === 'telas' ? ajuda.telas : aba === 'termos' ? ajuda.termos : ATALHOS} />
        </div>
        <div className="modal-acoes">
          <button type="button" className="bt-acao bt-media" onClick={aoFechar}>
            Fechar
          </button>
        </div>
      </div>
    </div>
  )
}

interface PropsBoasVindas {
  dados: DadosBoasVindas
  aoVerAjuda: () => void
  aoFechar: () => void
}

export function BoasVindas({ dados, aoVerAjuda, aoFechar }: PropsBoasVindas) {
  const caixa = useFoco()
  return (
    <div
      className="fundo-modal"
      role="dialog"
      aria-modal="true"
      aria-label={`Bem-vindo ao ${dados.clube}`}
      onKeyDown={(e) => e.key === 'Escape' && aoFechar()}
    >
      <div className="modal modal-largo dlg" ref={caixa} tabIndex={-1}>
        <header className="dlg-cab">
          <Escudo nome={dados.clube} tamanho={38} />
          <div className="dlg-textos">
            <div className="dlg-kicker">Bem-vindo</div>
            <h2>Você é o técnico do {dados.clube}</h2>
            <div className="dlg-sub">{dados.linha}</div>
          </div>
        </header>
        <div className="dlg-corpo">

        <div className="painel-titulo mt-3 mb-2">O que a diretoria espera</div>
        <p className="mb-0 txt-atencao">{dados.objetivo}</p>
        <p className="mt-1 txt-p txt-fraco">{dados.aviso}</p>

        <div className="painel-titulo mt-3 mb-2">Os três passos para começar</div>
        <ol className="ajuda-lista">
          {dados.passos.map((p) => (
            <li key={p.nome}>
              <strong>{p.nome}</strong>: {p.texto}
            </li>
          ))}
        </ol>

        <div className="painel-titulo mt-3 mb-2">Sem pressa</div>
        <p className="mb-0 txt-p">{dados.sem_pressa}</p>
        </div>

        <div className="modal-acoes">
          <button type="button" className="bt-fantasma bt-media" onClick={aoVerAjuda}>
            Ver a ajuda completa
          </button>
          <button type="button" className="bt-acao bt-media" onClick={aoFechar}>
            Começar
          </button>
        </div>
      </div>
    </div>
  )
}
