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

import { useEffect, useId, useState, type ReactNode } from 'react'
import { api } from '../api'
import { CartaFut } from '../componentes/CartaFut'
import { Chip, Pele, infoDaCompeticao, nomeParaPele } from '../componentes/Competicao'
import { Escudo } from '../componentes/Escudo'
import { dinheiro, plural } from '../formato'
import { MarcaZona } from '../componentes/Zona'
import { EscudoRival } from '../icones'
import { andarPelasSetas } from '../mosaico'
import type { DadosPainel, EmJogo, Escalacao, JogoDaSemana, Proximo, SemanaCalendario, TelaCalendario, TelaCompeticoes } from '../tipos'

const MANDO = { casa: 'em casa', fora: 'fora', neutro: 'campo neutro' } as const
const FORMATO = { pontos: 'pontos corridos', 'mata-mata': 'mata-mata', grupos: 'fase de grupos' } as const
const CONDICAO = (c: number) => (c < 45 ? 'critico' : 'atencao')
const SEM_JOGO: Record<string, string> = { folga: 'Semana livre: o seu clube não joga', pretemporada: 'Pré-temporada: ainda sem jogo', copa: 'Copa: adversário a definir' }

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

/** O que o XI tem a dizer: vaga aberta (critico) vem antes de improviso e desgaste (atencao). */
function ressalva(escalacao: Escalacao): { texto: string; estado: 'critico' | 'atencao' } | null {
  if (escalacao.vagas_abertas > 0) {
    return { texto: `${plural(escalacao.vagas_abertas, 'vaga')} sem jogador apto: contrate`, estado: 'critico' }
  }
  const j = escalacao.jogadores.find((x) => x.estado !== 'ok')
  if (!j) return null
  const mais = escalacao.jogadores.filter((x) => x.estado !== 'ok').length - 1
  return { texto: `${j.curto}: ${j.obs || `${j.cond} de fisico`}${mais > 0 ? ` e mais ${mais}` : ''}`, estado: 'atencao' }
}

function NotaXI({ escalacao }: { escalacao: Escalacao }) {
  const r = ressalva(escalacao)
  return <div className={`bloco-nota ${r ? r.estado : 'ok'}`}>{r ? r.texto : 'Ninguém improvisado ou desgastado.'}</div>
}

/** Automatico / Manual: mora no cabecalho do bloco do XI, fora do que abre a tela (mosaico). */
function Alavanca({ escalacao, a }: { escalacao: Escalacao; a: AcoesCentral }) {
  return (
    <div className="alavanca">
      <button type="button" className={escalacao.auto ? 'ativo' : ''} disabled={a.mudandoAuto} onClick={() => a.aoDefinirAuto(true)}>
        Auto
      </button>
      <button type="button" className={!escalacao.auto ? 'ativo' : ''} disabled={a.mudandoAuto} onClick={() => a.aoDefinirAuto(false)}>
        Manual
      </button>
    </div>
  )
}

/** Ataque x defesa dos dois times: a prova do veredito, em duas barras finas. */
function Forca({ nome, meu, dele }: { nome: string; meu: number; dele: number }) {
  const fatia = (100 * meu) / Math.max(meu + dele, 0.1)
  const razao = meu / Math.max(dele, 0.1)
  const cor = razao >= 1.05 ? 'ok' : razao >= 0.92 ? '' : 'critico'
  // o sinal repete o que a cor diz: quem nao ve cor continua lendo
  const sinal = meu > dele ? '>' : meu < dele ? '<' : '='
  return (
    <div className="hero-forca">
      <div className="hero-forca-topo">
        <span>{nome}</span>
        <span>
          <strong>{meu.toFixed(1)}</strong> {sinal} {dele.toFixed(1)}
        </span>
      </div>
      <div className="barra">
        <div className={cor} style={{ width: `${fatia}%` }} />
      </div>
    </div>
  )
}

