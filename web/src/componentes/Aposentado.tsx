// Quem pendurou as chuteiras: uma linha para a lista de Notícias e para a busca do
// Mercado. O motor guarda o registro do jogador que se aposenta (clube, carreira,
// prêmios), então ele aparece aqui como "aposentado" em vez de sumir do jogo.

import type { LinhaAposentado } from '../tipos'

function plural(n: number, um: string, varios: string): string {
  return `${n} ${n === 1 ? um : varios}`
}

/** "214 jogos e 98 gols no jogo · auge de 84 de overall · Melhor jogador 2027" */
export function carreiraDe(a: LinhaAposentado): string {
  const partes: string[] = []
  if (a.jogos > 0) partes.push(`${plural(a.jogos, 'jogo', 'jogos')} e ${plural(a.gols, 'gol', 'gols')} no jogo`)
  if (a.pico > a.ovr) partes.push(`auge de ${a.pico} de overall`)
  if (a.premios.length > 0) partes.push(a.premios.join(', '))
  return partes.join(' · ')
}

export function Aposentado({ a }: { a: LinhaAposentado }) {
  const carreira = carreiraDe(a)
  return (
    <div className={`noticia-simples not-aposentado not-${a.meu ? 'bom' : 'geral'}`}>
      <span className="not-rotulo">{a.meu ? 'Meu clube' : 'Aposentado'}</span>
      <span className="not-texto">
        <strong>{a.nome}</strong> · {a.pos} · {a.idade} anos · {a.clube}
        {carreira && <span className="preco-fraco"> — {carreira}</span>}
      </span>
      <span className="not-temp">{a.temporada}</span>
    </div>
  )
}
