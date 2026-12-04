// Competicoes: cada torneio com a profundidade que ele tem.
//
// Pontos corridos mostra a tabela inteira ao lado das rodadas, com o
// navegador de rodada abrindo na que vem - e os meus jogos numa faixa propria.
// Mata-mata mostra fase por fase: ida, volta, agregado e penaltis nas jogadas,
// os confrontos ja sorteados da proxima e o que ainda falta.
//
// A tela abre num mosaico (direcao A do redesign): um bloco por torneio do meu
// clube, mais as telas vizinhas da aba (Classificacao e Estatisticas) e uma
// lista curta dos torneios sem o meu clube. Setas movem o foco entre os blocos
// e Enter abre; o bloco aberto mostra o detalhe de sempre.
//
// O seletor separa os torneios do meu clube dos outros: sao ate trinta
// estaduais no ano, e botao para cada um afogaria os quatro que importam.

import { porque, AGUARDE } from '../motivo'
import { useEffect, useRef, useState, type CSSProperties } from 'react'
import { agrupar } from '../formato'
import { CabecalhoTela } from '../componentes/CabecalhoTela'
import { Chip, Pele, nomeParaPele } from '../componentes/Competicao'
import { Grade, type Coluna } from '../componentes/Grade'
import { LegendaZonas, MarcaZona } from '../componentes/Zona'
import { Escudo } from '../componentes/Escudo'
import { iconeDeEstado } from '../icones'
import type {
  DetalheCopa,
  DetalhePontos,
  FaseCopa,
  GrupoCopa,
  JogoCopa,
  ItemCompeticao,
  LinhaClassificacao,
  ResumoTorneio,
  TelaCompeticoes,
} from '../tipos'
import { andarPelasSetas, focarBloco } from '../mosaico'
import '../estilo/central.css'
import '../estilo/hub.css'

interface Props {
  tela: TelaCompeticoes
  /** chegou por um link para um torneio especifico: abre o detalhe, nao o mosaico */
  comAlvo: boolean
  ocupado: boolean
  aoTrocar: (alvo: string) => void
  /** abre outra tela (Classificacao, Estatisticas) */
  aoIrPara: (tela: string) => void
}

const COLUNAS: Coluna<LinhaClassificacao>[] = [
  {
    chave: 'pos',
    rotulo: 'Pos',
    largura: '52px',
    classe: 'num',
    render: (l) => (
      <span className="linha-inline">
        <MarcaZona zona={l.zona} texto={l.zona_texto} />
        {l.pos}
      </span>
    ),
  },
  { chave: 'clube', rotulo: 'Clube', largura: 'minmax(110px, 1fr)', classe: 'corta', render: (l) => l.clube },
  { chave: 'p', rotulo: 'Pts', largura: '38px', classe: 'num', render: (l) => <strong>{l.p}</strong> },
  { chave: 'j', rotulo: 'J', largura: '30px', classe: 'num', render: (l) => l.j },
  { chave: 'v', rotulo: 'V', largura: '30px', classe: 'num', render: (l) => l.v },
  { chave: 'e', rotulo: 'E', largura: '30px', classe: 'num', render: (l) => l.e },
  { chave: 'd', rotulo: 'D', largura: '30px', classe: 'num', render: (l) => l.d },
  { chave: 'sg', rotulo: 'SG', largura: '38px', classe: 'num', render: (l) => (l.sg > 0 ? `+${l.sg}` : l.sg) },
]

function placar(gc: number | null, gf: number | null) {
  return gc === null || gf === null ? 'x' : `${gc} x ${gf}`
}

