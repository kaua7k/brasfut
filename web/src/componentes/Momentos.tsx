// Os tres momentos-chave do redesign (fase 4): contratacao, gol e titulo.
//
// Componentes isolados, ainda nao ligados ao fluxo do jogo: quem os usar
// monta o componente quando o fato acontece e o desmonta em `aoFechar`
// (ver momento.ts para o que e comum: fecham sozinhos, com Esc ou clique,
// devolvem o foco, nao travam a tela). So CSS e React; o movimento anima
// apenas transform e opacity e vive em estilo/momentos.css, onde
// prefers-reduced-motion deixa o estado final sem animacao.
//
// Som: cada momento aceita `som` (TocarSom). Sem ele, mudo, que e o padrao.

import type { CSSProperties } from 'react'
import { CartaFut, type DadosCarta } from './CartaFut'
import { infoDaCompeticao, Pele, type ChaveCompeticao } from './Competicao'
import { Escudo } from './Escudo'
import { useMomento, type OpcoesMomento } from './momento'
import '../estilo/momentos.css'

export type { OpcoesMomento, TocarSom, NomeMomento } from './momento'

/* ------------------------------------------------------------ contratacao */

interface PropsContratacao extends OpcoesMomento {
  /** o reforco: a carta FUT dele e desenhada com estes dados */
  jogador: DadosCarta
  /** clube que contratou (nome como o servidor manda: o escudo sai do mapa de escudos) */
  clube: string
  /** linha pequena acima da carta; sem ela, "Novo reforço" */
  rotulo?: string
}

/** A carta do reforco entra girando, um brilho passa por cima e o clube aparece embaixo. ~4,5 s. */
export function MomentoContratacao({ jogador, clube, rotulo = 'Novo reforço', ...opcoes }: PropsContratacao) {
  const alvo = useMomento<HTMLDivElement>('contratacao', opcoes, 4500, true)
  return (
    <div className="mom mom-contr">
      <div className="mom-veu" aria-hidden="true" />
      <div
        ref={alvo}
        className="mom-palco"
        role="status"
        tabIndex={-1}
        aria-label={`${jogador.nome} é o novo reforço do ${clube}`}
        onClick={opcoes.aoFechar}
      >
        <button type="button" className="mom-fechar" aria-label="Fechar">×</button>
        <div className="mom-rotulo">{rotulo}</div>
        <div className="mom-carta">
          <CartaFut {...jogador} clube={jogador.clube ?? clube} />
        </div>
        <div className="mom-clube">
          <Escudo nome={clube} tamanho={28} />
          <span>{clube}</span>
        </div>
      </div>
    </div>
  )
}

/* -------------------------------------------------------------------- gol */

interface TimeDoPlacar {
  nome: string
  gols: number
}

interface PropsGol extends OpcoesMomento {
  casa: TimeDoPlacar
  fora: TimeDoPlacar
  /** de que lado saiu o gol: o numero dele pulsa e o escudo dele vai na faixa */
  marcou: 'casa' | 'fora'
  /** gol sofrido: a faixa troca o dourado pelo vermelho */
  contra?: boolean
  autor?: string
  minuto?: number
  /** 4x no jogo ao vivo: a faixa dura 0,7 s no lugar de 1,1 s, para nao empilhar */
  curto?: boolean
}

