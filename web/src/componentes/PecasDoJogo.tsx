// As pecas de tela que o replay (AoVivo) e o jogo ao vivo (JogoAoVivo) dividem: o placar com o relogio, a barra
// do tempo, a escolha de velocidade, a lista de lances e a tabela de estatisticas do apito. Sem estado e sem
// relogio proprio: quem manda no minuto e a tela que as usa.

import { Escudo } from './Escudo'
import { descreve, VELOCIDADES, type Lance } from '../partida'
import type { Lado, Partida } from '../tipos'

interface PropsPlacar {
  times: [string, string]
  eu: Lado
  placar: [number, number]
  relogio: string
  fase: string
  /** resultado do meu clube, so depois do apito (a cor do placar) */
  estado?: string
  golAgora: boolean
  tamanho: number
}

export function PlacarDoJogo({ times, eu, placar, relogio, fase, estado, golAgora, tamanho }: PropsPlacar) {
  const time = (lado: Lado) => (
    <div className={`detalhe-time${eu === lado ? ' eu' : ''}`}>
      <Escudo nome={times[lado]} tamanho={tamanho} />
      <h2>{times[lado]}</h2>
    </div>
  )
  return (
    <div className="detalhe-placar">
      {time(0)}
      <div className="ao-vivo-centro">
        <div className={`placar-numero detalhe-gols${estado ? ` ${estado}` : ''}${golAgora ? ' gol-agora' : ''}`}>
          {placar[0]} x {placar[1]}
        </div>
        <div className="ao-vivo-relogio">{relogio}</div>
        <div className="ao-vivo-fase">{fase}</div>
      </div>
      {time(1)}
    </div>
  )
}

export function BarraDoTempo({ minuto, fim }: { minuto: number; fim: number }) {
  return (
    <div className="ao-vivo-barra" role="progressbar" aria-label="Tempo de jogo" aria-valuemin={0} aria-valuemax={fim} aria-valuenow={minuto}>
      <div className="ao-vivo-barra-cheia" style={{ width: `${(Math.min(minuto, fim) / fim) * 100}%` }} />
      <div className="ao-vivo-barra-meio" />
    </div>
  )
}

export function Velocidades({ vel, aoMudar }: { vel: number; aoMudar: (i: number) => void }) {
  return (
    <div className="segmento" role="group" aria-label="Velocidade">
      {VELOCIDADES.map((v, i) => (
        <button type="button" key={v.rotulo} className={`bt-fantasma bt-mini${i === vel ? ' ativa' : ''}`} aria-pressed={i === vel} onClick={() => aoMudar(i)}>
          {v.rotulo}
        </button>
      ))}
    </div>
  )
}

interface PropsLista {
  /** os lances ja vistos (minuto <= M), do mais antigo ao mais novo */
  vistos: Lance[]
  times: [string, string]
  eu: Lado
  minuto: number
  /** a partida terminada (o apito e as estatisticas); null enquanto o 2o tempo nao existe */
  p: Partida | null
  /** o minuto do apito final */
  fim: number
  /** com o placar do 1o tempo, a linha do intervalo entra na lista (o replay faz isso; o ao vivo nao) */
  meioTempo?: [number, number]
}

export function ListaDeLances({ vistos, times, eu, minuto, p, fim, meioTempo }: PropsLista) {
  const apito = p && minuto >= fim ? p : null
  const intervalo = meioTempo && (
    <li key="intervalo" className="ao-vivo-lance apito">
      <span className="lance-minuto">45'</span>
      <span className="lance-texto tag-fraco">
        Intervalo: {times[0]} {meioTempo[0]} x {meioTempo[1]} {times[1]}
      </span>
    </li>
  )
  return (
    <ol className="ao-vivo-lances" aria-live="polite" aria-label="Lances">
      {apito && (
        <li className="ao-vivo-lance apito">
          <span className="lance-minuto">{fim}'</span>
          <span className="lance-texto">
            <strong>
              Fim de jogo: {times[0]} {apito.placar[0]} x {apito.placar[1]} {times[1]}
            </strong>
            {apito.detalhes.decisao && <span className="txt-atencao"> · {apito.detalhes.decisao}</span>}
          </span>
        </li>
      )}
      {[...vistos].reverse().flatMap((l, i, lista) => {
        const d = descreve(l)
        const item = (
          <li key={`${l.minuto}-${l.tipo}-${i}`} className={`ao-vivo-lance ${l.tipo}${l.lado === eu ? ' meu' : ''}`}>
            <span className="lance-minuto">{l.minuto}'</span>
            <span className={`lance-marca ${l.tipo}`} aria-hidden="true" />
            <span className="lance-texto">
              <strong>{d.titulo}</strong>
              <span className="tag-fraco"> · {times[l.lado]}</span>
              {d.sub && <span className="tag-fraco"> · {d.sub}</span>}
            </span>
          </li>
        )
        // o intervalo entra entre o ultimo lance do 2o tempo e o primeiro do 1o
        const anterior = i > 0 ? lista[i - 1].minuto : Infinity
        if (intervalo && minuto >= 46 && l.minuto <= 45 && anterior > 45) return [intervalo, item]
        return [item]
      })}
      {intervalo && minuto >= 46 && !vistos.some((l) => l.minuto <= 45) && intervalo}
      {vistos.length === 0 && !apito && !(intervalo && minuto >= 46) && (
        <li className="tag-fraco">{minuto === 0 ? 'A bola vai rolar.' : 'Jogo truncado no meio de campo.'}</li>
      )}
    </ol>
  )
}

export function TabelaEstat({ p }: { p: Partida }) {
  return (
    <table className="partida-estat mt-3">
      <tbody>
        {p.detalhes.estatisticas.map((e) => (
          <tr key={e.rotulo}>
            <td className="a-direita negrito">{e.valores[0]}</td>
            <th scope="row">{e.rotulo}</th>
            <td className="negrito">{e.valores[1]}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}