// ------------------------------------------------------------ pontos corridos
function Pontos({ d }: { d: DetalhePontos }) {
  const [rodada, setRodada] = useState(d.rodada_atual)
  useEffect(() => {
    setRodada(d.rodada_atual)
  }, [d.id, d.rodada_atual])
  const r = d.rodadas[rodada]
  // estadual: com o mata-mata em curso, as fases vem antes da primeira fase;
  // antes disso, o chaveamento a definir fica embaixo das tabelas
  const emMata = d.mata?.some((f) => f.estado !== 'futura') ?? false
  const fasesMata = d.mata && (
    <>
      {[...d.mata].reverse().map((f) => (
        <Fase f={f} key={`${d.id}-${f.nome}`} />
      ))}
    </>
  )

  return (
    <>
      {d.situacao && <Situacao s={d.situacao} campeao={null} />}

      {d.meus_jogos.length > 0 && (
        <section className="painel meus-jogos" aria-label="Seus jogos">
          <div className="painel-titulo">Seus jogos</div>
          <div className="meus-jogos-faixa">
            {d.meus_jogos.map((j) => (
              <button
                type="button"
                key={j.rodada}
                className={`jogo-chip ${j.resultado ?? 'aberto'}${j.rodada - 1 === rodada ? ' ativo' : ''}`}
                title={`Rodada ${j.rodada}: ${j.casa} ${placar(j.gc, j.gf)} ${j.fora}`}
                onClick={() => setRodada(j.rodada - 1)}
              >
                <span className="jc-rodada">R{j.rodada}</span>
                <span className="jc-placar">{j.resultado ? `${j.gc}-${j.gf}` : 'a jogar'}</span>
              </button>
            ))}
          </div>
        </section>
      )}

      {emMata && fasesMata}

      <div className="competicao-corpo">
        <div className="competicao-tabelas">
          {d.grupos ? (
            d.grupos.map((g, i) => (
              <section className="painel painel-lista" key={g.nome}>
                <div className="painel-cab cab-tabela">
                  <span className="painel-titulo">
                    {d.fase1} · {g.nome}
                  </span>
                  {i === 0 && <span className="tag-fraco txt-p">{d.legenda}</span>}
                </div>
                <Grade
                  colunas={COLUNAS}
                  itens={g.linhas}
                  idDe={(l) => l.pos}
                  classeDe={(l) => `${l.zona}${l.eu ? ' eu' : ''}`}
                />
                <LegendaZonas linhas={g.linhas} />
              </section>
            ))
          ) : (
            <section className="painel painel-lista">
              <div className="painel-cab cab-tabela">
                <span className="painel-titulo">{d.fase1 ?? 'Classificacao'}</span>
                <span className="tag-fraco txt-p">{d.legenda}</span>
              </div>
              <Grade
                colunas={COLUNAS}
                itens={d.linhas}
                idDe={(l) => l.pos}
                classeDe={(l) => `${l.zona}${l.eu ? ' eu' : ''}`}
                vazio={d.vazio ?? undefined}
              />
              <LegendaZonas linhas={d.linhas} />
            </section>
          )}
        </div>

        <section className="painel painel-lista" aria-label="Rodadas">
          <div className="navegador-rodada">
            <button
              type="button"
              className="bt-fantasma bt-mini"
              title={porque([[rodada <= 0, 'Esta é a primeira rodada']])}
              disabled={rodada <= 0}
              aria-label="Rodada anterior"
              onClick={() => setRodada(rodada - 1)}
            >
              ◀
            </button>
            <span className="painel-titulo" aria-live="polite">
              {d.fase1 && `${d.fase1} · `}Rodada {r?.numero ?? '-'} de {d.rodadas.length}
              {r && !r.jogada && ' · a jogar'}
              {r && r.jogada && !r.registrada && ' · sem registro'}
            </span>
            <button
              type="button"
              className="bt-fantasma bt-mini"
              title={porque([[rodada >= d.rodadas.length - 1, 'Esta é a última rodada']])}
              disabled={rodada >= d.rodadas.length - 1}
              aria-label="Próxima rodada"
              onClick={() => setRodada(rodada + 1)}
            >
              ▶
            </button>
          </div>
          {r?.jogos.map((j, i) => (
            <div className={`jogo-linha${j.meu ? ' meu' : ''}`} key={i}>
              <span className="jl-casa corta">{j.casa}</span>
              <span className={`jl-placar${j.resultado ? ` res-${j.resultado}` : ''}`}>{placar(j.gc, j.gf)}</span>
              <span className="jl-fora corta">{j.fora}</span>
            </div>
          ))}
          {d.aviso && <div className="vazio">{d.aviso}</div>}
        </section>
      </div>

      {!emMata && fasesMata}
    </>
  )
}

