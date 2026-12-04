// O que a partida em tela (JogoAoVivo, ao vivo e resultado) usa, sem tela: os lances da partida na
// ordem em que o motor os registrou, o texto de cada um, o placar num minuto e o ritmo do relogio.
// Funcoes puras do minuto: quem manda no relogio e a tela, e so entra o que tem minuto <= M.

import { createContext } from 'react'
import type { Intervalo, Lado, Partida } from './tipos'

/** abre a tela da partida (modo resultado) para uma partida ja jogada; o App prove, quem nao tem o provedor esconde o botao */
export const AbrirPartida = createContext<((p: Partida) => void) | null>(null)

export type TipoLance = 'gol' | 'amarelo' | 'vermelho' | 'segundo_amarelo' | 'substituicao' | 'lesao' | 'instrucao'

export interface Lance {
  minuto: number
  lado: Lado
  tipo: TipoLance
  texto: string
  extra: string
}

/** milissegundos por minuto de jogo em cada velocidade (1x: ~40 s por partida de 90') */
export const VELOCIDADES = [
  { rotulo: '1x', ms: 450 },
  { rotulo: '2x', ms: 220 },
  { rotulo: '4x', ms: 100 },
]

// mesma ordem dentro do minuto: o gol antes do cartao que veio da comemoracao
const ORDEM: Record<TipoLance, number> = {
  gol: 0, amarelo: 1, segundo_amarelo: 2, vermelho: 3, lesao: 4, substituicao: 5, instrucao: 6,
}

export function lancesDaPartida(p: Partida): Lance[] {
  return [
    ...p.gols.map((g) => ({ minuto: g.minuto, lado: g.lado, tipo: 'gol' as const, texto: g.autor, extra: g.assist })),
    ...p.cartoes.map((c) => ({ minuto: c.minuto, lado: c.lado, tipo: c.tipo, texto: c.nome, extra: '' })),
    ...p.detalhes.subs.map((s) => ({
      minuto: s.minuto, lado: s.lado, tipo: 'substituicao' as const, texto: `entra ${s.entra}`, extra: `sai ${s.sai}`,
    })),
    ...p.detalhes.lesoes.map((l) => ({ minuto: l.minuto, lado: l.lado, tipo: 'lesao' as const, texto: l.nome, extra: '' })),
    ...p.instrucoes.map((x) => ({
      minuto: x.minuto, lado: x.lado, tipo: 'instrucao' as const, texto: `passa a jogar ${x.tatica}`, extra: x.motivo,
    })),
  ].sort((a, b) => a.minuto - b.minuto || ORDEM[a.tipo] - ORDEM[b.tipo])
}

/** o formato do intervalo (dto.intervalo) no formato do lance a lance */
export function lancesDoIntervalo(d: Intervalo): Lance[] {
  return d.lances.map((l) => {
    const tipo = (['gol', 'amarelo', 'vermelho', 'lesao', 'substituicao'].includes(l.tipo)
      ? l.tipo
      : 'instrucao') as Lance['tipo']
    if (tipo === 'gol') return { minuto: l.minuto, lado: l.lado, tipo, texto: l.texto, extra: l.extra.replace(/^assist\. /, '') }
    if (tipo === 'substituicao') return { minuto: l.minuto, lado: l.lado, tipo, texto: l.texto, extra: l.extra }
    return { minuto: l.minuto, lado: l.lado, tipo, texto: l.texto, extra: '' }
  })
}

export function placarAte(lances: Lance[], minuto: number): [number, number] {
  const p: [number, number] = [0, 0]
  for (const l of lances) if (l.tipo === 'gol' && l.minuto <= minuto) p[l.lado] += 1
  return p
}

export function descreve(l: Lance) {
  switch (l.tipo) {
    case 'gol':
      return { titulo: `GOL! ${l.texto}`, sub: l.extra ? `assistência de ${l.extra}` : '' }
    case 'amarelo':
      return { titulo: `Amarelo para ${l.texto}`, sub: '' }
    case 'segundo_amarelo':
      return { titulo: `Segundo amarelo: ${l.texto} expulso`, sub: '' }
    case 'vermelho':
      return { titulo: `Vermelho direto para ${l.texto}`, sub: '' }
    case 'lesao':
      return { titulo: `${l.texto} se machucou`, sub: '' }
    case 'substituicao':
      return { titulo: l.texto, sub: l.extra }
    case 'instrucao':
      return { titulo: l.texto, sub: l.extra }
  }
}
