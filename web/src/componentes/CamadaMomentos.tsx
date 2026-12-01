// A camada dos momentos-chave, montada uma vez no App.
//
// So assina o store (momentos.ts); o desenho (Momentos.tsx + momentos.css)
// carrega sob demanda, num chunk proprio, na primeira vez que um momento abre:
// quem nunca ve um gol ou uma taca nao paga por eles. Fica isolada do App de
// proposito: abrir e fechar um momento so renderiza esta camada.

import { lazy, Suspense } from 'react'
import { momentos, textoDoMomento, useMomentoAberto } from '../momentos'
import type { ChaveCompeticao } from '../tipos'

const Contratacao = lazy(() => import('./Momentos').then((m) => ({ default: m.MomentoContratacao })))
const Gol = lazy(() => import('./Momentos').then((m) => ({ default: m.MomentoGol })))
const Titulo = lazy(() => import('./Momentos').then((m) => ({ default: m.MomentoTitulo })))

export function CamadaMomentos() {
  const m = useMomentoAberto()
  const aoFechar = () => (m ? momentos.fechar(m.n) : undefined)
  // a regiao fica sempre montada: texto novo dentro de uma regiao que ja existe e o que o leitor de tela anuncia
  return (
    <>
      <div className="so-leitor" role="status" aria-live="polite">
        {m ? textoDoMomento(m) : ''}
      </div>
      {m && <Suspense fallback={null}>
      {m.tipo === 'contratacao' && <Contratacao key={m.n} jogador={m.jogador} clube={m.clube} rotulo={m.rotulo} aoFechar={aoFechar} />}
      {m.tipo === 'gol' && (
        <Gol
          key={m.n}
          casa={m.casa}
          fora={m.fora}
          marcou={m.marcou}
          contra={m.contra}
          autor={m.autor}
          minuto={m.minuto}
          curto={m.curto}
          aoFechar={aoFechar}
        />
      )}
      {m.tipo === 'titulo' && <Titulo key={m.n} chave={m.chave as ChaveCompeticao} clube={m.clube} subtitulo={m.subtitulo} extras={m.extras} aoFechar={aoFechar} />}
      </Suspense>}
    </>
  )
}
