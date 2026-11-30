// O rosto de cada jogador, desenhado a partir do nome.
//
// Nao ha foto nem arquivo: um SVG pequeno (uns dez nos) em que tom de pele,
// cor e corte de cabelo, barba e largura do rosto saem de um hash do nome. O
// mesmo nome da sempre o mesmo rosto (sem sorteio em tempo de execucao), em
// qualquer aparelho. A camisa usa as cores do clube do mapa de escudos
// (componentes/Escudo.tsx); sem clube, ou clube fora do mapa, fica cinza.
// As cores fixas (pele, cabelo) moram em classes de estilo/pecas.css, que
// leem os tokens --av-*: o TSX so passa o indice.

import { useMemo } from 'react'
import { useEscudo } from './Escudo'
import '../estilo/pecas.css'

const CABELOS = [
  // raspado
  'M21 25 C21 14.5 43 14.5 43 25 C40 20 24 20 21 25Z',
  // curto
  'M20.5 27 C19 12 45 12 43.5 27 C42 21 36 18.5 32 18.5 C28 18.5 22 21 20.5 27Z',
  // volume no topo
  'M19.5 26 C15 9 49 7 44.5 26 C43 18.5 38 15.5 32 15.5 C26 15.5 21 18.5 19.5 26Z',
  // black power
  'M32 7 C19 7 14 18 17.5 29 C18.5 22.5 22 19.5 32 19.5 C42 19.5 45.5 22.5 46.5 29 C50 18 45 7 32 7Z',
  // moicano
  'M27.5 11 H36.5 L37.5 25 C35.5 20 28.5 20 26.5 25Z',
  // comprido
  'M19 29 C15.5 10 48.5 10 45 29 L45 37 C43 31 43.5 25 42 22.5 C38 17.5 26 17.5 22 22.5 C20.5 25 21 31 19 37Z',
]

/** FNV-1a de 32 bits sobre o nome sem acento nem caixa: estavel e sem dependencia. */
function hash(nome: string): number {
  const limpo = nome.normalize('NFD').replace(/[̀-ͯ]/g, '').trim().toLowerCase()
  let h = 0x811c9dc5
  for (let i = 0; i < limpo.length; i++) {
    h ^= limpo.charCodeAt(i)
    h = Math.imul(h, 0x01000193)
  }
  return h >>> 0
}

/** Os tracos do rosto, tirados de fatias independentes do hash (mulberry32). */
export function tracos(nome: string) {
  let s = hash(nome)
  const prox = (n: number) => {
    s = (s + 0x6d2b79f5) | 0
    let t = Math.imul(s ^ (s >>> 15), 1 | s)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return (((t ^ (t >>> 14)) >>> 0) % n)
  }
  const pele = prox(6)
  const cabelo = prox(6)
  const corte = prox(CABELOS.length)
  const barba = prox(4) === 0
  const largo = prox(2) === 0
  return { pele, cabelo, corte, barba, largo }
}

interface Props {
  /** nome do jogador: e o que decide o rosto */
  nome: string
  /** nome do clube, como o servidor manda: a camisa leva as cores dele */
  clube?: string
  /** lado em px; o desenho e quadrado e fica redondo */
  tamanho?: number
}

/** Enfeite: o nome do jogador ja esta escrito ao lado, entao o SVG fica fora da leitura de tela. */
export function Avatar({ nome, clube, tamanho = 48 }: Props) {
  const t = useMemo(() => tracos(nome), [nome])
  const e = useEscudo(clube)
  const rx = t.largo ? 12 : 11
  return (
    <svg className="avatar-svg" width={tamanho} height={tamanho} viewBox="0 0 64 64" aria-hidden="true">
      <rect className="av-fundo" width="64" height="64" />
      <path className={e ? 'av-camisa' : 'av-camisa neutra'} fill={e?.cor1} d="M6 66 C6 51 17 44.5 26 43.5 H38 C47 44.5 58 51 58 66Z" />
      <path className={e ? 'av-gola' : 'av-gola neutra'} fill={e?.cor2} d="M26 43.5 L32 52 L38 43.5Z" />
      <rect className={`av-pele p${t.pele}`} x="28" y="36" width="8" height="9" />
      <ellipse className={`av-pele p${t.pele}`} cx="32" cy="27" rx={rx} ry="13.5" />
      <path className={`av-cabelo c${t.cabelo}`} d={CABELOS[t.corte]} />
      <circle className="av-olho" cx="27.5" cy="28" r="1.4" />
      <circle className="av-olho" cx="36.5" cy="28" r="1.4" />
      <path className="av-boca" d="M28.5 34.5 Q32 36.8 35.5 34.5" />
      {t.barba && <path className={`av-cabelo c${t.cabelo} barba`} d="M21.5 30 Q21.5 41.5 32 41.5 Q42.5 41.5 42.5 30 Q40 37 32 37 Q24 37 21.5 30Z" />}
    </svg>
  )
}
