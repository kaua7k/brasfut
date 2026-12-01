// O campo grande da Escalacao: o XI na formacao do motor, uma ficha por titular.
//
// O gramado e um SVG nosso (faixas e linhas), sem imagem. As coordenadas vem
// prontas do Python (api/campo.py); aqui so se pinta. Cada ficha e um botao:
// clicar (ou Tab + Enter/Espaco) marca o jogador para a troca; duplo clique abre
// a ficha. A cor nunca e a unica voz: o fisico e sempre escrito, e o motivo de
// cada alerta (improviso, desgaste, pendurado) aparece por escrito na lista de
// atencao embaixo do campo.

import type { CSSProperties } from 'react'
import { useTelaEstreita } from '../estreita'
import type { JogadorEmCampo } from '../tipos'
import '../estilo/telas-escalacao.css'
import { Avatar } from './Avatar'
import { seloOvr } from './Celulas'

/** Abaixo disto o titular esta cansado: o Painel usa o mesmo corte (dto.LIMITE_CANSADO). */
export const LIMITE_CANSADO = 70

function descrever(j: JogadorEmCampo, novaVaga = false) {
  const partes = [
    `${j.nome}${j.capitao ? ' (capitao)' : ''}, ${j.pos}${j.improvisado ? ` jogando de ${j.vaga}` : ''}`,
    `overall ${j.ovr}`,
    `fisico ${j.cond}`,
  ]
  if (j.obs) partes.push(j.obs)
  if (novaVaga) partes.push('nova vaga')
  return partes.join(', ')
}

function Gramado({ vertical }: { vertical: boolean }) {
  // campo de 105 x 68 (de lado) ou 68 x 105 (em pe): 12 faixas de 8,75
  const [w, h] = vertical ? [68, 105] : [105, 68]
  const faixas = Array.from({ length: 6 }, (_, i) => i * 2 + 1)
  const passo = (vertical ? h : w) / 12
  return (
    <svg className="esc-gramado" viewBox={`0 0 ${w} ${h}`} preserveAspectRatio="none" aria-hidden="true">
      {faixas.map((i) =>
        vertical ? (
          <rect key={i} className="esc-faixa" x={0} y={i * passo} width={w} height={passo} />
        ) : (
          <rect key={i} className="esc-faixa" x={i * passo} y={0} width={passo} height={h} />
        ),
      )}
      <g className="esc-linhas">
        {vertical ? (
          <>
            <rect x={2} y={2} width={w - 4} height={h - 4} />
            <line x1={2} y1={h / 2} x2={w - 2} y2={h / 2} />
            <circle cx={w / 2} cy={h / 2} r={9.15} />
            <rect x={w / 2 - 20.15} y={2} width={40.3} height={16.5} />
            <rect x={w / 2 - 9.15} y={2} width={18.3} height={5.5} />
            <rect x={w / 2 - 20.15} y={h - 18.5} width={40.3} height={16.5} />
            <rect x={w / 2 - 9.15} y={h - 7.5} width={18.3} height={5.5} />
          </>
        ) : (
          <>
            <rect x={2} y={2} width={w - 4} height={h - 4} />
            <line x1={w / 2} y1={2} x2={w / 2} y2={h - 2} />
            <circle cx={w / 2} cy={h / 2} r={9.15} />
            <rect x={2} y={h / 2 - 20.15} width={16.5} height={40.3} />
            <rect x={2} y={h / 2 - 9.15} width={5.5} height={18.3} />
            <rect x={w - 18.5} y={h / 2 - 20.15} width={16.5} height={40.3} />
            <rect x={w - 7.5} y={h / 2 - 9.15} width={5.5} height={18.3} />
          </>
        )}
      </g>
      <circle className="esc-ponto" cx={w / 2} cy={h / 2} r={0.6} />
    </svg>
  )
}

