// As seis abas do topo e as telas de cada uma (ata do redesign FIFA 17, secao 3).
//
// O jogo continua com dezesseis telas, cada uma com o seu id de sempre (o hash
// da URL, `irPara`, os links do Painel). A aba e so um agrupamento: quem sabe
// qual tela esta aberta sabe qual aba acende. Os nomes das telas vem da API
// (cabecalho.menu), onde a flag `pronta` ainda pode apagar uma delas.

import type { ItemMenu } from './tipos'

export interface Aba {
  id: string
  nome: string
  /** ids das telas, na ordem das sub-abas; a primeira e a que a aba abre */
  telas: string[]
}

export const ABAS: Aba[] = [
  { id: 'central', nome: 'Central', telas: ['painel', 'calendario', 'noticias'] },
  { id: 'elenco', nome: 'Elenco', telas: ['elenco', 'escalacao', 'treino', 'base'] },
  { id: 'transferencias', nome: 'Transferências', telas: ['mercado'] },
  { id: 'competicoes', nome: 'Competições', telas: ['tabela', 'copas', 'estatisticas'] },
  { id: 'clube', nome: 'Clube', telas: ['financas', 'estadio', 'infra', 'clube'] },
  { id: 'carreira', nome: 'Carreira', telas: ['carreira'] },
]

/** Nome de cada tela nas sub-abas (com acento; o menu da API ainda vem sem). */
export const NOME_DA_TELA: Record<string, string> = {
  painel: 'Painel',
  calendario: 'Calendário',
  noticias: 'Notícias',
  elenco: 'Elenco',
  escalacao: 'Escalação',
  treino: 'Treino',
  base: 'Base',
  mercado: 'Mercado',
  tabela: 'Classificação',
  copas: 'Competições',
  estatisticas: 'Estatísticas',
  financas: 'Finanças',
  estadio: 'Estádio',
  infra: 'Infraestrutura',
  clube: 'Clube',
  carreira: 'Carreira',
}

/** Qual aba tem esta tela (o id da tela, o mesmo do hash). */
export function abaDaTela(tela: string): Aba | undefined {
  return ABAS.find((a) => a.telas.includes(tela))
}

/** As telas da aba que o servidor deixa abrir, na ordem das sub-abas. */
export function telasProntas(aba: Aba, menu: ItemMenu[]): string[] {
  return aba.telas.filter((t) => menu.some((m) => m.id === t && m.pronta))
}

/** As abas que tem ao menos uma tela aberta (e e nelas que o Q e o E andam). */
export function abasAbertas(menu: ItemMenu[]): Aba[] {
  return ABAS.filter((a) => telasProntas(a, menu).length > 0)
}

/**
 * A aba vizinha: passo -1 e a anterior, +1 a proxima, e das pontas volta ao
 * outro lado. Sem aba atual (tela fora do agrupamento) comeca da primeira.
 */
export function abaVizinha(atual: string, passo: -1 | 1, menu: ItemMenu[]): Aba | undefined {
  const abertas = abasAbertas(menu)
  if (abertas.length === 0) return undefined
  const aba = abaDaTela(atual)
  const i = abertas.findIndex((a) => a.id === aba?.id)
  if (i < 0) return abertas[0]
  return abertas[(i + passo + abertas.length) % abertas.length]
}

/**
 * Para onde vai quem toca numa aba: a ultima tela que visitou nela, ou a
 * primeira. Tocar na aba que ja esta aberta volta ao comeco dela.
 */
export function destinoDaAba(aba: Aba, atual: string, menu: ItemMenu[], ultimas: Record<string, string>): string | undefined {
  const prontas = telasProntas(aba, menu)
  if (prontas.length === 0) return undefined
  if (abaDaTela(atual)?.id === aba.id) return prontas[0]
  const ultima = ultimas[aba.id]
  return ultima && prontas.includes(ultima) ? ultima : prontas[0]
}