/** A faixa "GOL" com o escudo e o placar que pulsa. Curta: 1,1 s, sem pegar o foco. */
export function MomentoGol({ casa, fora, marcou, contra = false, autor, minuto, curto = false, ...opcoes }: PropsGol) {
  const alvo = useMomento<HTMLDivElement>('gol', opcoes, curto ? 700 : 1100, false)
  const quem = marcou === 'casa' ? casa : fora
  const detalhe = [autor, minuto === undefined ? undefined : `${minuto}'`].filter(Boolean).join(' · ')
  return (
    <div className="mom mom-gol-camada">
      <div
        ref={alvo}
        className={`mom-gol${contra ? ' contra' : ''}${curto ? ' curto' : ''}`}
        role="status"
        aria-label={`Gol do ${quem.nome}. ${casa.nome} ${casa.gols} x ${fora.gols} ${fora.nome}`}
        onClick={opcoes.aoFechar}
      >
        <div className="mom-gol-faixa">
          <div className="mom-gol-palavra">
            <Escudo nome={quem.nome} tamanho={28} />
            <span className="mom-gol-gol">Gol</span>
          </div>
          <div className="mom-gol-placar" aria-hidden="true">
            <Escudo nome={casa.nome} tamanho={22} />
            <span className={`mom-gol-num${marcou === 'casa' ? ' marcou' : ''}`}>{casa.gols}</span>
            <span className="mom-gol-x">x</span>
            <span className={`mom-gol-num${marcou === 'fora' ? ' marcou' : ''}`}>{fora.gols}</span>
            <Escudo nome={fora.nome} tamanho={22} />
          </div>
        </div>
        {detalhe && <div className="mom-gol-detalhe" aria-hidden="true">{detalhe}</div>}
      </div>
    </div>
  )
}

/* ----------------------------------------------------------------- titulo */

const PEDACOS_DE_CONFETE = 18

interface PropsTitulo extends OpcoesMomento {
  /** a competicao ganha: a pele, as cores do confete e o nome vem dela */
  chave: ChaveCompeticao
  /** clube campeao (nome como o servidor manda) */
  clube: string
  /** linha pequena da pele ("Temporada 2027"); sem ela, "Campeão" */
  subtitulo?: string
}

/** Cada pedaco de confete: posicao, atraso e sentido do giro saem so do indice (sem sorteio, sem re-render). */
function Confete() {
  return (
    <div className="mom-confete" aria-hidden="true">
      {Array.from({ length: PEDACOS_DE_CONFETE }, (_, i) => (
        <i
          key={i}
          style={
            {
              '--x': `${(i * 7) % PEDACOS_DE_CONFETE}`,
              '--i': `${i}`,
              '--k': `${i % 3}`,
              '--s': `${i % 2 === 0 ? 1 : -1}`,
            } as CSSProperties
          }
        />
      ))}
    </div>
  )
}

function Taca() {
  return (
    <svg className="mom-taca" viewBox="0 0 96 112" width="96" height="112" aria-hidden="true">
      <path className="t-alca" d="M24 14H10c0 18 6 28 20 32M72 14h14c0 18-6 28-20 32" />
      <path className="t-copa" d="M22 8h52v22c0 18-11 30-26 30S22 48 22 30z" />
      <path className="t-brilho" d="M30 14h8v20c0 8 3 14 8 18-10-3-16-12-16-24z" />
      <rect className="t-copa" x="42" y="58" width="12" height="20" />
      <path className="t-copa" d="M30 78h36l6 14H24z" />
      <rect className="t-base" x="20" y="92" width="56" height="14" rx="3" />
    </svg>
  )
}

/** Taca subindo, chuva de confete e a pele da competicao. ~7 s. */
export function MomentoTitulo({ chave, clube, subtitulo, ...opcoes }: PropsTitulo) {
  const alvo = useMomento<HTMLDivElement>('titulo', opcoes, 7000, true)
  const info = infoDaCompeticao(chave)
  return (
    <div className={`mom mom-titulo comp comp-${info.slug}`} style={info.estilo}>
      <div className="mom-veu" aria-hidden="true" />
      <Confete />
      <div
        ref={alvo}
        className="mom-palco"
        role="status"
        tabIndex={-1}
        aria-label={`${clube} é campeão: ${info.nome}`}
        onClick={opcoes.aoFechar}
      >
        <button type="button" className="mom-fechar" aria-label="Fechar">×</button>
        <Pele chave={chave} subtitulo={subtitulo ?? 'Campeão'} />
        <div className="mom-titulo-corpo">
          <Taca />
          <div className="mom-titulo-campeao">Campeão</div>
          <div className="mom-clube">
            <Escudo nome={clube} tamanho={28} />
            <span>{clube}</span>
          </div>
        </div>
      </div>
    </div>
  )
}
