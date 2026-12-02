// O jogo do meu clube, ao vivo, como no Brasfoot: o botao "Jogar" abre esta
// tela e o relogio corre. Em todo jogo meu (liga, copa, estadual) o motor joga
// o primeiro tempo antes da semana e para aos 45': o relogio vai de 0 a 45
// mostrando os lances, o intervalo pede as decisoes (mentalidade e trocas), o
// servidor termina a partida e o relogio segue de 46 ao apito com o resultado
// de verdade. Semana com outro jogo meu: o "Proximo jogo da semana" abre o
// intervalo dele, e so depois do ultimo a semana anda. Com o intervalo
// desligado, os jogos correm do inicio ao fim (modo 'inteiro').
//
// O que aparece e sempre o que o motor ja decidiu ate aquele minuto: o segundo
// tempo nao existe enquanto o tecnico nao decide o intervalo.
//
// E uma tela do jogo (Onda G, G3b), nao uma janela: ocupa a area de conteudo e o App trava o topo e as abas
// enquanto ela esta aberta. O modo 'resultado' e a mesma tela para uma partida que ja foi jogada ("Ver lance
// a lance"): o relogio corre de 0 ao apito, com o campo 2D quando as chances da partida existem.

import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { useFocoInicial } from '../foco'
import { DetalhePartida } from './Partida'
import { DecisoesIntervalo } from './Intervalo'
import { BarraDoTempo, ListaDeLances, PlacarDoJogo, TabelaEstat, Velocidades } from './PecasDoJogo'
import { lancesDaPartida, lancesDoIntervalo, placarAte, VELOCIDADES } from '../partida'
import { useGolDoJogo } from '../momentos'
import type { Intervalo as DadosIntervalo, Lado, Partida, RespostaAvanco } from '../tipos'

// O campo 2D (Campo2D.tsx) e um pedaco a parte: so baixa quando o jogo ao vivo o pede. Se o arquivo
// nao vier (sem rede, jogo atualizado com a aba aberta), fica a lista de lances de sempre.
const SEM_CAMPO = { default: (() => null) as unknown as typeof import('./Campo2D').default }
const Campo2D = lazy(() => import('./Campo2D').catch(() => SEM_CAMPO))

export type ModoJogo =
  | { tipo: 'intervalo'; dados: DadosIntervalo }
  | { tipo: 'inteiro'; resposta: RespostaAvanco }
  | { tipo: 'resultado'; partida: Partida }

interface Props {
  modo: ModoJogo
  /** o campo 2D esta ligado (Config.campo_2d) */
  campo2d: boolean
  ocupado: boolean
  /** termina a partida parada no intervalo e a semana; devolve a resposta do avanco */
  aoSegundoTempo: (tatica: string, trocas: [number, number][], desligar: boolean) => Promise<RespostaAvanco | null>
  aoTerminar: (r: RespostaAvanco) => void
  /** so no modo 'resultado': voltar para a tela de onde a partida foi aberta */
  aoFechar: () => void
}

const MEMORIA_VEL = 'jogo:velocidade'
const PAUSA_INTERVALO_MS = 1500

function lerVel() {
  try {
    const v = Number(window.localStorage.getItem(MEMORIA_VEL))
    return v >= 0 && v < VELOCIDADES.length ? v : 1
  } catch {
    return 1
  }
}

function gravarVel(v: number) {
  try {
    window.localStorage.setItem(MEMORIA_VEL, String(v))
  } catch {
    // sem armazenamento: a velocidade volta ao padrao no proximo jogo
  }
}

