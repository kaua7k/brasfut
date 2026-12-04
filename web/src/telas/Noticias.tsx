// O mural: as notas do meu clube e, na outra aba, o resto do futebol - goleada,
// zebra, lideranca, eliminado, titulo, contratacao cara e craque machucado. A terceira
// aba e a das aposentadorias: quem ja avisou que para e quem parou na ultima virada.

import { useState } from 'react'
import { CabecalhoTela } from '../componentes/CabecalhoTela'
import { Aposentado } from '../componentes/Aposentado'
import { Chip } from '../componentes/Competicao'
import type { TelaNoticias } from '../tipos'
import { FeedMundo } from './Painel'

function semAcento(s: string): string {
  return s.normalize('NFD').replace(/[̀-ͯ]/g, '')
}

// O texto vem pronto do motor ("S01: Camisa: X assina..."): a temporada vira
// carimbo e uma palavra-chave decide a cor do rotulo.
function leitura(texto: string): { temp: string | null; corpo: string; tipo: string; rotulo: string } {
  const m = /^S(\d+):\s*(.*)$/s.exec(texto)
  const corpo = m ? m[2] : texto
  const t = semAcento(corpo).toLowerCase() // o motor manda sem acento e a exibicao poe: a palavra-chave nao depende disso
  let tipo = 'geral'
  let rotulo = 'Clube'
  if (/assina|patrocin|naming|camisa|manga|calcao|uniforme|r\$/.test(t)) [tipo, rotulo] = ['grana', 'Negócio']
  else if (/lesao|lesionad|machuc/.test(t)) [tipo, rotulo] = ['mal', 'Lesão']
  else if (/titulo|campea|taca|acesso/.test(t)) [tipo, rotulo] = ['ouro', 'Conquista']
  else if (/contrat|reforco|vendid|comprad|transfer|renov/.test(t)) [tipo, rotulo] = ['bom', 'Mercado']
  return { temp: m ? `S${m[1]}` : null, corpo, tipo, rotulo }
}

export function Noticias({ tela }: { tela: TelaNoticias }) {
  const [aba, setAba] = useState<'clube' | 'mundo' | 'aposentadoria'>('clube')
  const ap = tela.aposentadoria
  return (
    <div className="tela">
      <CabecalhoTela titulo={tela.titulo} sub={tela.subtitulo} />

      <div className="alavanca mb-3" role="tablist">
        <button type="button" role="tab" aria-selected={aba === 'clube'} className={aba === 'clube' ? 'ativo' : ''} onClick={() => setAba('clube')}>
          Meu clube
        </button>
        <button type="button" role="tab" aria-selected={aba === 'mundo'} className={aba === 'mundo' ? 'ativo' : ''} onClick={() => setAba('mundo')}>
          Pelo mundo
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={aba === 'aposentadoria'}
          className={aba === 'aposentadoria' ? 'ativo' : ''}
          onClick={() => setAba('aposentadoria')}
        >
          Aposentadorias
        </button>
      </div>

      <section className="painel corte">
        {aba === 'aposentadoria' ? (
          <>
            {ap.anunciados.length > 0 && (
              <>
                <div className="painel-titulo mb-2">Vão pendurar as chuteiras ao fim da temporada</div>
                {ap.anunciados.map((a) => (
                  <div className={`noticia-simples not-aposentado not-${a.meu ? 'bom' : 'geral'}`} key={a.id}>
                    <span className="not-rotulo">{a.meu ? 'Meu clube' : 'Anunciado'}</span>
                    <span className="not-texto">
                      <strong>{a.nome}</strong> · {a.pos} · {a.idade} anos · {a.ovr} de overall · {a.clube}
                    </span>
                  </div>
                ))}
              </>
            )}
            <div className="painel-titulo mb-2">
              {ap.temporada ? `Aposentados da temporada ${ap.temporada}` : 'Aposentados da temporada'}
            </div>
            {ap.aposentados.length === 0 ? (
              <div className="vazio">
                Ninguém pendurou as chuteiras ainda. Os veteranos conhecidos avisam nos últimos meses da temporada, e a
                lista fecha na virada do ano.
              </div>
            ) : (
              ap.aposentados.map((a) => <Aposentado a={a} key={`${a.nome}-${a.temporada}-${a.clube}`} />)
            )}
          </>
        ) : aba === 'mundo' ? (
          <FeedMundo mundo={tela.mundo} vazio="O futebol ainda não começou. Avance a semana." />
        ) : tela.itens.length === 0 ? (
          <div className="vazio">Nada publicado ainda. Avance a semana para começar a história.</div>
        ) : (
          tela.itens.map((n, i) => {
            const l = leitura(n.texto)
            return (
              <div className={`noticia-simples not-${l.tipo}`} key={i}>
                <span className="not-rotulo">{l.rotulo}</span>
                <span className="not-texto">
                  {l.corpo}
                  {n.competicao_chave && <Chip chave={n.competicao_chave} />}
                </span>
                {l.temp && <span className="not-temp">{l.temp}</span>}
              </div>
            )
          })
        )}
      </section>
    </div>
  )
}
