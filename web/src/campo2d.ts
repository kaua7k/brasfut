// O que o campo 2D mostra em cada minuto: uma funcao pura de (chances, lances, minuto).
//
// Espelho em TypeScript de api/dto.campo_no_minuto (o unittest prova la a mesma regra, ja que
// o TS nao tem teste de unidade). Sem relogio proprio: quem manda no minuto e o JogoAoVivo, entao
// pausa, velocidade, intervalo e "Pular" valem sozinhos. So entra o que tem minuto <= M: o futuro
// nunca vaza (nada de "proximo lance").

import type { Chance, Lado } from './tipos'

/** minutos para tras que contam como "pressao recente" */
export const JANELA_PRESSAO = 12
/** minutos que um cartao, uma lesao ou uma troca fica no campo */
export const JANELA_ICONE = 3

export type TipoIcone = 'amarelo' | 'vermelho' | 'lesao' | 'troca'

export interface Icone {
  minuto: number
  lado: Lado
  tipo: TipoIcone
}

/** o minimo que a 2D le de um lance da lista (os de gol ja vem nas chances) */
export interface LanceDoCampo {
  minuto: number
  lado: Lado
  tipo: string
}

export interface CampoNoMinuto {
  /** a chance do minuto M (quem atacou e como acabou; gol > defesa > escanteio > fora) ou null: fora de uma chance a bola fica no meio */
  bola: { lado: Lado; desfecho: Chance['desfecho'] } | null
  /** chances de cada lado nos ultimos JANELA_PRESSAO minutos */
  pressao: [number, number]
  /** nenhuma chance de ninguem na janela */
  truncado: boolean
  /** gols (desfecho gol) ate M */
  placar: [number, number]
  icones: Icone[]
}

// duas chances no mesmo minuto (uma de cada time): a bola mostra a mais importante; empatou, a ultima
const PESO: Record<Chance['desfecho'], number> = { gol: 3, defesa: 2, escanteio: 1, fora: 0 }

const ICONE: Record<string, TipoIcone> = {
  amarelo: 'amarelo',
  vermelho: 'vermelho',
  segundo_amarelo: 'vermelho',
  lesao: 'lesao',
  substituicao: 'troca',
}

export function campoNoMinuto(chances: Chance[], lances: LanceDoCampo[], minuto: number): CampoNoMinuto {
  const pressao: [number, number] = [0, 0]
  const placar: [number, number] = [0, 0]
  let bola: CampoNoMinuto['bola'] = null
  for (const c of chances) {
    if (c.minuto > minuto) continue
    if (c.desfecho === 'gol') placar[c.lado] += 1
    if (c.minuto > minuto - JANELA_PRESSAO) pressao[c.lado] += 1
    if (c.minuto === minuto && (!bola || PESO[c.desfecho] >= PESO[bola.desfecho])) bola = { lado: c.lado, desfecho: c.desfecho }
  }
  const icones: Icone[] = []
  for (const l of lances) {
    const tipo = ICONE[l.tipo]
    if (tipo && l.minuto <= minuto && l.minuto > minuto - JANELA_ICONE) icones.push({ minuto: l.minuto, lado: l.lado, tipo })
  }
  return { bola, pressao, truncado: pressao[0] + pressao[1] === 0, placar, icones }
}