interface Props {
  jogadores: JogadorEmCampo[]
  vagasAbertas: number
  /** clube do jogador: a camisa do avatar leva as cores dele */
  clube: string
  /** Sem aoMarcar o campo e so leitura (previa do editor de formacao): as fichas nao sao botoes. */
  marcados?: Set<number>
  novaVaga?: Set<number>
  aoMarcar?: (id: number) => void
  aoAbrir?: (id: number) => void
}

export function CampoTime({ jogadores, vagasAbertas, clube, marcados, novaVaga, aoMarcar, aoAbrir }: Props) {
  // no celular o campo fica em pe: gol embaixo, ataque em cima
  const vertical = useTelaEstreita()
  // o motor deixa as pontas em 14 e 86: abrir para 12 e 88 da folga as fichas da mesma linha
  const abrir = (y: number) => 12 + ((y - 14) * 76) / 72
  const ponto = (x: number, y: number): CSSProperties =>
    vertical ? { left: `${abrir(y)}%`, top: `${100 - x}%` } : { left: `${x}%`, top: `${abrir(y)}%` }
  return (
    <div className={`esc-campo${vertical ? ' em-pe' : ''}`}>
      <Gramado vertical={vertical} />
      {jogadores.map((j) => {
        const nova = novaVaga?.has(j.id) ?? false
        const marcado = marcados?.has(j.id) ?? false
        const classe = ['esc-ficha', j.estado, j.cond < LIMITE_CANSADO ? 'cansado' : '', marcado ? 'escolhido' : '', nova ? 'nova-vaga' : '']
        const miolo = (
          <>
            <span className="esc-retrato">
              <Avatar nome={j.nome} clube={clube} tamanho={48} />
              <span className="esc-ovr">{seloOvr(j.ovr)}</span>
              {j.capitao && <span className="esc-cap selo-capitao" aria-hidden="true">C</span>}
            </span>
            <span className="esc-placa">
              <span className="esc-nome">{j.curto}</span>
              <span className="esc-meta">
                <span className={`esc-vaga${j.improvisado ? ' improvisado' : ''}`}>
                  {j.improvisado ? `${j.pos}>${j.vaga}` : j.vaga}
                </span>
                <span className="esc-fis">{j.cond}</span>
              </span>
              <span className="esc-barra" aria-hidden="true">
                <i style={{ width: `${Math.max(0, Math.min(100, j.cond))}%` }} />
              </span>
              {nova && <span className="selo-nova-vaga">nova vaga</span>}
            </span>
          </>
        )
        const comum = { className: classe.filter(Boolean).join(' '), style: ponto(j.x, j.y), 'aria-label': descrever(j, nova) }
        if (!aoMarcar) {
          return (
            <div key={j.id} role="img" title={descrever(j, nova)} {...comum}>
              {miolo}
            </div>
          )
        }
        return (
          <button
            key={j.id}
            type="button"
            title={`${descrever(j, nova)}. Clique marca para trocar; duplo clique abre a ficha.`}
            aria-pressed={marcado}
            // o duplo clique abre a ficha: o segundo clique (detail 2) nao desmarca
            onClick={(e) => e.detail < 2 && aoMarcar(j.id)}
            onDoubleClick={() => aoAbrir?.(j.id)}
            {...comum}
          >
            {miolo}
          </button>
        )
      })}
      {/* vaga sem ninguem apto: o campo mostra o buraco, nao o esconde */}
      {Array.from({ length: Math.max(0, vagasAbertas) }, (_, i) => (
        <div
          key={`vazia-${i}`}
          className="esc-ficha vazia"
          style={vertical ? { left: `${18 + i * 14}%`, top: '50%' } : { left: '50%', top: `${22 + i * 14}%` }}
          title="Sem jogador apto para esta vaga"
        >
          <span className="esc-retrato">
            <span className="esc-oco">?</span>
          </span>
          <span className="esc-placa">
            <span className="esc-nome">vaga aberta</span>
          </span>
        </div>
      ))}
    </div>
  )
}
