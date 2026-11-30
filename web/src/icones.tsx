// Os icones do design, inline.
//
// Sao os mesmos tracados do mockup: stroke de 2, sem preenchimento, herdando
// currentColor. Inline e nao arquivo porque um icone que muda de cor junto com
// o texto do menu precisa herdar a cor, e <img> nao herda.

type Props = { tamanho?: number }

const base = (t: number) => ({
  width: t,
  height: t,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 2,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
})

export function IconeAjuda({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)}>
      <circle cx="12" cy="12" r="9" />
      <path d="M12 8v4l3 2" />
    </svg>
  )
}

export function IconeSalvar({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)}>
      <path d="M5 4h11l3 3v13H5z" />
      <path d="M8 4v6h8V4M8 21v-6h8v6" />
    </svg>
  )
}

/** Tres pontos: o menu de utilidades do jogo (Salvar, Ajuda, Menu principal). */
export function IconeMais({ tamanho = 20 }: Props) {
  return (
    <svg {...base(tamanho)} fill="currentColor" stroke="none">
      <circle cx="5" cy="12" r="1.8" />
      <circle cx="12" cy="12" r="1.8" />
      <circle cx="19" cy="12" r="1.8" />
    </svg>
  )
}

export function IconeSeta({ tamanho = 16 }: Props) {
  return (
    <svg {...base(tamanho)} strokeWidth={2.4} stroke="currentColor">
      <path d="M9 6l6 6-6 6" />
    </svg>
  )
}

export function IconeCerto({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)} strokeWidth={3}>
      <path d="M4 12l5 5L20 6" />
    </svg>
  )
}

export function IconeAviso({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)} strokeWidth={2.4}>
      <path d="M12 4v9" />
      <circle cx="12" cy="18" r="0.6" fill="currentColor" />
    </svg>
  )
}

export function IconeErro({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)} strokeWidth={2.6}>
      <path d="M6 6l12 12M18 6L6 18" />
    </svg>
  )
}

export function IconeRelogio({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)}>
      <circle cx="12" cy="12" r="8" />
      <path d="M12 8v4l2.5 1.5" />
    </svg>
  )
}

/** O escudo do clube: estrela cheia, do jeito que o design desenha. */
export function Estrela({ tamanho = 20 }: Props) {
  return (
    <svg width={tamanho} height={tamanho} viewBox="0 0 24 24" fill="none" aria-hidden="true">
      <path d="M12 2l2.4 7.2H22l-6 4.6 2.3 7.2L12 16.4 5.7 21l2.3-7.2-6-4.6h7.6z" fill="currentColor" />
    </svg>
  )
}

/** O escudo do adversario, para separar os dois lados do confronto. */
export function EscudoRival({ tamanho = 24 }: Props) {
  return (
    <svg {...base(tamanho)}>
      <path d="M12 3l7 4v6c0 4.5-3 7-7 8-4-1-7-3.5-7-8V7z" />
    </svg>
  )
}

/** A marca do jogo: escudo com faixa verde e amarela, estrela e bola. */
export function MarcaBrasfut({ tamanho = 64 }: Props) {
  return (
    <svg width={tamanho} height={tamanho * 1.15} viewBox="0 0 100 115" aria-hidden="true" className="marca-brasfut">
      <path className="m-escudo" d="M50 3 L93 16 V56 C93 84 74 102 50 112 C26 102 7 84 7 56 V16 Z" />
      <path className="m-campo" d="M13 22 L50 11 L87 22 V40 H13 Z" />
      <path className="m-ouro" d="M13 40 H87 V52 H13 Z" />
      <path className="m-ouro" d="M50 16 l3.3 10 h10.4 l-8.4 6.2 3.2 10 -8.5-6.2 -8.5 6.2 3.2-10 -8.4-6.2 h10.4z" />
      <circle className="m-bola" cx="50" cy="78" r="17" />
      <path className="m-gomo" d="M50 67 l7 5 -2.7 8.2 h-8.6 L43 72z" />
      <path className="m-costura" d="M50 61 V67 M57 72 L65 69 M54.3 80.2 L59 87 M45.7 80.2 L41 87 M43 72 L35 69" />
    </svg>
  )
}

export function IconeMenu({ tamanho = 18 }: Props) {
  return (
    <svg {...base(tamanho)}>
      <path d="M10 4H5v16h5" />
      <path d="M14 8l4 4-4 4" />
      <path d="M8 12h10" />
    </svg>
  )
}

export function iconeDeEstado(estado: string, tamanho = 18) {
  if (estado === 'ok') return <IconeCerto tamanho={tamanho} />
  if (estado === 'atencao') return <IconeAviso tamanho={tamanho} />
  if (estado === 'critico') return <IconeErro tamanho={tamanho} />
  return <IconeRelogio tamanho={tamanho} />
}
