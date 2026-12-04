// Simular: o tamanho do pulo e as condicoes de parar antes.
//
// Jogo a jogo, 1 semana, 1 mes, ate a janela e a temporada toda. O navegador
// roda o laco uma semana por pedido - a barra anda, o relato de cada semana
// aparece na hora e o Parar vale no fim da semana em curso. Quem diz quantas
// semanas cada opcao cobre, e por que parar, e o servidor.
//
// A ultima escolha e as paradas ficam guardadas no navegador: quem simula mes
// a mes nao quer remarcar tudo toda vez.
//
// Onda G (G2): no ritmo "Jogo a jogo" o pulo para quando o meu clube joga e a tela da partida abre no modo resultado
// (o jogo corre de 0 ao apito, com o campo 2D); ao fechar ela, o Simular volta com o relato e o jogo aberto.
//
// Onda G (G1a): cada jogo do relato abre o detalhe dele (gols com autor e assistencia, cartoes, posse, chutes,
// melhor em campo, "Ver lance a lance"). O dado ja chegava em cada semana (`partidas`) e era jogado fora: agora
// fica guardado por semana, alinhado ao relato. Acima da lista, o resumo do pulo (so conta o que o relato diz).

import { porque } from '../motivo'
import { useContext, useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react'
import { api, ErroDaApi } from '../api'
import { useFocoInicial } from '../foco'
import { plural } from '../formato'
import { iconeDeEstado } from '../icones'
import type { EventoCaos, OndaCaos, OpcaoAvanco, Paradas, Partida, Pendencia, RelatoSemana } from '../tipos'
import { ResumoPartida } from './Partida'
import { anunciarTitulos } from '../momentos'
import { AbrirPartida } from '../partida'

interface Props {
  /** houve = pelo menos uma semana andou; a tela de tras precisa se refazer. */
  /** eventos = plantoes do modo caos acumulados no pulo */
  /** recado: o que o Painel deve dizer ao voltar (ex.: a janela abriu) */
  aoFechar: (houve: boolean, pendencia: Pendencia | null, eventos: EventoCaos[], recado?: string,
             ondas?: OndaCaos[]) => void
  aoAbrirEscalacao: () => void
  /** a tela da partida (Ver lance a lance) esta aberta por cima: o Simular fica guardado, com o relato, ate ela fechar */
  oculto?: boolean
}

const TEXTO_PARADA: Record<keyof Paradas, string> = {
  lesao: 'alguém do time titular se machucar',
  proposta: 'chegar proposta por um jogador seu',
  quebrado: 'o time ficar sem condição de entrar em campo',
  emprego: 'outro clube quiser contratar você',
}

function lembrar<T>(chave: string, padrao: T): T {
  try {
    const v = localStorage.getItem(chave)
    return v ? (JSON.parse(v) as T) : padrao
  } catch {
    return padrao
  }
}

function guardar(chave: string, valor: unknown) {
  try {
    localStorage.setItem(chave, JSON.stringify(valor))
  } catch {
    // navegador sem armazenamento: so nao lembra da proxima vez
  }
}

export function DialogoAvanco({ aoFechar, aoAbrirEscalacao, oculto }: Props) {
  const caixa = useFocoInicial()
  const [opcoes, setOpcoes] = useState<OpcaoAvanco[]>([])
  const [escolha, setEscolha] = useState<string>(() => lembrar('brasfut.avanco.escolha', 'semana'))
  const [paradas, setParadas] = useState<Paradas | null>(null)
  const [rodando, setRodando] = useState(false)
  const [feitas, setFeitas] = useState(0)
  const [total, setTotal] = useState(0)
  const [semanas, setSemanas] = useState<RelatoSemana[]>([])
  // as partidas do meu clube de cada semana do relato (mesma ordem de `semanas` e de `jogos`)
  const [partidas, setPartidas] = useState<Partida[][]>([])
  // o jogo aberto no detalhe: [indice da semana, indice do jogo]
  const [aberto, setAberto] = useState<[number, number] | null>(null)
  const [motivo, setMotivo] = useState<string | null>(null)
  const [quebrado, setQuebrado] = useState<string | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const pedirParada = useRef(false)
  const houve = useRef(false)
  const andouNestePulo = useRef(false)
  const pendencia = useRef<Pendencia | null>(null)
  const plantao = useRef<EventoCaos[]>([])
  const ondas = useRef<OndaCaos[]>([])
  const fimDoLog = useRef<HTMLDivElement>(null)
  const abrirPartida = useContext(AbrirPartida)

  useEffect(() => {
    api
      .opcoesAvanco()
      .then((r) => {
        setOpcoes(r.opcoes)
        // preferencia antiga salva no navegador nao tem as paradas novas: o servidor completa
        setParadas({ ...r.paradas, ...lembrar('brasfut.avanco.paradas', r.paradas) })
        // a escolha guardada pode nao existir nesta fase (pré-temporada so tem uma)
        if (!r.opcoes.some((o) => o.id === escolha && o.semanas > 0)) setEscolha(r.opcoes[0]?.id ?? 'semana')
      })
      .catch((e) => setErro(e instanceof ErroDaApi ? e.message : String(e)))
    // so na abertura: a escolha guardada entra como ponto de partida
  }, [])

  // chaves de proposito: no Chromium novo scrollIntoView devolve uma Promise,
  // e efeito que devolve algo que nao e funcao derruba a tela inteira
  useEffect(() => {
    fimDoLog.current?.scrollIntoView({ block: 'nearest' })
  }, [semanas])

  const opcao = opcoes.find((o) => o.id === escolha)

  // o pulo em numeros: V/E/D e gols so do que o relato mostra (nada que o motor nao tenha dito)
  const pulo = useMemo(() => {
    const r = { jogos: 0, V: 0, E: 0, D: 0, pro: 0, contra: 0 }
    for (const j of semanas.flatMap((s) => s.jogos)) {
      r.jogos += 1
      r[j.resultado] += 1
      r.pro += j.placar[j.eu]
      r.contra += j.placar[j.eu === 0 ? 1 : 0]
    }
    return r
  }, [semanas])

  const detalhe = aberto ? partidas[aberto[0]]?.[aberto[1]] : undefined
  // a rodada inteira so vale para o jogo dessa mesma competicao (semana com liga e copa: o jogo da copa nao a mostra)
  const rodadaDaSemana = aberto ? semanas[aberto[0]]?.rodada : null
  const rodada = rodadaDaSemana && semanas[aberto![0]].jogos[aberto![1]]?.comp === rodadaDaSemana.comp ? rodadaDaSemana : null
  const detalheRef = useRef<HTMLElement>(null)
  const rolarAoAbrir = useRef(false)
  // clique do tecnico num jogo: abaixo de 1000 px o detalhe fica depois da lista inteira, entao a janela rola ate ele
  const abrirJogo = (i: number, k: number) => {
    if (aberto?.[0] === i && aberto[1] === k) return
    rolarAoAbrir.current = true
    setAberto([i, k])
  }
  useEffect(() => {
    if (!rolarAoAbrir.current) return
    rolarAoAbrir.current = false
    if (window.matchMedia('(max-width: 999px)').matches) detalheRef.current?.scrollIntoView({ block: 'nearest' })
  }, [aberto])

  // terminou: o ultimo jogo ja vem aberto (era o cartao de baixo), a menos que o tecnico tenha escolhido outro
  useEffect(() => {
    if (rodando || aberto) return
    for (let i = partidas.length - 1; i >= 0; i--) {
      if (partidas[i].length) return setAberto([i, partidas[i].length - 1])
    }
  }, [rodando, partidas, aberto])

  const rodar = async (confirmarQuebrado = false) => {
    if (!opcao || !paradas || opcao.semanas <= 0) return
    guardar('brasfut.avanco.escolha', escolha)
    guardar('brasfut.avanco.paradas', paradas)
    setRodando(true)
    setMotivo(null)
    setQuebrado(null)
    setErro(null)
    pedirParada.current = false
    andouNestePulo.current = false  // o /api/salvar do fim so sai se ESTE pulo andou (houve vale para a tela de tras)
    setTotal(opcao.semanas)
    setFeitas(0)
    setAberto(null) // cada pulo termina com o ultimo jogo dele aberto (a escolha durante o pulo vale)
    let confirmar = confirmarQuebrado
    let fim = ''
    let janelaAbriu = ''
    let paraAssistir: Partida | undefined
    try {
      for (let i = 0; i < opcao.semanas; i++) {
        if (pedirParada.current) {
          fim = 'você mandou parar'
          break
        }
        const r = await api.passoAvanco(confirmar, paradas, true)
        if (r.confirmar) {
          // time quebrado antes de entrar em campo
          // "jogar assim mesmo" vale para o pulo inteiro, nao so a primeira semana
          if (paradas.quebrado && !confirmarQuebrado) {
            setQuebrado(r.confirmar.texto)
            fim = 'o time não tem condição de entrar em campo'
            break
          }
          confirmar = true
          i -= 1
          continue
        }
        confirmar = false
        houve.current = true
        andouNestePulo.current = true
        setFeitas(i + 1)
        if (r.semana) {
          setSemanas((l) => [...l, r.semana!])
          setPartidas((l) => [...l, r.partidas ?? []])
        }
        if (r.opcoes) setOpcoes(r.opcoes)
        if (r.pendencia) pendencia.current = r.pendencia
        // o Simular nao para por plantao: junta tudo e o boletim abre no fim
        if (r.plantao?.length) plantao.current = [...plantao.current, ...r.plantao]
        if (r.ondas_caos) ondas.current = r.ondas_caos
        anunciarTitulos(r)
        // a janela abriu: a simulacao acaba aqui e o dialogo fecha - seguir
        // dali atravessava a janela inteira sem o tecnico ver
        if (r.janela_abriu) {
          janelaAbriu = `A janela de transferências abriu (${r.semana?.titulo ?? 'esta semana'}). A simulação parou aqui.`
          fim = r.parar ?? 'a janela de transferências abriu'
          break
        }
        if (r.parar) {
          fim = r.parar
          break
        }
        if (escolha === 'jogo' && r.jogou) {
          fim = 'seu clube jogou'
          paraAssistir = r.partidas?.[0]
          break
        }
      }
    } catch (e) {
      setErro(e instanceof ErroDaApi ? e.message : String(e))
    } finally {
      setRodando(false)
      setMotivo(fim || null)
      // o servidor grava a cada 2 avancos (E3): ao fim do pulo o que sobrou sai agora
      if (andouNestePulo.current) void api.salvar().catch(() => {})
      if (pendencia.current) aoFechar(true, pendencia.current, plantao.current, undefined, ondas.current)
      else if (janelaAbriu) aoFechar(true, null, plantao.current, janelaAbriu, ondas.current)
      // o jogo do meu clube abre na tela da partida (so se o Simular segue aberto: pendencia e janela o fecham)
      else if (paraAssistir && abrirPartida) abrirPartida(paraAssistir)
    }
  }

  const fechar = () => !rodando && aoFechar(houve.current, pendencia.current, plantao.current, undefined, ondas.current)

  return (
    <div
      className="fundo-modal"
      role="dialog"
      aria-modal="true"
      aria-label="Simular"
      hidden={oculto}
      onKeyDown={(e) => e.key === 'Escape' && fechar()}
    >
      <div className="modal modal-largo simular dlg" ref={caixa} tabIndex={-1}>
        <header className="dlg-cab">
          <div className="dlg-textos">
            <div className="dlg-kicker">Avançar o calendario</div>
            <h2>Simular</h2>
            <div className="dlg-sub">Escolha o tamanho do pulo. Fim do estadual e fim da temporada param sempre.</div>
          </div>
          {opcao && opcao.semanas > 0 && !rodando && feitas === 0 && (
            <div className="dlg-selo">{plural(opcao.semanas, 'semana')}</div>
          )}
        </header>
        <div className="dlg-corpo">

        {opcoes.length === 0 && !erro && (
          <div className="mesa-bloco tag-atencao">
            Nada para simular agora: a virada do ano e o começo do estadual têm aviso e resumo
            próprios. Feche e use o botão do topo.
          </div>
        )}

        <fieldset className="simular-bloco" disabled={rodando} hidden={opcoes.length === 0}>
          <legend className="painel-titulo">Quanto avançar</legend>
          <div className="ritmos">
            {opcoes.map((o) => (
              <label
                key={o.id}
                className={`ritmo${escolha === o.id ? ' ativo' : ''}${o.semanas <= 0 ? ' desligada' : ''}`}
              >
                <input
                  type="radio"
                  className="so-leitor"
                  name="ritmo"
                  value={o.id}
                  checked={escolha === o.id}
                  disabled={o.semanas <= 0}
                  onChange={() => setEscolha(o.id)}
                />
                <span className="ritmo-nome">{o.rotulo}</span>
                <span className="ritmo-nota">{o.semanas > 0 ? o.nota : 'nada para simular agora'}</span>
              </label>
            ))}
          </div>
        </fieldset>

        {paradas && (
          <fieldset className="simular-bloco" disabled={rodando}>
            <legend className="painel-titulo">Parar antes se</legend>
            <div className="paradas">
              {(Object.keys(TEXTO_PARADA) as (keyof Paradas)[]).map((k) => (
                <label key={k} className="avanco-parada">
                  <input
                    type="checkbox"
                    checked={paradas[k]}
                    onChange={(e) => setParadas({ ...paradas, [k]: e.target.checked })}
                  />
                  {TEXTO_PARADA[k]}
                </label>
              ))}
            </div>
          </fieldset>
        )}

        {(rodando || feitas > 0) && (
          <div className="avanco-progresso">
            <div className="avanco-trilho" role="progressbar" aria-label="Semanas simuladas" aria-valuemin={0} aria-valuemax={total || 1} aria-valuenow={feitas}>
              <i style={{ width: `${Math.round((feitas / (total || 1)) * 100)}%` }} />
            </div>
            <span className="avanco-contagem">
              {rodando ? `semana ${feitas} de ${total}` : `${plural(feitas, 'semana')} simulada${feitas === 1 ? '' : 's'}`}
            </span>
          </div>
        )}

        {quebrado && (
          <div className="mesa-bloco avanco-quebrado">
            <div className="linha-critica pre-linha">{quebrado}</div>
            <div className="modal-acoes a-esquerda">
              <button type="button" className="bt-fantasma" onClick={aoAbrirEscalacao}>
                Abrir escalação
              </button>
              <button type="button" className="bt-fantasma bt-perigo" onClick={() => rodar(true)}>
                Jogar assim mesmo
              </button>
            </div>
          </div>
        )}

        {pulo.jogos > 0 && (
          <div className="simular-pulo">
            <strong>{plural(pulo.jogos, 'jogo')}</strong> · {pulo.V}V {pulo.E}E {pulo.D}D · gols {pulo.pro} x {pulo.contra}
            {pulo.pro !== pulo.contra && ` (saldo ${pulo.pro > pulo.contra ? '+' : ''}${pulo.pro - pulo.contra})`}
          </div>
        )}

        {semanas.length > 0 && (
          <div className="simular-mestre">
          <div className="relato" aria-live="polite">
            {semanas.map((sem, i) => (
              <section className="relato-semana" key={i} aria-label={sem.titulo}>
                <h3 className="relato-titulo">
                  {sem.titulo}
                  {sem.tabela && ` · ${sem.tabela.posicao}º de ${sem.tabela.de} (${plural(sem.tabela.pontos, 'ponto')})`}
                </h3>
                {sem.jogos.length === 0 && <div className="relato-vazio">sem jogo · o elenco descansou</div>}
                {sem.jogos.map((j, k) => {
                  const p = partidas[i]?.[k]
                  const sel = aberto?.[0] === i && aberto[1] === k
                  return (
                  <div
                    className={`relato-jogo${p ? ' clicavel' : ''}${sel ? ' aberto' : ''}`}
                    key={k}
                    {...(p && {
                      role: 'button',
                      tabIndex: 0,
                      'aria-pressed': sel,
                      'aria-label': `Detalhe: ${j.times[0]} ${j.placar[0]} x ${j.placar[1]} ${j.times[1]}`,
                      onClick: () => abrirJogo(i, k),
                      onKeyDown: (e: KeyboardEvent) => {
                        if (e.key !== 'Enter' && e.key !== ' ') return
                        e.preventDefault()
                        abrirJogo(i, k)
                      },
                    })}
                  >
                    <span
                      className={`forma-badge ${j.resultado}`}
                      aria-label={{ V: 'vitoria', E: 'empate', D: 'derrota' }[j.resultado]}
                    >
                      {j.resultado}
                    </span>
                    <span className={`relato-time${j.eu === 0 ? ' eu' : ''}`}>{j.times[0]}</span>
                    <span className={`relato-placar ${j.estado}`}>
                      {j.placar[0]} x {j.placar[1]}
                    </span>
                    <span className={`relato-time fora${j.eu === 1 ? ' eu' : ''}`}>{j.times[1]}</span>
                    <span className="relato-comp">{j.comp}</span>
                    {j.decisao && (
                      <span className={`relato-decisao ${j.decisao.estado}`}>
                        {iconeDeEstado(j.decisao.estado, 14)}
                        {j.decisao.texto}
                      </span>
                    )}
                  </div>
                  )
                })}
                {sem.avisos.map((a, k) => (
                  <div className={`relato-aviso ${a.estado}`} key={k}>
                    {iconeDeEstado(a.estado, 14)}
                    {a.texto}
                  </div>
                ))}
              </section>
            ))}
            {motivo && !rodando && <div className="relato-fim">Parou: {motivo}</div>}
            <div ref={fimDoLog} />
          </div>
          {detalhe && (
            <aside className="simular-detalhe" aria-label="Detalhe do jogo" ref={detalheRef}>
              <ResumoPartida key={detalhe.chave} partidas={[detalhe]} historico={0} rotulo="Jogo aberto" />
              {rodada && (
                <section className="painel simular-rodada" aria-label="Rodada inteira">
                  <span className="painel-titulo">{rodada.comp} · a rodada inteira</span>
                  <ul>
                    {rodada.jogos.map((j, k) => (
                      <li key={k} className={j.meu ? 'eu' : undefined}>
                        <span>{j.times[0]}</span>
                        <span>
                          {j.placar[0]} x {j.placar[1]}
                        </span>
                        <span>{j.times[1]}</span>
                      </li>
                    ))}
                  </ul>
                </section>
              )}
            </aside>
          )}
          </div>
        )}
        {erro && <div className="mesa-linha linha-critica">{erro}</div>}

        </div>

        <div className="modal-acoes">
          <button type="button" className="bt-fantasma bt-media" title={porque([[rodando, 'Espere a simulacao parar']])}
          disabled={rodando} onClick={fechar}>
            Fechar
          </button>
          {rodando ? (
            <button type="button" className="bt-fantasma bt-media bt-perigo" onClick={() => (pedirParada.current = true)}>
              Parar
            </button>
          ) : (
            <button
              type="button"
              className="bt-acao bt-media"
              title={porque([[!opcao, 'Escolha um ritmo'], [!opcao || opcao.semanas <= 0, 'Não há semanas para simular nesse ritmo']])}
              disabled={!opcao || opcao.semanas <= 0}
              onClick={() => rodar(false)}
            >
              {feitas > 0 ? 'Simular mais' : 'Simular'}
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