function Forcas({ p }: { p: Proximo }) {
  if (p.tipo !== 'jogo' || p.ataque.dele === null || p.defesa.dele === null) return null
  return (
    <div className="hero-forcas">
      <Forca nome="Seu ataque x defesa dele" meu={p.ataque.meu} dele={p.ataque.dele} />
      <Forca nome="Sua defesa x ataque dele" meu={p.defesa.meu} dele={p.defesa.dele} />
    </div>
  )
}

/** Como o dto escreve o nome do clube nas tabelas (_corta, 18 caracteres). */
const corta = (t: string) => (t.length <= 18 ? t : `${t.slice(0, 17)}…`)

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
          <Forcas p={dados.proximo} />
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
          <Forcas p={dados.proximo} />
        </>
      )}
    </div>
  )
}

function Hero({ dados, jogo, a }: { dados: DadosPainel; jogo: JogoDaSemana; a: AcoesCentral }) {
  const info = infoDaCompeticao(jogo.competicao_chave)
  const formaDele = useFormaRival(jogo.adversario, dados.cabecalho.quando)
  const jogos = dados.jogos_semana.length
  const ok = dados.prontidao.estado === 'ok'
  const meu = jogo.em_jogo
    ? `${jogo.em_jogo.atual}º · ${jogo.em_jogo.pontos.atual} pts`
    : jogo.grupo?.linhas.find((l) => l.eu)
      ? `${jogo.grupo.linhas.find((l) => l.eu)!.pos}º do grupo · ${jogo.grupo.linhas.find((l) => l.eu)!.p} pts`
      : null
  // a tabela e o grupo trazem o nome cortado em 18 caracteres e so a vizinhanca: sem achar, a linha some
  const nomeDele = jogo.adversario ? corta(jogo.adversario) : null
  const dele = nomeDele ? (dados.tabela.linhas.find((l) => l.clube === nomeDele) ?? null) : null
  const deleGrupo = nomeDele ? (jogo.grupo?.linhas.find((l) => l.clube === nomeDele) ?? null) : null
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
          <span className="selo">{FORMATO[jogo.competicao_formato]}</span>
          {jogos > 1 && <span className="selo">{plural(jogos, 'jogo')} nesta semana</span>}
          {ok && <span className="selo ok">{dados.prontidao.titulo}</span>}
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
        <Lado nome={jogo.adversario} linha={linhaDele} forma={formaDele} />
      </div>
    </section>
  )
}

