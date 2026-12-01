// A carta de jogador no estilo FUT, so com o que o motor ja tem.
//
// Overall, posicao, idade, pais, potencial e fisico. Ouro, prata ou bronze
// pela overall (as mesmas faixas do selo de overall das listas, ver
// faixaDaCarta). Tudo CSS: gradiente e clip-path, nenhuma imagem. Dois
// tamanhos: "grande" para destaque e detalhe do jogador e "media" para o
// bloco de destaques; as listas de Elenco e Mercado seguem em linha.
// Sem animacao aqui: o movimento dos momentos-chave e da fase 4.

import { Avatar } from './Avatar'
import '../estilo/pecas.css'

export type FaixaCarta = 'ouro' | 'prata' | 'bronze'

/** Ouro a partir de 70 (verde e roxo do selo), prata de 55 a 69, bronze abaixo de 55. */
export function faixaDaCarta(overall: number): FaixaCarta {
  if (overall >= 70) return 'ouro'
  if (overall >= 55) return 'prata'
  return 'bronze'
}

export interface DadosCarta {
  nome: string
  overall: number
  /** "ATA", "ZAG/LAT"... como o motor escreve */
  posicao: string
  idade: number
  pais: string
  /** meio da faixa do olheiro ("74-80") ou um numero; sem dado mostra "-" */
  potencial?: number | string
  /** condicao fisica de 0 a 100 */
  fisico: number
  /** clube do jogador: a camisa do avatar leva as cores dele */
  clube?: string
}

interface Props extends DadosCarta {
  tamanho?: 'grande' | 'media'
}

export function CartaFut({ tamanho = 'grande', nome, overall, posicao, idade, pais, potencial, fisico, clube }: Props) {
  const faixa = faixaDaCarta(overall)
  const grande = tamanho === 'grande'
  return (
    <div
      className={`carta-fut ${tamanho} ${faixa}`}
      role="group"
      aria-label={`${nome}, overall ${overall}, ${posicao}, carta ${faixa}`}
    >
      <div className="carta-miolo">
        <div className="carta-topo">
          <div className="carta-ident">
            <span className="carta-ovr">{overall}</span>
            <span className="carta-pos">{posicao}</span>
            {grande && <span className="carta-pais">{pais}</span>}
          </div>
          <div className="carta-retrato">
            <Avatar nome={nome} clube={clube} tamanho={grande ? 96 : 50} />
          </div>
        </div>
        <div className="carta-nome">{nome}</div>
        <dl className="carta-attrs">
          <div>
            <dt>Idade</dt>
            <dd>{idade}</dd>
          </div>
          <div>
            <dt>Pot</dt>
            <dd>{potencial ?? '-'}</dd>
          </div>
          <div>
            <dt>Fís</dt>
            <dd>{fisico}</dd>
          </div>
        </dl>
      </div>
    </div>
  )
}
