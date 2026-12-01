// Os momentos-chave do jogo (contratacao, gol, titulo): quem os dispara.
//
// Um mini-store de modulo (sem contexto, sem prop passada por tres telas): a
// Mesa, o jogo ao vivo e o App chamam `momentos.*` e a CamadaMomentos, montada
// uma vez no App, desenha. Fica na entrada so o que e leve: o desenho
// (Momentos.tsx e momentos.css) carrega sob demanda, na primeira vez que um
// momento abre. Respeita a opcao "Momentos de destaque" das configuracoes
// (padrao ligado): desligada, nada abre. Movimento reduzido e com o CSS.
//
// Regras de fila: contratacao e titulo esperam a vez (um por vez); o gol so
// aparece se nao ha momento maior aberto e cede o lugar a eles.

import { useRef, useEffect, useSyncExternalStore } from 'react'
import type { Lance } from './componentes/AoVivo'
import type { Lado, RespostaAvanco, TituloNovo, Reforco } from './tipos'
// o CSS vai no pacote de entrada (e nao no pedaco lazy dos momentos): junto do resto o gzip rende mais
import './estilo/momentos.css'

export interface DadosCartaMomento {
  nome: string
  overall: number
  posicao: string
  idade: number
  pais: string
  potencial?: number | string
  fisico: number
  clube?: string
}

/** titulo que veio junto de outro (Simular uma temporada pode trazer varios): vira uma linha no mesmo momento */
export interface ExtraTitulo {
  chave: string
  nome: string
  subtitulo: string
}

export type Momento =
  | { tipo: 'contratacao'; jogador: DadosCartaMomento; clube: string; rotulo: string }
  | {
      tipo: 'gol'
      casa: { nome: string; gols: number }
      fora: { nome: string; gols: number }
      marcou: 'casa' | 'fora'
      contra: boolean
      autor?: string
      minuto: number
      /** 4x: a faixa fica mais curta para nao empilhar */
      curto: boolean
    }
  | { tipo: 'titulo'; chave: string; clube: string; subtitulo: string; extras?: ExtraTitulo[]; nome: string }

export type MomentoAberto = Momento & { n: number }

/** o texto que o leitor de tela recebe (regiao aria-live da CamadaMomentos) */
export function textoDoMomento(m: Momento): string {
  if (m.tipo === 'contratacao') return `${m.jogador.nome} é o novo reforço do ${m.clube}`
  if (m.tipo === 'gol') return `Gol do ${m[m.marcou].nome}. ${m.casa.nome} ${m.casa.gols} x ${m.fora.gols} ${m.fora.nome}`
  const mais = m.extras?.length ? `. Também: ${m.extras.map((e) => `${e.nome}, ${e.subtitulo}`).join('; ')}` : ''
  return `${m.clube} é campeão: ${m.nome}${mais}`
}

let ligado = true
let contador = 0
let atual: MomentoAberto | null = null
const fila: Momento[] = []
const ouvintes = new Set<() => void>()

function avisar() {
  ouvintes.forEach((f) => f())
}

function abrir(m: Momento) {
  atual = { ...m, n: ++contador }
  avisar()
}

export const momentos = {
  /** a opcao das configuracoes; desligar fecha o que estiver aberto e esvazia a fila */
  ligar(v: boolean) {
    if (ligado === v) return
    ligado = v
    if (!v) {
      fila.length = 0
      atual = null
      avisar()
    }
  },
  mostrar(m: Momento) {
    if (!ligado) return
    if (m.tipo === 'gol') {
      // gol cede a contratacao e titulo; so troca de gol por gol
      if (!atual || atual.tipo === 'gol') abrir(m)
      return
    }
    if (!atual || atual.tipo === 'gol') {
      abrir(m)
      return
    }
    // titulos esperando a vez viram um so: no maximo um aberto e um na fila (sem fila de 7 s por taca)
    const espera = m.tipo === 'titulo' ? fila.find((x) => x.tipo === 'titulo') : undefined
    if (espera?.tipo === 'titulo' && m.tipo === 'titulo') {
      espera.extras = [...(espera.extras ?? []), { chave: m.chave, nome: m.nome, subtitulo: m.subtitulo }, ...(m.extras ?? [])]
      return
    }
    fila.push(m)
  },
  /** chamado pelo componente ao fechar: abre o proximo da fila, se houver */
  fechar(n: number) {
    if (!atual || atual.n !== n) return
    atual = null
    const proximo = fila.shift()
    if (proximo) abrir(proximo)
    else avisar()
  },
}

