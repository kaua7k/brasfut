// A partida lance a lance: o relogio corre de 0 a 90 e o placar, os cartoes,
// as trocas e as mudancas de mentalidade aparecem no minuto em que o motor os
// registrou. O jogo ja foi simulado inteiro; aqui so se assiste de novo, na
// ordem. Estatisticas (posse, chutes) so aparecem no apito final: o motor
// guarda o total, nao o minuto a minuto, e inventar a curva seria mentir.
//
// Tudo vem no mesmo objeto Partida do resumo, sem outra chamada a API. Os lances, o ritmo do relogio e as pecas
// de tela sao os mesmos do jogo ao vivo (partida.ts e PecasDoJogo.tsx).

import { useEffect, useMemo, useRef, useState } from 'react'
import { useFocoInicial } from '../foco'
import { DetalhePartida } from './Partida'
import { BarraDoTempo, ListaDeLances, PlacarDoJogo, TabelaEstat, Velocidades } from './PecasDoJogo'
import { useGolDoJogo } from '../momentos'
import { lancesDaPartida, placarAte, VELOCIDADES } from '../partida'
import type { Partida } from '../tipos'

// o intervalo segura o relogio um pouco antes do segundo tempo
const PAUSA_INTERVALO_MS = 2500

function fase(minuto: number, fim: number, noIntervalo: boolean) {
  if (minuto >= fim) return 'Fim de jogo'
  if (noIntervalo) return 'Intervalo'
  if (minuto === 0) return 'Antes do apito'
  return minuto <= 45 ? '1o tempo' : '2o tempo'
}

export function AoVivo({ p, aoFechar }: { p: Partida; aoFechar: () => void }) {
  const lances = useMemo(() => lancesDaPartida(p), [p])
  const fim = Math.max(90, ...lances.map((l) => l.minuto))
  const [minuto, setMinuto] = useState(0)
  const [rodando, setRodando] = useState(true)
  const [vel, setVel] = useState(0)
  const [noIntervalo, setNoIntervalo] = useState(false)
  const [detalhe, setDetalhe] = useState(false)
  const intervaloFeito = useRef(false)
  const caixa = useFocoInicial()

  const acabou = minuto >= fim

  useEffect(() => {
    if (!rodando || acabou) return
    if (minuto === 45 && !intervaloFeito.current) {
      intervaloFeito.current = true
      setNoIntervalo(true)
      const t = window.setTimeout(() => {
        setNoIntervalo(false)
        setMinuto(46)
      }, PAUSA_INTERVALO_MS / (vel + 1))
      return () => window.clearTimeout(t)
    }
    const t = window.setTimeout(() => setMinuto((m) => Math.min(fim, m + 1)), VELOCIDADES[vel].ms)
    return () => window.clearTimeout(t)
  }, [minuto, rodando, vel, acabou, fim])

  const vistos = lances.filter((l) => l.minuto <= minuto)
  const placar = placarAte(lances, minuto)
  const meioTempo = placarAte(lances, 45)
  const ultimoGol = [...vistos].reverse().find((l) => l.tipo === 'gol')
  const golAgora = !!ultimoGol && minuto - ultimoGol.minuto < 3 && !acabou
  // a faixa de GOL do momento-chave: so um efeito e uma chamada ao store, nao mexe no relogio
  useGolDoJogo({ lances, minuto, eu: p.eu, times: p.times, velocidade: vel })

  const pular = () => {
    intervaloFeito.current = true
    setNoIntervalo(false)
    setMinuto(fim)
  }
  const pausarOuSeguir = () => {
    if (noIntervalo) {
      setNoIntervalo(false)
      setMinuto(46)
      setRodando(true)
      return
    }
    setRodando((r) => !r)
  }

  if (detalhe) return <DetalhePartida p={p} aoFechar={() => setDetalhe(false)} />

  return (
    <div
      className="fundo-modal"
      role="dialog"
      aria-modal="true"
      aria-label={`Ao vivo: ${p.times[0]} x ${p.times[1]}`}
      onClick={aoFechar}
      onKeyDown={(e) => {
        e.stopPropagation()
        if (e.key === 'Escape') aoFechar()
        // espaco pausa quando o foco esta na janela (num botao, o espaco e do botao)
        if (e.key === ' ' && (e.target === e.currentTarget || e.target === caixa.current)) {
          e.preventDefault()
          pausarOuSeguir()
        }
      }}
    >
      <div className="modal modal-largo ao-vivo" ref={caixa} tabIndex={-1} onClick={(e) => e.stopPropagation()}>
        <p className="tag-fraco detalhe-sub">
          {p.comp} · {p.rodada}
          {p.detalhes.publico && ` · ${p.detalhes.publico}`}
        </p>
        <PlacarDoJogo
          times={p.times}
          eu={p.eu}
          placar={placar}
          relogio={`${minuto}'`}
          fase={fase(minuto, fim, noIntervalo)}
          estado={acabou ? p.estado : undefined}
          golAgora={golAgora}
          tamanho={48}
        />

        <BarraDoTempo minuto={minuto} fim={fim} />

        {!acabou && (
          <div className="ao-vivo-controles">
            <button type="button" className="bt-acao" onClick={pausarOuSeguir}>
              {noIntervalo ? 'Comecar o 2o tempo' : rodando ? 'Pausar' : 'Continuar'}
            </button>
            <Velocidades vel={vel} aoMudar={setVel} />
            <button type="button" className="bt-fantasma empurra" onClick={pular}>
              Pular para o fim
            </button>
          </div>
        )}

        <ListaDeLances vistos={vistos} times={p.times} eu={p.eu} minuto={minuto} p={p} fim={fim} meioTempo={meioTempo} />

        {acabou && <TabelaEstat p={p} />}

        <div className="modal-acoes mt-4">
          {acabou && (
            <button type="button" className="bt-fantasma" onClick={() => setDetalhe(true)}>
              Ver notas
            </button>
          )}
          <button type="button" className={acabou ? 'bt-acao' : 'bt-fantasma'} onClick={aoFechar}>
            Fechar
          </button>
        </div>
      </div>
    </div>
  )
}
