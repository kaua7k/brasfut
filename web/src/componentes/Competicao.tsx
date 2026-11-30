// A identidade visual de cada competicao: pele, chip e emblema.
//
// Recebe a chave estavel de competicao (ata do redesign, secao 6) e desenha de
// tres jeitos: Pele (faixa com padrao de fundo e borda de 3 px, no hero e no
// topo de tabelas e chaves), Chip (emblema pequeno com borda esquerda, no
// calendario, nos resultados e nas noticias) e Emblema solto. As cores vem so
// dos tokens --comp-* (via classes de estilo/pecas.css) e os emblemas sao
// desenhados por nos, sem marca oficial. Cor de competicao nunca vira botao
// nem estado: azul continua acao, dourado conquista, ambar atencao.

import type { CSSProperties, ReactNode } from 'react'
import '../estilo/pecas.css'

export type ChaveCompeticao =
  | 'serie-a'
  | 'serie-b'
  | 'serie-c'
  | 'serie-d'
  | `estadual:${string}`
  | 'copa-do-brasil'
  | 'libertadores'
  | 'sul-americana'
  | 'supercopa'
  | 'recopa'
  | 'copa-do-nordeste'
  | 'copa-verde'
  | 'regional'
  | 'copinha'
  | 'intercontinental'
  | 'mundial'
  | 'outra'

type Forma = 'hex' | 'losango' | 'taca' | 'estrela' | 'hex-triangulo' | 'taca-dupla' | 'escudo-20' | 'globo' | 'taca-inicial'

interface Info {
  /** sufixo da classe de pele (.comp-<slug> em pecas.css) */
  slug: string
  nome: string
  sub: string
  forma: Forma
  /** letra ou sigla dentro do emblema, quando ha */
  texto?: string
  /** cores do estado, passadas como propriedades locais (--b e --a) */
  estilo?: CSSProperties
}

const ESTADUAIS: Record<string, string> = {
  AC: 'Acreano', AL: 'Alagoano', AM: 'Amazonense', AP: 'Amapaense', BA: 'Baiano', CE: 'Cearense',
  DF: 'Brasiliense', ES: 'Capixaba', GO: 'Goiano', MA: 'Maranhense', MG: 'Mineiro', MS: 'Sul-Mato-Grossense',
  MT: 'Mato-Grossense', PA: 'Paraense', PB: 'Paraibano', PE: 'Pernambucano', PI: 'Piauiense',
  PR: 'Paranaense', RJ: 'Carioca', RN: 'Potiguar', RO: 'Rondoniense', RR: 'Roraimense', RS: 'Gaúcho',
  SC: 'Catarinense', SE: 'Sergipano', SP: 'Paulista', TO: 'Tocantinense',
}

// RJ, SP, MG e RS tem regra propria (pecas.css); os outros 23 tem o par de
// tokens --comp-estadual-<uf> e -<uf>-2 e usam a regra .comp-uf
const ESTADOS_DO_KIT = new Set(['RJ', 'SP', 'MG', 'RS'])
const ESTADOS_COM_TOKEN = new Set(Object.keys(ESTADUAIS).filter((uf) => !ESTADOS_DO_KIT.has(uf)))