export function useMomentoAberto(): MomentoAberto | null {
  return useSyncExternalStore(
    (f) => {
      ouvintes.add(f)
      return () => ouvintes.delete(f)
    },
    () => atual,
  )
}

// ------------------------------------------------------------------ contratacao

const CHEGADA: Record<Reforco['chegada'], string> = {
  novo: 'Novo reforço',
  agendado: 'Acertado para a janela',
  emprestimo: 'Reforço por empréstimo',
  'emprestimo-agendado': 'Empréstimo acertado',
  precontrato: 'Pré-contrato assinado',
}

/** O negocio da mesa fechou: abre a carta do reforco (so compra, emprestimo e livre trazem `reforco`). */
export function anunciarReforco(r?: Reforco | null) {
  if (!r) return
  momentos.mostrar({
    tipo: 'contratacao',
    jogador: r.carta,
    clube: r.carta.clube ?? '',
    rotulo: CHEGADA[r.chegada] ?? CHEGADA.novo,
  })
}

// ----------------------------------------------------------------------- titulo

/** Os titulos que o avanco trouxe (um momento so, com os demais em linhas). O clube vem do cabecalho da resposta. */
export function anunciarTitulos(r: Pick<RespostaAvanco, 'titulos' | 'cabecalho' | 'painel'>) {
  const lista: TituloNovo[] = r.titulos ?? []
  if (!lista.length) return
  const clube = r.cabecalho?.clube ?? r.painel?.cabecalho.clube ?? ''
  // os da mesma resposta entram num momento so: o primeiro manda, os outros viram linhas
  const [primeiro, ...resto] = lista
  momentos.mostrar({
    tipo: 'titulo',
    chave: primeiro.chave,
    nome: primeiro.nome,
    clube,
    subtitulo: `Temporada ${primeiro.temporada}`,
    extras: resto.map((t) => ({ chave: t.chave, nome: t.nome, subtitulo: `Temporada ${t.temporada}` })),
  })
}

// -------------------------------------------------------------------------- gol

interface EntradaGol {
  lances: Lance[]
  minuto: number
  /** lado do meu clube no jogo (0 = casa) */
  eu: Lado
  times: [string, string]
  /** indice da velocidade (0 = 1x, 1 = 2x, 2 = 4x) */
  velocidade: number
}

/**
 * Chamado a cada render do jogo ao vivo: quando o relogio avanca UM minuto e
 * esse minuto tem gol, abre a faixa. Pulo de minuto (Pular para o fim, trocar
 * de jogo) nao dispara: ninguem comemora o que passou voando. So um efeito e
 * uma chamada ao store: nao mexe no relogio nem no foco.
 */
export function useGolDoJogo({ lances, minuto, eu, times, velocidade }: EntradaGol) {
  const anterior = useRef(minuto)
  useEffect(() => {
    const antes = anterior.current
    anterior.current = minuto
    if (minuto !== antes + 1) return
    const gols = lances.filter((l) => l.tipo === 'gol' && l.minuto === minuto)
    if (!gols.length) return
    const ultimo = gols[gols.length - 1]
    const placar: [number, number] = [0, 0]
    for (const l of lances) if (l.tipo === 'gol' && l.minuto <= minuto) placar[l.lado] += 1
    momentos.mostrar({
      tipo: 'gol',
      casa: { nome: times[0], gols: placar[0] },
      fora: { nome: times[1], gols: placar[1] },
      marcou: ultimo.lado === 0 ? 'casa' : 'fora',
      contra: ultimo.lado !== eu,
      autor: ultimo.texto || undefined,
      minuto,
      curto: velocidade >= 2,
    })
  }, [minuto, lances, eu, times, velocidade])
}