// ---------------------------------------------------------------------- blocos
function BlocoXI({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const e = dados.escalacao
  return (
    <section className="painel bloco">
      <div className="bloco-cab">
        <span className="painel-titulo">Seu XI · {e.formacao} · {e.tatica}</span>
        <Alavanca escalacao={e} a={a} />
      </div>
      <MiniCampo escalacao={e} />
      <NotaXI escalacao={e} />
    </section>
  )
}

function BlocoCansados({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const jogos = dados.jogos_semana.length
  const e = dados.escalacao
  return (
    <section className="painel bloco atencao-bloco">
      <div className="bloco-cab">
        <span className="painel-titulo">{jogos > 1 ? `Semana com ${jogos} jogos` : 'Cansados'}</span>
        <Alavanca escalacao={e} a={a} />
      </div>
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
      {e.vagas_abertas > 0 && <NotaXI escalacao={e} />}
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

/** O Calendario ja existe: a janela de transferencias e as proximas semanas com jogo vem do mesmo endpoint; falhou, os blocos ficam sem isso. */
function useCalendario(quando: string) {
  const [dados, setDados] = useState<{ proximas: SemanaCalendario[]; resumo: TelaCalendario['resumo'] | null }>({ proximas: [], resumo: null })
  useEffect(() => {
    let vivo = true
    // so quando a tela esta ociosa: no Pyodide o motor e um so, e o calendario nao pode atrasar o clique em Jogar
    const buscar = () =>
      api
        .calendario()
        .then((r) => {
          const todas = r.tela.blocos.flatMap((b) => b.semanas)
          const i = todas.findIndex((x) => x.atual)
          const proximas = i < 0 ? [] : todas.slice(i + 1).filter((x) => x.jogos[0]?.competicao_chave).slice(0, 3)
          if (vivo) setDados({ proximas, resumo: r.tela.resumo })
        })
        .catch(() => {})
    const cancelar = quandoOcioso(buscar)
    return () => {
      vivo = false
      cancelar()
    }
  }, [quando])
  return dados
}

function LinhaProxima({ w }: { w: SemanaCalendario }) {
  const j = w.jogos[0]
  return (
    <li className="semana-prox">
      <span className="semana-num">Sem {w.numero}</span>
      <Chip chave={j.competicao_chave} rotulo={infoDaCompeticao(j.competicao_chave).nome} />
      <span className="semana-txt">
        {j.mando === 'fora' ? 'em ' : 'x '}
        {j.adversario ?? 'a definir'}
        {w.jogos.length > 1 ? ` +${w.jogos.length - 1}` : ''}
      </span>
    </li>
  )
}

type FormaDoClube = DadosPainel['resultados']['forma']

/** Os ultimos 5 resultados de `clube` nas rodadas ja jogadas de uma tabela de pontos corridos. */
function formaNaTabela(d: TelaCompeticoes['detalhe'], clube: string): FormaDoClube {
  if (d.tipo !== 'pontos') return []
  const feitos = d.rodadas
    .filter((r) => r.jogada)
    .flatMap((r) => r.jogos.filter((j) => j.gc !== null && j.gf !== null && (j.casa === clube || j.fora === clube)))
  return feitos.slice(-5).map((j) => {
    const saldo = (j.casa === clube ? 1 : -1) * (j.gc! - j.gf!)
    return { letra: saldo > 0 ? 'V' : saldo < 0 ? 'D' : 'E', descricao: `${j.casa} ${j.gc} x ${j.gf} ${j.fora}` }
  })
}

/** A forma do rival sem campo novo na API: le as rodadas que o /api/competicoes ja manda (a
 *  liga do meu clube e, se ele nao esta nela, as series B a D). So com o motor ocioso; sem
 *  achar o rival (clube de fora, estadual) fica sem forma. */
function useFormaRival(rival: string | null, quando: string): FormaDoClube {
  const [forma, setForma] = useState<FormaDoClube>([])
  useEffect(() => {
    setForma([])
    if (!rival) return
    let vivo = true
    const buscar = async () => {
      try {
        let r = await api.competicoes()
        let achou = formaNaTabela(r.tela.detalhe, rival)
        const outras = r.tela.lista.filter((c) => c.tipo === 'pontos' && /^serie-[a-d]$/.test(c.competicao_chave) && c.id !== r.tela.alvo)
        for (let i = 0; vivo && achou.length === 0 && i < outras.length; i++) {
          r = await api.competicoes(outras[i].id)
          achou = formaNaTabela(r.tela.detalhe, rival)
        }
        if (vivo) setForma(achou)
      } catch {
        // sem a forma dele a tela segue igual
      }
    }
    const cancelar = quandoOcioso(buscar)
    return () => {
      vivo = false
      cancelar()
    }
  }, [rival, quando])
  return forma
}

function quandoOcioso(f: () => void): () => void {
  if ('requestIdleCallback' in window) {
    const id = window.requestIdleCallback(f, { timeout: 3000 })
    return () => window.cancelIdleCallback(id)
  }
  const id = setTimeout(f, 800)
  return () => clearTimeout(id)
}

function BlocoSemana({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const { proximas } = useCalendario(dados.cabecalho.quando)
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
          <LinhaProxima key={w.numero} w={w} />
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
  /** posicao no mosaico: so o primeiro bloco e a parada de Tab (as setas movem o resto, mosaico.ts) */
  indice: number
  aoIr: (destino: string) => void
  /** controles do bloco (a alavanca do XI): ficam fora do botao que abre a tela */
  acoes?: ReactNode
  children: ReactNode
}

/** O titulo e um botao de verdade (Enter e Espaco abrem) que se estica sobre o bloco todo; o conteudo e a descricao dele. */
function Tile({ classe, titulo, destino, indice, aoIr, acoes, children }: PropsTile) {
  const corpo = useId()
  return (
    <div className={`painel bloco tile ${classe}`}>
      <div className="bloco-cab">
        <button
          type="button"
          className="tile-abrir painel-titulo"
          data-tile={indice}
          tabIndex={indice === 0 ? 0 : -1}
          aria-describedby={corpo}
          onClick={() => aoIr(destino)}
        >
          {titulo}
        </button>
        {acoes}
      </div>
      <div className="tile-corpo" id={corpo}>
        {children}
      </div>
    </div>
  )
}

export function Mosaico({ dados, a }: { dados: DadosPainel; a: AcoesCentral }) {
  const p = dados.proximo
  const d = dados.destaques[0]
  const t = { aoIr: a.aoIr }
  const { proximas, resumo } = useCalendario(dados.cabecalho.quando)
  return (
    <div className="mosaico" onKeyDown={andarPelasSetas}>
      <Tile {...t} indice={0} classe="mosaico-proximo" titulo="Próximo jogo" destino="calendario">
        {p.tipo === 'jogo' ? (
          <>
            <div className="hero-corpo mosaico-confronto">
              <Lado nome={dados.cabecalho.clube} linha={null} />
              <div className="hero-centro">
                <span className="hero-vs">VS</span>
                <span className="hero-linha">{p.em_casa === null ? 'a definir' : p.em_casa ? 'em casa' : 'fora de casa'}</span>
              </div>
              <Lado nome={p.adversario} linha={null} />
            </div>
            <span className="bloco-nota">{p.legenda}</span>
          </>
        ) : (
          <>
            <span className="hero-linha">{SEM_JOGO[p.tipo] ?? 'Sem jogo do seu clube agora'}</span>
            {resumo && (
              <span className="hero-linha">
                Janela de transferências: <strong>{resumo.janela}</strong>
                {resumo.proximo ? <> · próximo: <strong>{resumo.proximo}</strong></> : null}
              </span>
            )}
            <ul className="semana">
              {proximas.map((w) => (
                <LinhaProxima key={w.numero} w={w} />
              ))}
            </ul>
            <span className="bloco-nota">{p.legenda}</span>
          </>
        )}
      </Tile>
      <Tile {...t} indice={1} classe="mosaico-destaque" titulo="Em alta" destino="elenco">
        {d && (
          <>
            <CartaFut tamanho="media" nome={d.nome} overall={d.ovr} posicao={d.pos} idade={d.idade} pais={d.pais} potencial={d.teto} fisico={d.cond} clube={dados.cabecalho.clube} />
            <span className="bloco-nota">{plural(d.g, 'gol', 'gols')} · {d.a} assist.</span>
          </>
        )}
      </Tile>
      <Tile {...t} indice={2} classe="mosaico-tabela" titulo={dados.tabela.vazio ? dados.tabela.titulo : 'Perto de você'} destino="tabela">
        {dados.tabela.vazio ? (
          <div className="bloco-nota">{dados.tabela.vazio}</div>
        ) : (
          dados.tabela.linhas.map((l) => <LinhaMini key={l.pos} pos={l.pos} nome={l.clube} sg={l.sg} pts={l.pts} eu={l.eu} zona={l.zona} texto={l.zona_texto} />)
        )}
      </Tile>
      <Tile {...t} indice={3} classe="mosaico-noticias" titulo="Notícias" destino="noticias">
        <ul className="manchetes">
          {dados.noticias.slice(0, 3).map((n, i) => (
            <li key={i} className={n.estado}>{n.texto}</li>
          ))}
          {dados.noticias.length === 0 && <li>Nada por aqui ainda.</li>}
        </ul>
      </Tile>
      <Tile
        {...t}
        indice={4}
        classe="mosaico-xi"
        titulo={`Seu XI · ${dados.escalacao.formacao} · ${dados.escalacao.tatica}`}
        destino="escalacao"
        acoes={<Alavanca escalacao={dados.escalacao} a={a} />}
      >
        <MiniCampo escalacao={dados.escalacao} />
        <NotaXI escalacao={dados.escalacao} />
      </Tile>
      <Tile {...t} indice={5} classe="mosaico-clube" titulo="Clube" destino="financas">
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
