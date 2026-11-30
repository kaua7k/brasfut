// Vitrine das pecas novas do redesign (fase 2), so em desenvolvimento.
//
// `npm run dev` e abra http://localhost:5173/vitrine.html. A pagina e um HTML
// proprio (web/vitrine.html), fora do build: nao entra em web/dist nem em
// web/dist-pages. Mostra cartas das tres faixas, avatares e todas as
// competicoes nos tres jeitos. Os escudos aqui sao de exemplo (sem servidor).

import { createRoot } from 'react-dom/client'
import './estilo/base.css'
import './estilo/vitrine.css'
import { Avatar } from './componentes/Avatar'
import { CartaFut, type DadosCarta } from './componentes/CartaFut'
import { Chip, Emblema, Pele, type ChaveCompeticao } from './componentes/Competicao'
import { Escudo, guardarEscudos } from './componentes/Escudo'
import escudos from './vitrine-escudos.json'
import type { DadosEscudo } from './tipos'

const CLUBES = escudos as DadosEscudo[]

const CARTAS: DadosCarta[] = [
  { nome: 'Rodrigo Alves', overall: 84, posicao: 'ATA', idade: 27, pais: 'Brasil', potencial: '84-88', fisico: 91, clube: CLUBES[0].nome },
  { nome: 'Matheus Cunha Filho', overall: 66, posicao: 'MEI', idade: 31, pais: 'Argentina', potencial: '66-68', fisico: 72, clube: CLUBES[3].nome },
  { nome: 'Caio Bernardes', overall: 48, posicao: 'ZAG/LAT', idade: 19, pais: 'Brasil', potencial: '62-70', fisico: 58, clube: CLUBES[10].nome },
]

const NOMES = [
  'Rodrigo Alves', 'Matheus Cunha Filho', 'Caio Bernardes', 'Thiago Moreira', 'Gabriel Santana', 'Lucas Pereira',
  'Everton Ribeiro', 'João Victor', 'Wellington Dias', 'Felipe Anderson', 'Vinícius Júnior', 'Diego Costa',
]

// os 23 estados com par de tokens proprio
const UFS = ['AC', 'AL', 'AM', 'AP', 'BA', 'CE', 'DF', 'ES', 'GO', 'MA', 'MS', 'MT', 'PA', 'PB', 'PE', 'PI', 'PR', 'RN', 'RO', 'RR', 'SC', 'SE', 'TO']

const COMPETICOES: ChaveCompeticao[] = [
  'serie-a', 'serie-b', 'serie-c', 'serie-d',
  'estadual:RJ', 'estadual:SP', 'estadual:MG', 'estadual:RS',
  ...UFS.map((uf) => `estadual:${uf}` as ChaveCompeticao),
  'copa-do-brasil', 'copa-do-nordeste', 'copa-verde', 'regional', 'libertadores', 'sul-americana', 'supercopa', 'recopa',
  'copinha', 'intercontinental', 'mundial', 'outra',
]

// ?w=390 trava a coluna em 390 px (o Edge headless nao encolhe a janela abaixo de ~500)
const estreita = new URLSearchParams(location.search).get('w') === '390'

function Vitrine() {
  return (
    <main className={`vit${estreita ? ' estreita' : ''}`}>
      <h1>Peças novas · vitrine de desenvolvimento</h1>

      <section>
        <h2>Cartas</h2>
        <div className="vit-linha">
          {CARTAS.map((c) => <CartaFut key={c.nome} {...c} />)}
        </div>
        <div className="vit-linha">
          {CARTAS.map((c) => <CartaFut key={c.nome} {...c} tamanho="media" />)}
        </div>
      </section>

      <section>
        <h2>Avatares</h2>
        <div className="vit-avatares">
          {NOMES.map((n, i) => (
            <figure key={n}>
              <Avatar nome={n} clube={CLUBES[i % CLUBES.length].nome} tamanho={72} />
              <figcaption>{n}</figcaption>
            </figure>
          ))}
          <figure>
            <Avatar nome="Rodrigo Alves" tamanho={72} />
            <figcaption>sem clube</figcaption>
          </figure>
        </div>
        <div className="vit-linha">
          {[24, 32, 48].map((t) => <Avatar key={t} nome="Rodrigo Alves" clube={CLUBES[0].nome} tamanho={t} />)}
          {CLUBES.slice(0, 4).map((c) => <Escudo key={c.nome} nome={c.nome} tamanho={32} />)}
        </div>
      </section>

      <section>
        <h2>Competições</h2>
        <div className="vit-competicoes">
          {COMPETICOES.map((k) => (
            <article key={k} className="vit-comp">
              <Pele chave={k} />
              <div className="vit-comp-corpo">
                <div className="vit-comp-fila">
                  <Chip chave={k} />
                  <Chip chave={k} rotulo="Rodada 12" />
                </div>
                <div className="vit-comp-fila">
                  <Emblema chave={k} tamanho={32} />
                  <Emblema chave={k} tamanho={64} />
                </div>
                <code>{k}</code>
              </div>
            </article>
          ))}
        </div>
        <h3>Pele com conteúdo à direita</h3>
        <Pele chave="copa-do-brasil" subtitulo="Terceira fase · ida e volta">
          <Chip chave="copa-do-brasil" rotulo="Volta · quarta" />
        </Pele>
      </section>
    </main>
  )
}

if (import.meta.env.DEV) {
  guardarEscudos(CLUBES)
  createRoot(document.getElementById('vitrine')!).render(<Vitrine />)
}
