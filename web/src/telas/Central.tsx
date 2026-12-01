// A Central do redesign FIFA 17 (fase 3): o que o tecnico ve ao abrir o jogo.
//
// Semana com jogo do meu clube (direcao B, "dia de jogo"): o hero do
// confronto com a pele da competicao, os botoes de jogar e uma fileira de
// blocos sobre aquele jogo. Semana sem jogo e fora de temporada (direcao A):
// o mosaico, blocos de tamanhos diferentes que levam as telas da aba, com o
// foco em azul e setas e Enter para andar. Desenhos em
// docs/design/redesign-fifa17/ (Central-Jogo-*.html e Painel-A-Mosaico.html).
// Tudo vem do contrato que o Painel ja tem (jogos_semana, cansados,
// competicao_chave e competicao_formato): nenhum campo novo.

import { useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { CartaFut } from '../componentes/CartaFut'
import { Chip, Pele, infoDaCompeticao, nomeParaPele } from '../componentes/Competicao'
import { Escudo } from '../componentes/Escudo'
import { dinheiro, plural } from '../formato'
import { MarcaZona } from '../componentes/Zona'
import { EscudoRival } from '../icones'
import type { DadosPainel, EmJogo, Escalacao, JogoDaSemana, SemanaCalendario } from '../tipos'

const MANDO = { casa: 'em casa', fora: 'fora', neutro: 'campo neutro' } as const
const FORMATO = { pontos: 'pontos corridos', 'mata-mata': 'mata-mata', grupos: 'fase de grupos' } as const
const CONDICAO = (c: number) => (c < 45 ? 'critico' : 'atencao')

export interface AcoesCentral {
  aoIr: (destino: string) => void
  aoAvancar: () => void
  aoJogar: () => void
  aoDefinirAuto: (ligada: boolean) => void
  mudandoAuto: boolean
  ocupado: boolean
}

// ------------------------------------------------------------------ pecas soltas
function Forma({ forma }: { forma: DadosPainel['resultados']['forma'] }) {
  if (forma.length === 0) return null
  return (
    <div className="forma" aria-label={forma.map((f) => f.descricao).join(', ')}>
      {forma.map((f, i) => (
        <span className={`forma-badge ${f.letra}`} key={i} title={f.descricao}>
          {f.letra}
        </span>
      ))}
    </div>
  )
}

/** O XI em miniatura: so os pontos, na posicao que o motor mandou. */
function MiniCampo({ escalacao }: { escalacao: Escalacao }) {
  return (
    <div className="mini-campo" aria-hidden="true">
      {escalacao.jogadores.map((j) => (
        <i key={j.id} className={`mini-ponto ${j.estado}`} style={{ left: `${j.x}%`, top: `${j.y}%` }} />
      ))}
    </div>
  )
}

function ressalva(escalacao: Escalacao): string | null {
  const j = escalacao.jogadores.find((x) => x.estado !== 'ok')
  if (!j) return null
  const mais = escalacao.jogadores.filter((x) => x.estado !== 'ok').length - 1
  return `${j.curto}: ${j.obs || `${j.cond} de fisico`}${mais > 0 ? ` e mais ${mais}` : ''}`
}

function Cab({ titulo, ver, aoVer }: { titulo: string; ver?: string; aoVer?: () => void }) {
  return (
    <div className="bloco-cab">
      <span className="painel-titulo">{titulo}</span>
      {ver && aoVer && (
        <button type="button" className="bt-link" onClick={aoVer}>
          {ver}
        </button>
      )}
    </div>
  )
}

function Estilo({ dados }: { dados: DadosPainel }) {
  const e = dados.proximo.tipo === 'jogo' ? dados.proximo.estilo : undefined
  return e ? (
    <span className="hero-linha" title={e.desc}>
      estilo dele: <strong>{e.nome}</strong> · deve vir {e.tatica}
    </span>
  ) : null
}

// -------------------------------------------------------------------- dia de jogo
function Lado({ nome, linha, forma }: { nome: string | null; linha: string | null; forma?: DadosPainel['resultados']['forma'] }) {
  return (
    <div className="hero-lado">
      {nome ? (
        <Escudo nome={nome} tamanho={96} />
      ) : (
        <div className="escudo gg">
          <EscudoRival tamanho={24} />
        </div>
      )}
      <span className="hero-nome">{nome ?? 'A definir'}</span>
      {linha && <span className="hero-sub">{linha}</span>}
      {forma && <Forma forma={forma} />}
    </div>
  )
}

function Cenarios({ e }: { e: EmJogo }) {
  const itens = [
    { rot: 'Vitória', cls: 'ok', pts: e.pontos.vitoria, pos: e.vitoria },
    { rot: 'Empate', cls: '', pts: e.pontos.empate, pos: e.empate },
    { rot: 'Derrota', cls: 'critico', pts: e.pontos.derrota, pos: e.derrota },
  ]
  return (
    <div className="hero-cenarios">
      {itens.map((i) => (
        <div key={i.rot} className="hero-cenario">
          <span className={`hero-cenario-rot ${i.cls}`}>{i.rot}</span>
          <span>
            {i.pts} pts · {i.pos}º{i.pos <= e.vagas && e.vagas_rotulo ? ` · ${e.vagas_rotulo}` : ''}
          </span>
        </div>
      ))}
    </div>
  )
}

function Centro({ dados, jogo }: { dados: DadosPainel; jogo: JogoDaSemana }) {
  const mata = jogo.competicao_formato === 'mata-mata' && jogo.perna !== null
  const outra = jogo.perna === 'ida' ? 'Volta' : jogo.perna === 'volta' ? 'Ida' : null
  const inverso = jogo.mando === 'casa' ? 'fora' : jogo.mando === 'fora' ? 'em casa' : 'campo neutro'
  return (
    <div className="hero-centro">
      {mata ? (
        <>
          <span className="hero-rot">{jogo.perna === 'unica' ? 'Jogo único' : 'Agregado'}</span>
          {jogo.agregado ? (
            <span className="hero-placar">{jogo.agregado[0]} – {jogo.agregado[1]}</span>
          ) : (
            <span className="hero-vs">VS</span>
          )}
          <div className="hero-pernas">
            <div className="hero-perna">
              <strong>{jogo.perna === 'ida' ? 'Ida' : jogo.perna === 'volta' ? 'Volta' : 'Jogo único'}</strong>
              {MANDO[jogo.mando]}
            </div>
            {outra && (
              <div className="hero-perna fraca">
                <strong>{outra}</strong>
                {jogo.mando === 'neutro' ? 'campo neutro' : inverso}
              </div>
            )}
          </div>
          {jogo.premio_fase !== null && (
            <span className="hero-linha">
              {jogo.final ? 'O título vale' : 'Passar de fase vale'} <strong>{dinheiro(jogo.premio_fase)}</strong>
              {jogo.espera && jogo.espera.length > 0 && <> · esperam: {jogo.espera.join(', ')}</>}
            </span>
          )}
        </>
      ) : (
        <>
          <span className="hero-vs">VS</span>
          <span className="hero-linha">
            {MANDO[jogo.mando]}
            {jogo.adversario ? '' : ' · adversário a definir'}
          </span>
          <Estilo dados={dados} />
          {jogo.em_jogo && <Cenarios e={jogo.em_jogo} />}
        </>
      )}
    </div>
  )
}

function Hero({ dados, jogo, a }: { dados: DadosPainel; jogo: JogoDaSemana; a: AcoesCentral }) {
  const info = infoDaCompeticao(jogo.competicao_chave)
  const jogos = dados.jogos_semana.length
  const ok = dados.prontidao.estado === 'ok'
  const meu = jogo.em_jogo
    ? `${jogo.em_jogo.atual}º · ${jogo.em_jogo.pontos.atual} pts`
    : jogo.grupo?.linhas.find((l) => l.eu)
      ? `${jogo.grupo.linhas.find((l) => l.eu)!.pos}º do grupo · ${jogo.grupo.linhas.find((l) => l.eu)!.p} pts`
      : null
  const dele = dados.tabela.linhas.find((l) => l.clube === jogo.adversario) ?? null
  const deleGrupo = jogo.grupo?.linhas.find((l) => l.clube === jogo.adversario) ?? null
  const linhaDele =
    jogo.competicao_formato === 'pontos' && dele
      ? `${dele.pos}º · ${dele.pts} pts`
      : deleGrupo
        ? `${deleGrupo.pos}º do grupo · ${deleGrupo.p} pts`
        : null
  return (
    <section className={`hero comp comp-${info.slug}`} style={info.estilo} aria-label="Jogo da semana">
      <Pele
        chave={jogo.competicao_chave}
        titulo={nomeParaPele(jogo.competicao_chave, jogo.competicao)}
        subtitulo={jogo.fase ?? undefined}
      >
        <span className="hero-etiquetas">
          <span className="hero-etiqueta">{FORMATO[jogo.competicao_formato]}</span>
          {jogos > 1 && <span className="hero-etiqueta">{plural(jogos, 'jogo')} nesta semana</span>}
          {ok && <span className="hero-pronto">{dados.prontidao.titulo}</span>}
        </span>
      </Pele>
      <div className="hero-corpo">
        <Lado nome={dados.cabecalho.clube} linha={meu} forma={dados.resultados.forma} />
        <div className="hero-meio">
          <Centro dados={dados} jogo={jogo} />
          <div className="hero-botoes">
            <button type="button" className="bt-fantasma" disabled={a.ocupado} onClick={a.aoAvancar}>
              Jogar sem assistir
            </button>
            <button type="button" className="bt-acao hero-ao-vivo" disabled={a.ocupado} onClick={a.aoJogar}>
              {jogos > 1 ? 'Jogar a semana ao vivo' : 'Jogar ao vivo'}
            </button>
          </div>
        </div>
        <Lado nome={jogo.adversario} linha={linhaDele} />
      </div>
    </section>
  )
}

// ---------------------------------------------------------------------- blocos
function BlocoXI({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const e = dados.escalacao
  const nota = ressalva(e)
  return (
    <section className="painel bloco foco">
      <div className="bloco-cab">
        <span className="painel-titulo">Seu XI · {e.formacao}</span>
        <div className="alavanca">
          <button type="button" className={e.auto ? 'ativo' : ''} disabled={a.mudandoAuto} onClick={() => a.aoDefinirAuto(true)}>
            Auto
          </button>
          <button type="button" className={!e.auto ? 'ativo' : ''} disabled={a.mudandoAuto} onClick={() => a.aoDefinirAuto(false)}>
            Manual
          </button>
        </div>
      </div>
      <MiniCampo escalacao={e} />
      <div className={`bloco-nota ${nota ? 'atencao' : 'ok'}`}>{nota ?? 'Ninguém improvisado ou desgastado.'}</div>
    </section>
  )
}

function BlocoCansados({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const jogos = dados.jogos_semana.length
  return (
    <section className="painel bloco atencao-bloco">
      <Cab titulo={jogos > 1 ? `Semana com ${jogos} jogos` : 'Cansados'} />
      <div className="bloco-nota">
        {jogos > 1 ? 'Pense no rodízio: ' : ''}
        {plural(dados.cansados.length, 'titular', 'titulares')} abaixo de 70 de físico.
      </div>
      <ul className="cansados">
        {dados.cansados.slice(0, 4).map((c) => (
          <li key={c.id}>
            <span>{c.curto} · {c.pos}</span>
            <strong className={CONDICAO(c.cond)}>{c.cond}</strong>
          </li>
        ))}
      </ul>
      <button type="button" className="bt-fantasma bloco-bt" onClick={() => a.aoIr('escalacao')}>
        Ver escalação
      </button>
    </section>
  )
}

function LinhaMini({ pos, nome, sg, pts, eu, zona, texto }: { pos: number; nome: string; sg?: number; pts: number; eu: boolean; zona?: string; texto?: string | null }) {
  return (
    <div className={`trow${eu ? ' eu' : ''}`}>
      <span className="pos">{pos}</span>
      <span className="clube">
        <MarcaZona zona={zona ?? ''} texto={texto} />
        {nome}
      </span>
      <span className="num">{sg === undefined ? '' : sg > 0 ? `+${sg}` : sg}</span>
      <span className="num forte">{pts}</span>
    </div>
  )
}

function BlocoTabela({ dados, jogo, a }: { dados: DadosPainel; jogo: JogoDaSemana; a: AcoesCentral }) {
  const t = dados.tabela
  if (jogo.competicao_formato === 'grupos' && jogo.grupo) {
    return (
      <section className="painel bloco">
        <Cab titulo={jogo.grupo.nome ?? 'Seu grupo'} ver="ver tabela" aoVer={() => a.aoIr('tabela')} />
        {jogo.grupo.linhas.map((l) => (
          <LinhaMini key={l.pos} pos={l.pos} nome={l.clube} sg={l.sg} pts={l.p} eu={l.eu} zona={l.zona} />
        ))}
        <div className="bloco-nota">{jogo.grupo.vagas} avançam</div>
      </section>
    )
  }
  if (jogo.competicao_formato === 'mata-mata') {
    return (
      <section className="painel bloco">
        <Cab titulo="Seu caminho" ver="ver chave" aoVer={() => a.aoIr('copas')} />
        <div className="chave-linha eu">
          <span>{dados.cabecalho.clube}</span>
          <strong>{jogo.agregado ? `${jogo.agregado[0]} – ${jogo.agregado[1]}` : '–'}</strong>
        </div>
        <div className="chave-linha">
          <span>{jogo.adversario ?? 'A definir'}</span>
        </div>
        {jogo.proxima_fase && (
          <div className="chave-linha fraca">
            <span>{jogo.proxima_fase.nome}</span>
            <span>semana {jogo.proxima_fase.semana}</span>
          </div>
        )}
        {jogo.espera && jogo.espera.length > 0 && <div className="bloco-nota">esperam: {jogo.espera.join(', ')}</div>}
      </section>
    )
  }
  return (
    <section className="painel bloco">
      <Cab titulo={t.vazio ? t.titulo : 'Perto de você'} ver="ver tabela" aoVer={() => a.aoIr('tabela')} />
      {t.vazio ? (
        <div className="bloco-nota">{t.vazio}</div>
      ) : (
        t.linhas.map((l) => <LinhaMini key={l.pos} pos={l.pos} nome={l.clube} sg={l.sg} pts={l.pts} eu={l.eu} zona={l.zona} texto={l.zona_texto} />)
      )}
    </section>
  )
}

function BlocoDestaque({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const d = dados.destaques[0]
  if (!d) return null
  return (
    <section className="painel bloco bloco-carta">
      <Cab titulo="Em alta" ver="elenco" aoVer={() => a.aoIr('elenco')} />
      <CartaFut tamanho="media" nome={d.nome} overall={d.ovr} posicao={d.pos} idade={d.idade} pais={d.pais} potencial={d.teto} fisico={d.cond} clube={dados.cabecalho.clube} />
      <span className="bloco-nota">{plural(d.g, 'gol', 'gols')} · {d.a} assist.</span>
    </section>
  )
}

/** As proximas semanas com jogo, do mesmo endpoint do Calendario; falhou, o bloco fica so com esta semana. */
function useProximas(quando: string): SemanaCalendario[] {
  const [semanas, setSemanas] = useState<SemanaCalendario[]>([])
  useEffect(() => {
    let vivo = true
    api
      .calendario()
      .then((r) => {
        const todas = r.tela.blocos.flatMap((b) => b.semanas)
        const i = todas.findIndex((x) => x.atual)
        if (vivo) setSemanas(i < 0 ? [] : todas.slice(i + 1).filter((x) => x.jogos[0]?.competicao_chave).slice(0, 3))
      })
      .catch(() => {})
    return () => {
      vivo = false
    }
  }, [quando])
  return semanas
}

function BlocoSemana({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const proximas = useProximas(dados.cabecalho.quando)
  return (
    <section className="painel bloco">
      <Cab titulo="Sua semana" ver="calendário" aoVer={() => a.aoIr('calendario')} />
      <ul className="semana">
        {dados.jogos_semana.map((j, i) => (
          <li key={i}>
            <Chip chave={j.competicao_chave} rotulo={nomeParaPele(j.competicao_chave, j.competicao) ?? infoDaCompeticao(j.competicao_chave).nome} />
            <span className="semana-txt">
              {j.perna && j.perna !== 'unica' ? `${j.perna === 'ida' ? 'ida' : 'volta'} ` : ''}
              {j.mando === 'fora' ? 'em ' : 'x '}
              {j.adversario ?? 'a definir'}
            </span>
          </li>
        ))}
        {proximas.map((w) => (
          <li key={w.numero} className="semana-prox">
            <span className="semana-num">Sem {w.numero}</span>
            <Chip chave={w.jogos[0].competicao_chave} rotulo={infoDaCompeticao(w.jogos[0].competicao_chave).nome} />
            <span className="semana-txt">
              {w.jogos[0].mando === 'fora' ? 'em ' : 'x '}
              {w.jogos[0].adversario ?? 'a definir'}
              {w.jogos.length > 1 ? ` +${w.jogos.length - 1}` : ''}
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}

export function DiaDeJogo({ dados, jogo, a }: { dados: DadosPainel; jogo: JogoDaSemana; a: AcoesCentral }) {
  const cansados = dados.cansados.length > 0 && dados.jogos_semana.length > 1
  return (
    <>
      <Hero dados={dados} jogo={jogo} a={a} />
      <div className="blocos">
        {cansados ? <BlocoCansados dados={dados} a={a} /> : <BlocoXI dados={dados} a={a} />}
        <BlocoTabela dados={dados} jogo={jogo} a={a} />
        <BlocoDestaque dados={dados} a={a} />
        <BlocoSemana dados={dados} a={a} />
      </div>
    </>
  )
}

// ----------------------------------------------------------------------- mosaico
interface PropsTile {
  classe: string
  titulo: string
  destino: string
  aoIr: (destino: string) => void
  children: React.ReactNode
}

function Tile({ classe, titulo, destino, aoIr, children, primeiro }: PropsTile & { primeiro?: boolean }) {
  return (
    <div
      className={`painel bloco tile ${classe}`}
      role="button"
      tabIndex={primeiro ? 0 : -1}
      data-tile=""
      aria-label={`${titulo}: abrir`}
      onClick={() => aoIr(destino)}
      onKeyDown={(e) => {
        if (e.key === 'Enter') {
          e.preventDefault()
          aoIr(destino)
        }
      }}
    >
      <span className="painel-titulo">{titulo}</span>
      {children}
    </div>
  )
}

/** O tile mais perto na direcao da seta, pelo centro de cada um. */
function vizinho(atual: HTMLElement, todos: HTMLElement[], seta: string): HTMLElement | null {
  const c = (el: HTMLElement) => {
    const r = el.getBoundingClientRect()
    return { x: r.left + r.width / 2, y: r.top + r.height / 2 }
  }
  const a = c(atual)
  const horizontal = seta === 'ArrowLeft' || seta === 'ArrowRight'
  const sinal = seta === 'ArrowLeft' || seta === 'ArrowUp' ? -1 : 1
  let melhor: HTMLElement | null = null
  let custo = Infinity
  for (const t of todos) {
    if (t === atual) continue
    const p = c(t)
    const ao = horizontal ? (p.x - a.x) * sinal : (p.y - a.y) * sinal
    if (ao <= 4) continue
    const lado = Math.abs(horizontal ? p.y - a.y : p.x - a.x)
    const d = ao + lado * 2
    if (d < custo) {
      custo = d
      melhor = t
    }
  }
  return melhor
}

export function Mosaico({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const raiz = useRef<HTMLDivElement>(null)
  const p = dados.proximo
  const d = dados.destaques[0]
  const aoTecla = (e: React.KeyboardEvent) => {
    if (!e.key.startsWith('Arrow')) return
    const todos = [...(raiz.current?.querySelectorAll<HTMLElement>('[data-tile]') ?? [])]
    const atual = (e.target as HTMLElement).closest<HTMLElement>('[data-tile]')
    if (!atual) return
    e.preventDefault()
    const prox = vizinho(atual, todos, e.key)
    if (prox) {
      todos.forEach((t) => (t.tabIndex = -1))
      prox.tabIndex = 0
      prox.focus()
    }
  }
  return (
    <div className="mosaico" ref={raiz} onKeyDown={aoTecla}>
      <Tile primeiro classe="mosaico-proximo foco" titulo="Próximo jogo" destino="calendario" aoIr={a.aoIr}>
        <div className="hero-corpo mosaico-confronto">
          <Lado nome={dados.cabecalho.clube} linha={null} />
          <div className="hero-centro">
            <span className="hero-vs">{p.tipo === 'jogo' ? 'VS' : '—'}</span>
            <span className="hero-linha">
              {p.em_casa === null ? (p.tipo === 'folga' ? 'semana livre' : 'a definir') : p.em_casa ? 'em casa' : 'fora de casa'}
            </span>
          </div>
          <Lado nome={p.tipo === 'jogo' ? p.adversario : null} linha={p.tipo === 'jogo' ? null : p.adversario} />
        </div>
        <span className="bloco-nota">{p.legenda}</span>
      </Tile>
      <Tile classe="mosaico-destaque" titulo="Em alta" destino="elenco" aoIr={a.aoIr}>
        {d && (
          <>
            <CartaFut tamanho="media" nome={d.nome} overall={d.ovr} posicao={d.pos} idade={d.idade} pais={d.pais} potencial={d.teto} fisico={d.cond} clube={dados.cabecalho.clube} />
            <span className="bloco-nota">{plural(d.g, 'gol', 'gols')} · {d.a} assist.</span>
          </>
        )}
      </Tile>
      <Tile classe="mosaico-tabela" titulo={dados.tabela.vazio ? dados.tabela.titulo : 'Perto de você'} destino="tabela" aoIr={a.aoIr}>
        {dados.tabela.vazio ? (
          <div className="bloco-nota">{dados.tabela.vazio}</div>
        ) : (
          dados.tabela.linhas.map((l) => <LinhaMini key={l.pos} pos={l.pos} nome={l.clube} sg={l.sg} pts={l.pts} eu={l.eu} zona={l.zona} texto={l.zona_texto} />)
        )}
      </Tile>
      <Tile classe="mosaico-noticias" titulo="Notícias" destino="noticias" aoIr={a.aoIr}>
        <ul className="manchetes">
          {dados.noticias.slice(0, 3).map((n, i) => (
            <li key={i} className={n.estado}>{n.texto}</li>
          ))}
          {dados.noticias.length === 0 && <li>Nada por aqui ainda.</li>}
        </ul>
      </Tile>
      <Tile classe="mosaico-xi" titulo={`Seu XI · ${dados.escalacao.formacao}`} destino="escalacao" aoIr={a.aoIr}>
        <MiniCampo escalacao={dados.escalacao} />
        <span className={`bloco-nota ${ressalva(dados.escalacao) ? 'atencao' : 'ok'}`}>
          {ressalva(dados.escalacao) ?? 'Ninguém improvisado ou desgastado.'}
        </span>
      </Tile>
      <Tile classe="mosaico-clube" titulo="Clube" destino="financas" aoIr={a.aoIr}>
        <div className="mosaico-chips">
          {dados.cabecalho.chips.slice(0, 3).map((c) => (
            <div key={c.label}>
              <span className="painel-titulo">{c.label}</span>
              <strong className={c.estado}>{c.valor}</strong>
            </div>
          ))}
        </div>
      </Tile>
    </div>
  )
}
