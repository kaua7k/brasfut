// O campo 2D da partida ao vivo (partida 2D, ata 2026-12-01). Carrega sob demanda, dentro do
// JogoAoVivo: quem desliga a 2D, ou joga com a lista so, nao paga por ele.
//
// Desenha so o que o motor decidiu: a bola vai ao gol de quem atacou no minuto de uma chance real
// (gol, defesa, escanteio ou fora) e, fora disso, fica no meio de campo sem fingir nada; a pressao
// recente sai das chances dos ultimos minutos ("jogo truncado" quando nao houve nenhuma); cartao,
// lesao e troca aparecem por uns minutos. Nao tem jogador: o motor nao sabe posicao em campo.
//
// Sem relogio proprio: le o minuto do JogoAoVivo (campo2d.ts e a funcao pura). O movimento e so
// transition de transform/opacity; movimento reduzido, 4x e celular trocam de posicao sem trajetoria
// (campo2d.css). E enfeite: aria-hidden, o texto de verdade esta na lista de lances.

import { useMemo } from 'react'
import { campoNoMinuto, type LanceDoCampo } from '../campo2d'
import type { Chance } from '../tipos'
import '../estilo/campo2d.css'

interface Props {
  chances: Chance[]
  lances: LanceDoCampo[]
  minuto: number
  /** indice da velocidade do jogo (0 = 1x, 1 = 2x, 2 = 4x) */
  velocidade: number
  /** posse do jogo inteiro: so no intervalo e no apito final */
  posse?: [number, number]
}

const ROTULO: Record<Chance['desfecho'], string> = { gol: 'Gol', defesa: 'Defesa', escanteio: 'Escanteio', fora: 'Pra fora' }

/** onde a bola fica no gramado de 105 x 68: o mandante (lado 0) ataca o gol da direita */
function ponto(b: { lado: 0 | 1; desfecho: Chance['desfecho'] } | null, minuto: number): [number, number] {
  if (!b) return [52.5, 34]
  const dir = b.lado === 0
  const x = (perto: number) => (dir ? 105 - perto : perto)
  const alto = minuto % 2 === 0
  switch (b.desfecho) {
    case 'gol':
      return [x(1.5), 34]
    case 'defesa':
      return [x(9), alto ? 30 : 38]
    case 'escanteio':
      return [x(1.5), alto ? 2 : 66]
    default:
      return [x(4), alto ? 18 : 50]
  }
}

export default function Campo2D({ chances, lances, minuto, velocidade, posse }: Props) {
  const c = useMemo(() => campoNoMinuto(chances, lances, minuto), [chances, lances, minuto])
  const [x, y] = ponto(c.bola, minuto)
  const [a, b] = c.pressao
  return (
    <div
      className="campo2d"
      data-vel={velocidade}
      data-minuto={minuto}
      data-placar={`${c.placar[0]}-${c.placar[1]}`}
      data-bola={c.bola?.desfecho ?? ''}
      data-pressao={`${a}-${b}`}
      aria-hidden="true"
    >
      <div className="campo2d-palco">
        <svg viewBox="0 0 105 68" className="campo2d-gramado" focusable="false">
          <rect width="105" height="68" className="campo2d-fundo" />
          <path className="campo2d-cal" d="M52.5 0V68M0 13.85h16.5v40.3H0M105 13.85H88.5v40.3H105M0 24.85h5.5v18.3H0M105 24.85h-5.5v18.3H105" />
          <circle className="campo2d-cal" cx="52.5" cy="34" r="9.15" />
          <g className="campo2d-bola" style={{ transform: `translate(${x}px, ${y}px)` }}>
            <circle key={c.bola ? minuto : 'meio'} className={`campo2d-bolinha${c.bola ? ` ${c.bola.desfecho}` : ''}`} r="1.8" />
          </g>
        </svg>
        <div className="campo2d-icones">
          {(['0', '1'] as const).map((lado) => (
            <span key={lado} className="campo2d-lado">
              {c.icones
                .filter((i) => String(i.lado) === lado)
                .map((i) => (
                  <span key={`${i.minuto}-${i.tipo}`} className={`campo2d-icone ${i.tipo}`} />
                ))}
            </span>
          ))}
        </div>
      </div>
      <div className="campo2d-rodape">
        <span className="campo2d-rotulo" key={c.bola ? minuto : 'x'}>
          {c.bola ? ROTULO[c.bola.desfecho] : ''}
        </span>
        <span className="campo2d-pressao-texto">{c.truncado ? 'Jogo truncado' : `Pressão ${a} x ${b}`}</span>
        {posse && <span className="campo2d-posse">{`Posse ${posse[0]}% x ${posse[1]}%`}</span>}
      </div>
      <div className={`campo2d-pressao${c.truncado ? ' truncado' : ''}`}>
        <span className="campo2d-pressao-cheia" style={{ transform: `scaleX(${c.truncado ? 0 : a / (a + b)})` }} />
      </div>
    </div>
  )
}