const FIXAS: Record<string, Info> = {
  'serie-a': { slug: 'serie-a', nome: 'Série A', sub: 'Brasileirão', forma: 'hex', texto: 'A' },
  'serie-b': { slug: 'serie-b', nome: 'Série B', sub: 'Brasileirão', forma: 'hex', texto: 'B' },
  'serie-c': { slug: 'serie-c', nome: 'Série C', sub: 'Brasileirão', forma: 'hex', texto: 'C' },
  'serie-d': { slug: 'serie-d', nome: 'Série D', sub: 'Brasileirão', forma: 'hex', texto: 'D' },
  'copa-do-brasil': { slug: 'copa-do-brasil', nome: 'Copa do Brasil', sub: 'Mata-mata · ida e volta', forma: 'taca' },
  libertadores: { slug: 'libertadores', nome: 'Libertadores', sub: 'Grupos e mata-mata', forma: 'estrela' },
  'sul-americana': { slug: 'sul-americana', nome: 'Sul-Americana', sub: 'Grupos, playoff e mata-mata', forma: 'hex-triangulo' },
  supercopa: { slug: 'supercopa', nome: 'Supercopa', sub: 'Campeão contra campeão', forma: 'taca-dupla' },
  recopa: { slug: 'supercopa', nome: 'Recopa', sub: 'Campeão contra campeão', forma: 'taca-dupla' },
  'copa-do-nordeste': { slug: 'copa-do-nordeste', nome: 'Copa do Nordeste', sub: 'Estados do Nordeste', forma: 'taca-inicial', texto: 'N' },
  'copa-verde': { slug: 'copa-verde', nome: 'Copa Verde', sub: 'Norte e Centro-Oeste', forma: 'taca-inicial', texto: 'V' },
  regional: { slug: 'regional', nome: 'Copa Regional', sub: 'Clubes sem estadual próprio', forma: 'taca-inicial', texto: 'R' },
  copinha: { slug: 'copinha', nome: 'Copinha', sub: 'Sub-20 · mata-mata da base', forma: 'escudo-20' },
  intercontinental: { slug: 'mundial', nome: 'Intercontinental', sub: 'Campo neutro', forma: 'globo' },
  mundial: { slug: 'mundial', nome: 'Mundial', sub: 'Campo neutro', forma: 'globo' },
  outra: { slug: 'neutro', nome: 'Competição', sub: 'Sem o meu clube', forma: 'globo' },
}

/** Nome, subtitulo, forma do emblema e classe de pele de uma chave; chave desconhecida vira "outra". */
export function infoDaCompeticao(chave: ChaveCompeticao | string): Info {
  if (chave.startsWith('estadual:')) {
    const uf = chave.slice(9).toUpperCase()
    const minuscula = uf.toLowerCase()
    const comToken = ESTADOS_COM_TOKEN.has(uf)
    return {
      slug: ESTADOS_DO_KIT.has(uf) ? `estadual-${minuscula}` : comToken ? 'uf' : 'estadual',
      nome: ESTADUAIS[uf] ?? `Estadual ${uf}`,
      sub: 'Campeonato estadual',
      forma: 'losango',
      texto: uf,
      estilo: comToken
        ? ({ '--b': `var(--comp-estadual-${minuscula})`, '--a': `var(--comp-estadual-${minuscula}-2)` } as CSSProperties)
        : undefined,
    }
  }
  return FIXAS[chave] ?? FIXAS.outra
}

function Glifo({ forma, texto }: { forma: Forma; texto?: string }) {
  switch (forma) {
    case 'hex':
      return <text className="e-txt" x="24" y="31" textAnchor="middle" fontSize="22">{texto}</text>
    case 'losango':
      return <text className="e-txt" x="24" y="29" textAnchor="middle" fontSize="14">{texto}</text>
    case 'taca':
      return (
        <g className="e-g">
          <path d="M16 12h16v6a8 8 0 0 1-16 0z" />
          <rect x="22" y="26" width="4" height="6" />
          <rect x="18" y="32" width="12" height="3" />
        </g>
      )
    case 'taca-inicial':
      return (
        <>
          <g className="e-g">
            <path d="M14 10h20v8a10 10 0 0 1-20 0z" />
            <rect x="22" y="28" width="4" height="6" />
            <rect x="17" y="34" width="14" height="3" />
          </g>
          <text className="e-ini" x="24" y="21" textAnchor="middle" fontSize="11">{texto}</text>
        </>
      )
    case 'estrela':
      return <path className="e-g" d="M24 10l3.6 9.6H37l-7.6 5.8 2.9 9.6-8.3-5.9-8.3 5.9 2.9-9.6L11 19.6h9.4z" />
    case 'hex-triangulo':
      return <path className="e-g" d="M24 14l10 18H14z" />
    case 'taca-dupla':
      return (
        <g className="e-g">
          <path d="M10 14h11v5a5.5 5.5 0 0 1-11 0zM27 14h11v5a5.5 5.5 0 0 1-11 0z" />
          <rect x="14" y="25" width="3" height="6" />
          <rect x="31" y="25" width="3" height="6" />
          <rect x="11" y="31" width="26" height="3" />
        </g>
      )
    case 'escudo-20':
      return <text className="e-txt" x="24" y="30" textAnchor="middle" fontSize="17">20</text>
    case 'globo':
      return (
        <g className="e-gl">
          <circle cx="24" cy="24" r="13" />
          <ellipse cx="24" cy="24" rx="6" ry="13" />
          <path d="M11 24h26" />
        </g>
      )
  }
}

