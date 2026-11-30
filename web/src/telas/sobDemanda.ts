// As telas carregadas sob demanda (React.lazy): o pacote de entrada leva so a
// casca; cada tela vira um arquivo proprio, baixado quando alguem a abre.
//
// `carregarTela(id)` baixa o arquivo de uma tela sem desenha-la. O App chama
// antes de trocar de tela (junto da busca na API, em paralelo), entao quando
// o React vai desenhar o modulo ja esta na memoria e o Suspense nao chega a
// mostrar nada - a troca de tela fica como era com tudo no pacote de entrada.

import { lazy } from 'react'
import { ErroDaApi } from '../api'

const carregadores = {
  abertura: () => import('./Abertura'),
  painel: () => import('./Painel'),
  elenco: () => import('./Elenco'),
  base: () => import('./Base'),
  tabela: () => import('./Classificacao'),
  copas: () => import('./Competicoes'),
  financas: () => import('./Financas'),
  infra: () => import('./Infra'),
  noticias: () => import('./Noticias'),
  calendario: () => import('./Calendario'),
  carreira: () => import('./Carreira'),
  clube: () => import('./Clube'),
  estatisticas: () => import('./Estatisticas'),
  escalacao: () => import('./Escalacao'),
  treino: () => import('./Treino'),
  estadio: () => import('./Estadio'),
  mercado: () => import('./Mercado'),
}

export type IdTela = keyof typeof carregadores

/**
 * Baixa o arquivo da tela. Se falhar (sem rede, ou o jogo foi atualizado com
 * esta aba aberta e o arquivo antigo nao existe mais) devolve o erro numa
 * frase que o recado do App mostra, em vez do texto cru do navegador.
 */
export async function carregarTela(id: string) {
  const carregar = carregadores[id as IdTela]
  if (!carregar) return
  try {
    await carregar()
  } catch {
    throw new ErroDaApi('Nao deu para carregar esta tela. Recarregue a pagina (F5): o jogo pode ter sido atualizado.', 0)
  }
}

export const Abertura = lazy(() => carregadores.abertura().then((m) => ({ default: m.Abertura })))
export const Painel = lazy(() => carregadores.painel().then((m) => ({ default: m.Painel })))
export const Elenco = lazy(() => carregadores.elenco().then((m) => ({ default: m.Elenco })))
export const Base = lazy(() => carregadores.base().then((m) => ({ default: m.Base })))
export const Classificacao = lazy(() => carregadores.tabela().then((m) => ({ default: m.Classificacao })))
export const Competicoes = lazy(() => carregadores.copas().then((m) => ({ default: m.Competicoes })))
export const Financas = lazy(() => carregadores.financas().then((m) => ({ default: m.Financas })))
export const Infra = lazy(() => carregadores.infra().then((m) => ({ default: m.Infra })))
export const Noticias = lazy(() => carregadores.noticias().then((m) => ({ default: m.Noticias })))
export const Calendario = lazy(() => carregadores.calendario().then((m) => ({ default: m.Calendario })))
export const Carreira = lazy(() => carregadores.carreira().then((m) => ({ default: m.Carreira })))
export const Clube = lazy(() => carregadores.clube().then((m) => ({ default: m.Clube })))
export const Estatisticas = lazy(() => carregadores.estatisticas().then((m) => ({ default: m.Estatisticas })))
export const Escalacao = lazy(() => carregadores.escalacao().then((m) => ({ default: m.Escalacao })))
export const Treino = lazy(() => carregadores.treino().then((m) => ({ default: m.Treino })))
export const Estadio = lazy(() => carregadores.estadio().then((m) => ({ default: m.Estadio })))
export const Mercado = lazy(() => carregadores.mercado().then((m) => ({ default: m.Mercado })))