// ------------------------------------------------------------------ mata-mata
function LinhaCopa({ j }: { j: JogoCopa }) {
  const jogado = j.ida !== null
  return (
    <div className={`copa-jogo${j.meu ? ' meu' : ''}`}>
      <span className={`cj-time corta${j.vencedor && j.venceu_a ? ' venceu' : ''}`}>{j.a}</span>
      <span className="cj-placar">
        {!jogado ? (
          'x'
        ) : (
          <>
            {j.ida![0]} x {j.ida![1]}
            {j.volta && (
              <span className="tag-fraco">
                {' '}· volta {j.volta[0]} x {j.volta[1]} · agregado {j.agregado![0]} x {j.agregado![1]}
              </span>
            )}
            {j.penaltis && <span className="tag-atencao"> · penaltis: {j.penaltis}</span>}
          </>
        )}
      </span>
      <span className={`cj-time dir corta${j.vencedor && !j.venceu_a ? ' venceu' : ''}`}>{j.b}</span>
    </div>
  )
}

function Fase({ f }: { f: FaseCopa }) {
  // a fase com o meu jogo abre aberta; as outras mostram so o meu confronto
  const [aberta, setAberta] = useState(f.estado === 'sorteada' || f.jogos.length <= 4)
  const meus = f.jogos.filter((j) => j.meu)
  const visiveis = aberta ? f.jogos : meus
  return (
    <section className={`painel copa-fase ${f.estado}`}>
      <div className="painel-cab cab-tabela">
        <span className="painel-titulo">
          {f.nome}
          {f.semana !== null && ` · semana ${f.semana}`}
          {f.nota
            ? ` · ${f.nota}`
            : (f.estado === 'sorteada' && ' · próxima fase, já sorteada') || (f.estado === 'futura' && ' · a sortear')}
        </span>
        {f.jogos.length > 4 && (
          <button type="button" className="bt-fantasma bt-mini" aria-expanded={aberta} onClick={() => setAberta(!aberta)}>
            {aberta ? 'So o meu jogo' : `Ver os ${f.jogos.length} confrontos`}
          </button>
        )}
      </div>
      {visiveis.map((j, i) => (
        <LinhaCopa j={j} key={i} />
      ))}
      {f.estado !== 'futura' && !aberta && meus.length === 0 && (
        <div className="vazio">Seu clube não jogou esta fase.</div>
      )}
    </section>
  )
}

function Situacao({ s, campeao }: { s: NonNullable<DetalheCopa['situacao']>; campeao: string | null }) {
  return (
    <section className={`painel faixa ${s.estado}`}>
      <div className="faixa-icone">{iconeDeEstado(s.estado)}</div>
      <div className="faixa-titulo">{s.texto}</div>
      {campeao && (
        <>
          <div className="espaco" />
          <span className="tag-top negrito">Campeao: {campeao}</span>
        </>
      )}
    </section>
  )
}

function Copa({ d }: { d: DetalheCopa }) {
  const grupos = d.grupos && (
    <Grupos grupos={d.grupos} titulo={d.titulo_grupos ?? 'Fase de grupos'} nota={d.nota_grupos ?? null} />
  )
  return (
    <>
      {d.situacao && <Situacao s={d.situacao} campeao={d.campeao} />}
      {d.aviso && <div className="vazio">{d.aviso}</div>}
      {/* nos grupos, eles vem primeiro; depois, o mata-mata e o que interessa */}
      {d.em_grupos && grupos}
      {/* a fase mais recente primeiro: e ela que interessa agora */}
      {[...d.fases].reverse().map((f) => (
        <Fase f={f} key={`${d.id}-${f.nome}`} />
      ))}
      {!d.em_grupos && grupos}
      {(d.destaques || d.nota_destaques) && (
        <section className="painel" aria-label="Destaques">
          <div className="painel-titulo mb-2">Artilharia e destaques</div>
          <ul className="mb-2 txt-p">
            {d.destaques?.map((x) => (
              <li key={x.texto} className={x.meu ? 'negrito' : undefined}>
                <span className={x.estado === 'ok' ? 'txt-ok' : undefined}>{x.texto}</span>
              </li>
            ))}
          </ul>
          {d.nota_destaques && <div className="tag-fraco">{d.nota_destaques}</div>}
        </section>
      )}
    </>
  )
}