function Contorno({ forma, traco }: { forma: Forma; traco: number }) {
  switch (forma) {
    case 'hex':
    case 'hex-triangulo':
      return <path className="e-forma" strokeWidth={traco} d="M24 3l18 10.5v21L24 45 6 34.5v-21z" />
    case 'losango':
      return <rect className="e-forma" strokeWidth={traco} x="10" y="10" width="28" height="28" transform="rotate(45 24 24)" />
    case 'escudo-20':
      return <path className="e-forma" strokeWidth={traco} d="M24 4l16 5v11c0 11-7 19-16 23C15 39 8 31 8 20V9z" />
    default:
      return <circle className="e-forma" strokeWidth={traco} cx="24" cy="24" r={22.25 - traco / 2} />
  }
}

interface PropsEmblema {
  chave: ChaveCompeticao
  /** lado em px; abaixo de 24 so a forma (como o chip do Kit), sem o desenho dentro */
  tamanho?: number
}

/** O emblema solto. */
export function Emblema({ chave, tamanho = 40 }: PropsEmblema) {
  const info = infoDaCompeticao(chave)
  const pequeno = tamanho < 24
  return (
    <svg
      className={`comp-emb comp comp-${info.slug}`}
      style={info.estilo}
      width={tamanho}
      height={tamanho}
      viewBox="0 0 48 48"
      aria-hidden="true"
    >
      <Contorno forma={info.forma} traco={pequeno ? 4 : tamanho >= 36 ? 2.5 : 3} />
      {!pequeno && <Glifo forma={info.forma} texto={info.texto} />}
    </svg>
  )
}

interface PropsPele {
  chave: ChaveCompeticao
  /** titulo da faixa; sem ele vale o nome da competicao */
  titulo?: string
  /** linha pequena abaixo do titulo; sem ela vale a da competicao */
  subtitulo?: string
  /** o que vai a direita da faixa (rodada, fase, etiqueta) */
  children?: ReactNode
}

/** A faixa com o padrao da competicao e a borda de 3 px: topo do hero e de tabelas e chaves. */
export function Pele({ chave, titulo, subtitulo, children }: PropsPele) {
  const info = infoDaCompeticao(chave)
  return (
    <div className={`comp-pele comp comp-${info.slug}`} style={info.estilo}>
      <Emblema chave={chave} tamanho={40} />
      <div className="comp-pele-texto">
        <div className="comp-pele-titulo">{titulo ?? info.nome}</div>
        <div className="comp-pele-sub">{subtitulo ?? info.sub}</div>
      </div>
      {children && <div className="comp-pele-extra">{children}</div>}
    </div>
  )
}

interface PropsChip {
  chave: ChaveCompeticao
  /** texto do chip ("Série A · R12"); sem ele vale o nome da competicao */
  rotulo?: string
}

/** O chip: emblema pequeno e borda esquerda na cor, para calendario, resultados e noticias. */
export function Chip({ chave, rotulo }: PropsChip) {
  const info = infoDaCompeticao(chave)
  return (
    <span className={`comp-chip comp comp-${info.slug}`} style={info.estilo}>
      <Emblema chave={chave} tamanho={16} />
      <span className="comp-chip-txt">{rotulo ?? info.nome}</span>
    </span>
  )
}