export function JogoAoVivo({ modo, campo2d, ocupado, aoSegundoTempo, aoTerminar, aoFechar }: Props) {
  // copa e estadual: as partidas do meu clube na semana, uma depois da outra
  const fila = useMemo(() => (modo.tipo === 'inteiro' ? modo.resposta.partidas ?? [] : []), [modo])
  const [indice, setIndice] = useState(0)
  const [final, setFinal] = useState<{ p: Partida; r: RespostaAvanco | null } | null>(
    modo.tipo === 'inteiro' && fila.length
      ? { p: fila[0], r: modo.resposta }
      : modo.tipo === 'resultado'
        ? { p: modo.partida, r: null }
        : null,
  )
  const [minuto, setMinuto] = useState(0)
  const [rodando, setRodando] = useState(true)
  const [vel, setVel] = useState(lerVel)
  const [noIntervalo, setNoIntervalo] = useState(false)
  const [detalhe, setDetalhe] = useState(false)
  const pausaFeita = useRef(false)
  const tela = useFocoInicial<HTMLElement>()

  const p = final?.p ?? null
  const lances = useMemo(
    () => (p ? lancesDaPartida(p) : modo.tipo === 'intervalo' ? lancesDoIntervalo(modo.dados) : []),
    [p, modo],
  )
  const times: [string, string] = p ? p.times : modo.tipo === 'intervalo' ? modo.dados.times : ['', '']
  const eu: Lado = p ? p.eu : modo.tipo === 'intervalo' ? modo.dados.eu : 0
  // as chances do motor (so em memoria) para o campo 2D; posse do jogo inteiro so no intervalo e no apito
  const chances = p ? p.chances : modo.tipo === 'intervalo' ? modo.dados.chances : undefined
  const comp = p ? `${p.comp} · ${p.rodada}` : modo.tipo === 'intervalo' ? modo.dados.comp : ''
  const fimJogo = p ? Math.max(90, ...lances.map((l) => l.minuto)) : 90
  // sem o resultado final, o relogio so anda ate o intervalo
  const limite = p ? fimJogo : 45
  const acabou = !!p && minuto >= fimJogo
  const decidindo = !p && minuto >= 45

  useEffect(() => {
    if (!rodando || acabou || decidindo) return
    // jogo inteiro (copa) e resultado: respira no intervalo e segue sozinho
    if (p && minuto === 45 && !pausaFeita.current && modo.tipo !== 'intervalo') {
      pausaFeita.current = true
      setNoIntervalo(true)
      const t = window.setTimeout(() => {
        setNoIntervalo(false)
        setMinuto(46)
      }, PAUSA_INTERVALO_MS / (vel + 1))
      return () => window.clearTimeout(t)
    }
    const t = window.setTimeout(() => setMinuto((m) => Math.min(limite, m + 1)), VELOCIDADES[vel].ms)
    return () => window.clearTimeout(t)
  }, [minuto, rodando, vel, acabou, decidindo, limite, p, modo.tipo])

  const vistos = lances.filter((l) => l.minuto <= minuto)
  const placar = placarAte(lances, minuto)
  const [gm, gs] = eu === 0 ? placar : [placar[1], placar[0]]
  const estado = gm > gs ? 'ok' : gm === gs ? 'atencao' : 'critico'
  const ultimoGol = [...vistos].reverse().find((l) => l.tipo === 'gol')
  const golAgora = !!ultimoGol && minuto - ultimoGol.minuto < 3 && !acabou
  // a faixa de GOL do momento-chave: so um efeito e uma chamada ao store, nao mexe no relogio
  useGolDoJogo({ lances, minuto, eu, times, velocidade: vel })

  const segundoTempo = async (tatica: string, trocas: [number, number][], desligar: boolean) => {
    const r = await aoSegundoTempo(tatica, trocas, desligar)
    if (!r) return
    // r.partida: ainda ha jogo meu na semana (o intervalo dele vem em r.intervalo)
    const meu = r.partida ?? (r.partidas ?? []).find((x) => x.times[0] === times[0] && x.times[1] === times[1])
    if (!meu) {
      aoTerminar(r)
      return
    }
    pausaFeita.current = true
    setFinal({ p: meu, r })
    setMinuto(46)
    setRodando(true)
  }

  const pular = () => setMinuto(limite)
  const proximo = () => {
    const i = indice + 1
    if (!final || i >= fila.length) return
    setIndice(i)
    pausaFeita.current = false
    setFinal({ p: fila[i], r: final.r })
    setMinuto(0)
    setRodando(true)
  }

  const fase = acabou ? 'Fim de jogo' : decidindo || noIntervalo ? 'Intervalo' : minuto === 0 ? 'Bola rolando' : minuto <= 45 ? '1o tempo' : '2o tempo'

  return (
    <section
      className="partida-tela jogo-ao-vivo"
      aria-label={`Jogo: ${times[0]} x ${times[1]}`}
      ref={tela}
      tabIndex={-1}
      onKeyDown={(e) => e.key === 'Escape' && modo.tipo === 'resultado' && aoFechar()}
    >
      <div className="partida-tela-miolo">
        <p className="tag-fraco detalhe-sub">
          {comp}
          {p?.detalhes.publico && ` · ${p.detalhes.publico}`}
        </p>
        <PlacarDoJogo
          times={times}
          eu={eu}
          placar={placar}
          relogio={decidindo ? "45'" : `${minuto}'`}
          fase={fase}
          estado={acabou ? estado : undefined}
          golAgora={golAgora}
          tamanho={44}
        />

        <BarraDoTempo minuto={minuto} fim={90} />

        {!acabou && !decidindo && (
          <div className="ao-vivo-controles">
            <button type="button" className="bt-fantasma" onClick={() => setRodando((r) => !r)}>
              {rodando ? 'Pausar' : 'Continuar'}
            </button>
            <Velocidades
              vel={vel}
              aoMudar={(i) => {
                setVel(i)
                gravarVel(i)
              }}
            />
            <button type="button" className="bt-fantasma empurra" onClick={pular}>
              {p ? 'Pular para o fim' : 'Pular para o intervalo'}
            </button>
          </div>
        )}

        {decidindo && modo.tipo === 'intervalo' && (
          <DecisoesIntervalo
            dados={modo.dados}
            ocupado={ocupado}
            aoSeguir={(tatica, trocas) => segundoTempo(tatica, trocas, false)}
            aoDesligar={() => segundoTempo(modo.dados.tatica, [], true)}
          />
        )}

        {campo2d && chances && decidindo && modo.tipo === 'intervalo' && (
          // a posse do 1o tempo: o campo e aria-hidden, entao o leitor de tela a recebe por aqui
          <p className="so-leitor">{`Posse de bola no 1o tempo: ${modo.dados.posse[0]}% x ${modo.dados.posse[1]}%`}</p>
        )}
        {campo2d && chances && (
          <Suspense fallback={null}>
            <Campo2D
              chances={chances}
              lances={lances}
              minuto={minuto}
              velocidade={vel}
              posse={acabou && p ? p.posse : decidindo && modo.tipo === 'intervalo' ? modo.dados.posse : undefined}
            />
          </Suspense>
        )}
        <ListaDeLances vistos={vistos} times={times} eu={eu} minuto={minuto} p={p} fim={fimJogo}
          meioTempo={modo.tipo === 'resultado' ? placarAte(lances, 45) : undefined} />

        {acabou && p && (
          <>
            <TabelaEstat p={p} />
            <div className="modal-acoes mt-4">
              <button type="button" className="bt-fantasma" onClick={() => setDetalhe(true)}>
                Ver notas
              </button>
              {modo.tipo === 'resultado' ? (
                <button type="button" className="bt-acao" onClick={aoFechar}>
                  Fechar
                </button>
              ) : indice + 1 < fila.length ? (
                <button type="button" className="bt-acao" onClick={proximo}>
                  Proximo jogo da semana
                </button>
              ) : final?.r?.intervalo ? (
                <button type="button" className="bt-acao" onClick={() => aoTerminar(final.r!)}>
                  Proximo jogo da semana
                </button>
              ) : (
                <button type="button" className="bt-acao" onClick={() => final?.r && aoTerminar(final.r)}>
                  Continuar
                </button>
              )}
            </div>
          </>
        )}
      </div>
      {detalhe && p && <DetalhePartida p={p} aoFechar={() => setDetalhe(false)} />}
    </section>
  )
}