function Grupos({ grupos, titulo, nota }: { grupos: GrupoCopa[]; titulo: string; nota: string | null }) {
  // o meu grupo aberto com os jogos; os outros so a tabela, e da para ver todos
  const [todos, setTodos] = useState(false)
  const meu = grupos.find((g) => g.meu)
  const visiveis = todos || !meu ? grupos : [meu]
  return (
    <section className="painel copa-grupos">
      <div className="painel-cab cab-tabela">
        <span className="painel-titulo">{titulo}</span>
        {meu && (
          <button type="button" className="bt-fantasma bt-mini" aria-expanded={todos} onClick={() => setTodos(!todos)}>
            {todos ? 'So o meu grupo' : `Ver os ${grupos.length} grupos`}
          </button>
        )}
      </div>
      <div className="grade-grupos">
        {visiveis.map((g) => (
          <div key={g.nome} className="grupo-copa">
            {grupos.length > 1 && (
              <div className="painel-titulo cab-grupo">{g.nome}</div>
            )}
            <Grade
              colunas={COLUNAS}
              itens={g.linhas}
              idDe={(l) => l.pos}
              classeDe={(l) => `${l.zona}${l.eu ? ' eu' : ''}`}
              ordenavel={false}
            />
            <LegendaZonas linhas={g.linhas} />
            {g.meu && (
              <ul className="jogos-grupo">
                {g.jogos.filter((j) => j.meu).map((j, i) => (
                  <li key={i} className={j.resultado ? `res-${j.resultado}` : ''}>
                    <span className="tag-fraco">R{j.rodada} · sem {j.semana}</span>
                    <span>
                      {j.casa} <strong>{placar(j.gc, j.gf)}</strong> {j.fora}
                    </span>
                    {j.resultado && <span className={`letra-res ${j.resultado}`}>{j.resultado}</span>}
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>
      {nota && (
        <div className="tag-fraco rodape-tabela">
          {nota}
        </div>
      )}
    </section>
  )
}

// ====================================================================== mosaico
const TELAS_VIZINHAS: [string, string, string][] = [
  ['tabela', 'Classificacao', 'As quatro séries e os estaduais, a tabela inteira de cada um.'],
  ['estatisticas', 'Estatísticas', 'Artilheiros, assistências e o que o campeonato tem de melhor.'],
]

/** "rodada 0 de 38" na semana 1 le melhor como o que vem: Comeca na rodada 1. */
function estadoLegivel(estado: string) {
  const m = /^rodada 0 de (\d+)/i.exec(estado)
  return m ? `Começa na rodada 1 de ${m[1]}` : estado
}

/** O jogo da fase em palavras: "ida em casa", "jogo unico, campo neutro"... */
function ondeJoga(r: Extract<ResumoTorneio, { tipo: 'confronto' }>) {
  if (r.em_casa === null) return r.jogo_unico ? 'jogo unico, campo neutro' : 'campo neutro'
  const lado = r.em_casa ? 'em casa' : 'fora'
  if (r.jogo_unico) return `jogo unico ${lado}`
  // a ida ja foi jogada e a volta nao: o jogo que vem e a volta (no estadual, outra semana)
  return r.ida && !r.volta ? `volta ${lado}` : `ida ${lado}`
}

/** O resumo do torneio no bloco do hub: a tabela ao meu redor ou o meu confronto da fase. */
function MiniResumo({ r }: { r?: ResumoTorneio | null }) {
  if (!r) return null
  if (r.tipo === 'tabela') {
    return (
      <>
        {r.linhas.map((l) => (
          <span key={l.pos} className={`trow${l.eu ? ' eu' : ''}`}>
            <span className="pos">{l.pos}</span>
            <span className="clube">
              <MarcaZona zona={l.zona} />
              <Escudo nome={l.clube} tamanho={16} />
              {l.clube}
            </span>
            <span className="num">{l.sg > 0 ? `+${l.sg}` : l.sg}</span>
            <span className="num forte">{l.p}</span>
          </span>
        ))}
      </>
    )
  }
  return (
    <>
      <span className="txt-p">{r.adversario ? `x ${r.adversario}` : 'você espera esta fase'}</span>
      {r.adversario && <span className="tag-fraco">{ondeJoga(r)}</span>}
      {r.ida && (
        <span className="tag-fraco">
          ida {r.ida[0]} x {r.ida[1]}
          {r.volta && r.agregado ? ` · volta ${r.volta[0]} x ${r.volta[1]} · agregado ${r.agregado[0]} x ${r.agregado[1]}` : ''}
        </span>
      )}
      {r.espera.length > 0 && (
        <span className="tag-fraco">
          esperam: {r.espera.slice(0, 3).join(', ')}
          {r.espera.length > 3 ? ` +${r.espera.length - 3}` : ''}
        </span>
      )}
    </>
  )
}

function Mosaico({ meus, outros, ocupado, foco, aoAbrir, aoIrPara, aoVerTodos }: {
  meus: ItemCompeticao[]
  outros: ItemCompeticao[]
  ocupado: boolean
  /** o bloco que estava aberto: o foco volta a ele (null = nada ganha foco sozinho) */
  foco: string | null
  aoAbrir: (id: string) => void
  aoIrPara: (tela: string) => void
  aoVerTodos: () => void
}) {
  const raiz = useRef<HTMLDivElement>(null)
  useEffect(() => {
    if (foco === null) return
    const blocos = [...(raiz.current?.querySelectorAll<HTMLElement>('[data-tile]') ?? [])]
    const alvo = blocos.find((b) => b.dataset.id === foco)
    if (alvo) focarBloco(blocos, alvo)
    // so ao montar: voltar do detalhe devolve o foco, e nada mais mexe nele
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])
  // a tabela de pontos corridos (o bloco largo) vem antes das copas
  const ordenados = [...meus].sort((a, b) => Number(b.tipo === 'pontos') - Number(a.tipo === 'pontos'))
  // o primeiro bloco e a unica parada de Tab; os outros recebem o foco pelas setas
  let n = 0
  const parada = () => (n++ === 0 ? 0 : -1)
  // o ultimo bloco estica ate o fim da fileira (a grade tem 4 colunas; pontos corridos ocupa 2)
  const celulas = meus.length + meus.filter((c) => c.tipo === 'pontos').length + TELAS_VIZINHAS.length
  const vao = 4 - ((celulas + 3) % 4)
  // em 2 colunas (641-900 px) um total impar deixaria a ultima fileira com uma celula vazia
  const vao2 = celulas % 2 ? 2 : 1
  return (
    <div className="mosaico" role="group" aria-label="Competições" ref={raiz} onKeyDown={andarPelasSetas}>
      {ordenados.map((c) => (
        <button
          key={c.id}
          type="button"
          data-tile=""
          data-id={c.id}
          tabIndex={parada()}
          className={`painel tile hub-bloco${c.tipo === 'pontos' ? ' largo' : ''}`}
          disabled={ocupado}
          onClick={() => aoAbrir(c.id)}
        >
          <Pele chave={c.competicao_chave} titulo={nomeParaPele(c.competicao_chave, c.nome)} />
          <span className="hub-corpo">
            <span className="hub-estado">{estadoLegivel(c.estado)}</span>
            <span className={c.vivo ? 'tag-ok' : 'tag-fraco'}>{c.vivo ? 'em disputa' : 'encerrado para você'}</span>
            <MiniResumo r={c.resumo} />
            <span className="hub-ir">{c.tipo === 'pontos' ? 'tabela e rodadas' : 'jogos e chaveamento'} →</span>
          </span>
        </button>
      ))}
      {TELAS_VIZINHAS.map(([id, nome, texto], i) => (
        <button key={id} type="button" data-tile="" data-id={id} tabIndex={parada()} className="painel tile hub-bloco" style={i === TELAS_VIZINHAS.length - 1 ? ({ '--vao': vao, '--vao2': vao2 } as CSSProperties) : undefined} onClick={() => aoIrPara(id)}>
          <span className="hub-corpo">
            <span className="hub-titulo">{nome}</span>
            <span className="tag-fraco">{texto}</span>
            <span className="hub-ir">abrir →</span>
          </span>
        </button>
      ))}
      {outros.length > 0 && (
        <section className="painel hub-mundo" aria-label="Sem o seu clube">
          <div className="painel-titulo">Sem o seu clube</div>
          <div className="hub-linhas">
            {outros.slice(0, 6).map((c) => (
              <button key={c.id} type="button" data-tile="" data-id={c.id} tabIndex={parada()} className="hub-linha" disabled={ocupado} onClick={() => aoAbrir(c.id)}>
                <Chip chave={c.competicao_chave} rotulo={nomeParaPele(c.competicao_chave, c.nome)} />
                <span className="tag-fraco">{estadoLegivel(c.estado)}</span>
              </button>
            ))}
          </div>
          <button type="button" data-tile="" data-id="todas" tabIndex={parada()} className="hub-ir hub-ver-todas" onClick={aoVerTodos}>
            ver todas as {outros.length} competicoes →
          </button>
        </section>
      )}
    </div>
  )
}

// ======================================================================= tela
export function Competicoes({ tela, comAlvo, ocupado, aoTrocar, aoIrPara }: Props) {
  const atual = tela.lista.find((c) => c.id === tela.alvo)
  const meus = tela.lista.filter((c) => c.meu)
  const outros = tela.lista.filter((c) => !c.meu)
  const alvoEOutro = outros.some((c) => c.id === tela.alvo)
  // abre no mosaico; escolher um bloco leva ao detalhe de sempre
  const [mosaico, setMosaico] = useState(!comAlvo)
  // o bloco que estava aberto: ao voltar pelo botao Mosaico, o foco volta a ele
  const [ultimo, setUltimo] = useState<string | null>(null)
  useEffect(() => {
    if (comAlvo) setMosaico(false)
  }, [comAlvo, tela.alvo])
  const abrir = (id: string) => {
    setUltimo(id)
    setMosaico(false)
    if (id !== tela.alvo) aoTrocar(id)
  }

  if (mosaico) {
    return (
      <div className="tela">
        <CabecalhoTela titulo={tela.titulo} sub={tela.subtitulo} />
        <Mosaico meus={meus} outros={outros} ocupado={ocupado} foco={ultimo} aoAbrir={abrir} aoIrPara={aoIrPara} aoVerTodos={() => { setUltimo('todas'); setMosaico(false) }} />
      </div>
    )
  }

  return (
    <div className="tela">
      <CabecalhoTela titulo={tela.titulo} sub={tela.subtitulo}>
        <button type="button" className="bt-fantasma bt-mini" onClick={() => setMosaico(true)}>
          ← Mosaico
        </button>
      </CabecalhoTela>

      <div className="abas" role="tablist" aria-label="Seus torneios">
        {meus.map((c) => (
          <button
            key={c.id}
            type="button"
            role="tab"
            aria-selected={c.id === tela.alvo}
            className={`aba aba-comp${c.id === tela.alvo ? ' ativa' : ''}`}
            title={porque([[ocupado, AGUARDE]])}
            disabled={ocupado}
            onClick={() => c.id !== tela.alvo && aoTrocar(c.id)}
          >
            <span>{c.nome}</span>
            <span className={`aba-estado${c.vivo ? '' : ' fora'}`}>{c.estado}</span>
          </button>
        ))}
        <label className="campo-rotulo empurra">
          Outros torneios
          <select
            className="seletor"
            value={alvoEOutro ? tela.alvo : ''}
            disabled={ocupado}
            onChange={(e) => e.target.value && aoTrocar(e.target.value)}
          >
            <option value="">escolha…</option>
            {agrupar(outros).map(([grupo, itens]) => (
              <optgroup key={grupo} label={grupo}>
                {itens.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.nome} · {c.estado}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>
      </div>

      <div className="comp-topo">
        <Pele chave={tela.detalhe.competicao_chave} titulo={nomeParaPele(tela.detalhe.competicao_chave, atual?.nome)}>
          {atual && <span className="pele-nota">{atual.estado}</span>}
        </Pele>
      </div>

      {tela.detalhe.tipo === 'pontos' ? <Pontos d={tela.detalhe} /> : <Copa d={tela.detalhe} />}
    </div>
  )
}
