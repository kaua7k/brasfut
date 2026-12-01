// Quem joga e como joga.
//
// O objeto principal e o campo grande com o XI na formacao do motor, uma ficha
// por titular (componentes/CampoTime.tsx); ao lado ficam os reservas em linhas
// compactas. O resto - formacao, tatica, plano de jogo - fica numa barra so, e o
// que e ajuste fino (mentalidade e os cinco eixos do plano) abre sob demanda.
// O estilo mora em estilo/telas-escalacao.css, que so baixa com esta tela.
//
// A troca e em dois cliques explicitos e so entao o botao. Titular + reserva:
// um sai, o outro entra. Dois titulares: trocam de lugar. Clicar e ja trocar
// seria mais rapido, mas um clique errado no banco tiraria alguem do time sem
// o usuario ver quem saiu.
//
// O XI vem do mesmo diagnostico do Painel. A tela nao recalcula forca nem
// improviso: cada troca volta do servidor com os numeros refeitos.
//
// Formacao (decidido com o agente de UX): mentalidade nunca remonta o time; no
// Manual a formacao mantem os mesmos 11 e so reorganiza as vagas; no
// Automatico remonta. Toda troca de formacao pode ser desfeita por alguns
// segundos - o botao aparece no recado, la em cima.

import { porque, AGUARDE } from '../motivo'
import { useLayoutEffect, useRef, useState } from 'react'
import { Avatar } from '../componentes/Avatar'
import { barraFisico, seloCapitao, seloOvr, seloPos } from '../componentes/Celulas'
import { CampoTime, LIMITE_CANSADO } from '../componentes/CampoTime'
import { EditorFormacao } from '../componentes/EditorFormacao'
import { iconeDeEstado, IconeSeta } from '../icones'
import type { Contagem, JogadorBanco, JogadorEmCampo, TelaEscalacao } from '../tipos'
import '../estilo/telas-escalacao.css'

export type AcaoEscalacao =
  | { tipo: 'auto'; ligada: boolean }
  | { tipo: 'esquema'; formacao?: string; tatica?: string; contagem?: Contagem }
  | { tipo: 'montar' }
  | { tipo: 'trocar'; titular: number; reserva: number }
  | { tipo: 'inverter'; a: number; b: number }
  | { tipo: 'plano'; eixo: string; valor: string }
  | { tipo: 'plano-padrao' }
  | { tipo: 'condicional'; condicao: string; minuto: number | null; tatica: string | null }
  | { tipo: 'capitao'; id: number }
  | { tipo: 'intervalo'; ligado: boolean }

interface Props {
  tela: TelaEscalacao
  ocupado: boolean
  /** O Mercado ja migrou? O atalho da faixa depende disso. */
  mercadoPronto: boolean
  aoAbrirFicha: (id: number) => void
  aoAgir: (acao: AcaoEscalacao) => void
  aoIr: (destino: string) => void
}

const MEMORIA_TATICA = 'escalacao:tatica-aberta'

function lerTaticaAberta() {
  try {
    return window.localStorage.getItem(MEMORIA_TATICA) === '1'
  } catch {
    return false
  }
}

function gravarTaticaAberta(aberta: boolean) {
  try {
    window.localStorage.setItem(MEMORIA_TATICA, aberta ? '1' : '0')
  } catch {
    // sem armazenamento: o painel so volta fechado na proxima visita
  }
}

/** Opcao do select: a contagem entre parenteses e o aviso de sem laterais. */
function rotuloOpcao(rotulo: string, c: Contagem, semLaterais: boolean) {
  const detalhe = `${c.ZAG} ZAG · ${c.LAT} LAT · ${c.VOL} VOL · ${c.MEI} MEI · ${c.ATA} ATA`
  return semLaterais && !rotulo.includes('sem laterais') ? `${rotulo} (sem laterais) — ${detalhe}` : `${rotulo} — ${detalhe}`
}

/** Marca ate dois. Clicar no marcado desmarca; dois reservas nao trocam entre
 *  si, entao o reserva novo toma o lugar do antigo; com dois marcados, o
 *  terceiro clique empurra o mais antigo para fora. */
function marcar(atual: number[], id: number, ehTitular: (id: number) => boolean) {
  if (atual.includes(id)) return atual.filter((x) => x !== id)
  let novo = [...atual, id]
  if (!ehTitular(id)) novo = novo.filter((x) => x === id || ehTitular(x))
  return novo.slice(-2)
}

interface Troca {
  resumo: string
  acao: AcaoEscalacao | null
}

export function Escalacao({ tela, ocupado, mercadoPronto, aoAbrirFicha, aoAgir, aoIr }: Props) {
  const [marcados, setMarcados] = useState<number[]>([])
  const [editando, setEditando] = useState(false)
  const [taticaAberta, setTaticaAberta] = useState(lerTaticaAberta)
  const botaoEditar = useRef<HTMLButtonElement>(null)
  const novaVaga = new Set(tela.nova_vaga)
  const saida = tela.prontidao.estrutural
  const pedeAtencao = Boolean(saida) || tela.prontidao.estado !== 'ok'

  const porTitular = new Map(tela.titulares.map((j) => [j.id, j]))
  const porReserva = new Map(tela.banco.map((j) => [j.id, j]))
  const ehTitular = (id: number) => porTitular.has(id)
  // quem saiu do elenco ou do time depois da ultima resposta nao conta mais
  const validos = marcados.filter((id) => porTitular.has(id) || porReserva.has(id))
  const conjunto = new Set(validos)
  // o duplo clique abre a ficha e desfaz a marca que o 1o clique acabou de fazer
  const antesDoClique = useRef<number[]>([])
  const alternar = (id: number) =>
    setMarcados((atual) => {
      antesDoClique.current = atual
      return marcar(atual, id, ehTitular)
    })
  const abrirDeDuploClique = (id: number) => {
    setMarcados(antesDoClique.current)
    aoAbrirFicha(id)
  }

  // o campo ocupa a altura que sobra na tela: mede o que ficou acima dele (faixa de
  // time quebrado, recado de troca) e entrega em --esc-alt; sem isso o XI desce
  // da dobra justo depois de mexer no time
  const corpoRef = useRef<HTMLDivElement>(null)
  useLayoutEffect(() => {
    const corpo = corpoRef.current
    const rolagem = corpo?.closest<HTMLElement>('.tela')
    if (!corpo || !rolagem) return
    const medir = () => {
      const topo = corpo.getBoundingClientRect().top - rolagem.getBoundingClientRect().top + rolagem.scrollTop
      corpo.style.setProperty('--esc-alt', `${Math.max(300, rolagem.clientHeight - topo - 56)}px`)
    }
    medir()
    const olho = new ResizeObserver(medir)
    olho.observe(rolagem)
    return () => olho.disconnect()
  })

  const sairDoEditor = () => {
    setEditando(false)
    // o foco volta para quem abriu o editor, e nao para o topo da pagina
    window.setTimeout(() => botaoEditar.current?.focus(), 0)
  }

  const abrirTatica = () => {
    setTaticaAberta((antes) => {
      gravarTaticaAberta(!antes)
      return !antes
    })
  }

  const troca = descreverTroca()
  function descreverTroca(): Troca {
    const tits = validos.map((id) => porTitular.get(id)).filter((j): j is JogadorEmCampo => Boolean(j))
    const res = validos.map((id) => porReserva.get(id)).filter((j): j is JogadorBanco => Boolean(j))
    if (tits.length === 2) {
      const [a, b] = tits
      if (a.vaga === b.vaga) {
        return { resumo: `${a.nome} e ${b.nome} trocam de lado (${a.vaga})`, acao: { tipo: 'inverter', a: a.id, b: b.id } }
      }
      if (!tela.troca_entre_vagas) {
        return {
          resumo: `${a.vaga} e ${b.vaga} sao vagas diferentes: o motor ainda escolhe sozinho a vaga de cada titular`,
          acao: null,
        }
      }
      return {
        resumo: `${a.nome} vai para ${b.vaga}, ${b.nome} para ${a.vaga}`,
        acao: { tipo: 'inverter', a: a.id, b: b.id },
      }
    }
    if (tits.length === 1 && res.length === 1) {
      const [t] = tits
      const [r] = res
      if (!r.disponivel) return { resumo: `${r.nome} nao tem condicao de jogar`, acao: null }
      return {
        // improviso: a posicao do reserva nao e a da vaga (GOL no lugar de VOL)
        resumo: `sai ${t.nome} (${t.vaga}), entra ${r.nome} (${r.pos})${r.pos.split('/').includes(t.vaga) ? '' : ' (improviso)'}`,
        acao: { tipo: 'trocar', titular: t.id, reserva: r.id },
      }
    }
    if (tits.length === 1) {
      return { resumo: `${tits[0].nome} (${tits[0].vaga}): agora um reserva para entrar, ou outro titular para trocar de lugar`, acao: null }
    }
    if (res.length === 1) return { resumo: `entra ${res[0].nome} (${res[0].pos}): agora marque quem sai`, acao: null }
    return {
      resumo: tela.auto
        ? 'Automatico: a maquina escala o melhor time toda semana. Trocar alguem passa o time para o Manual.'
        : 'Manual: o time e seu. So repomos quem nao pode jogar, nunca reotimizamos por cima.',
      acao: null,
    }
  }

  // titulares que pedem um olho: improviso, desgaste, pendurado ou cansado (< 70)
  const atencao = tela.titulares.filter((j) => j.obs || j.cond < LIMITE_CANSADO)

  const trocar = () => {
    if (!troca.acao) return
    aoAgir(troca.acao)
    setMarcados([])
  }

  return (
    <div className="tela">
      {/* o titulo fica so para o leitor de tela (a aba do topo ja diz onde se esta); a
          forca do time e a dica moram na coluna do campo, para o XI caber sem rolar */}
      <h2 className="so-leitor">{tela.titulo}</h2>

      {/* time pronto vira um selo no cabecalho do campo; so o que pede decisao ocupa uma faixa */}
      {pedeAtencao && (
        <section
          className={`painel faixa ${tela.prontidao.estado}`}
          aria-live="polite"
        >
          <div className="faixa-icone">{iconeDeEstado(tela.prontidao.estado)}</div>
          <div className="encolhe">
            <div className="faixa-titulo">{tela.prontidao.titulo}</div>
            <div className="faixa-detalhe">{tela.prontidao.detalhe}</div>
            {saida && !saida.alternativa && (
              <div className="faixa-detalhe">Nenhuma formacao pronta tira o improviso com este elenco.</div>
            )}
          </div>
          <div className="espaco" />
          {saida?.alternativa && (
            <button
              type="button"
              className="bt-fantasma"
              title={porque([[ocupado, AGUARDE]])}
              disabled={ocupado}
              onClick={() => aoAgir({ tipo: 'esquema', formacao: saida.alternativa!.formacao })}
            >
              Usar {saida.alternativa.formacao}: ataque {saida.alternativa.ataque} / defesa{' '}
              {saida.alternativa.defesa}
            </button>
          )}
          {saida && (
            <button
              type="button"
              className="bt-fantasma"
              disabled={!mercadoPronto || !saida.mercado}
              title={
                !mercadoPronto
                  ? 'o Mercado ainda nao migrou'
                  : !saida.mercado
                    ? 'janela de transferencias fechada'
                    : undefined
              }
              onClick={() => aoIr('mercado')}
            >
              Ver {saida.plural} no Mercado
            </button>
          )}
        </section>
      )}

      {/* ------------------------------------------ comando, esquema e tatica */}
      <section className="painel comando">
        <div className="comando-linha">
          <div className="alavanca" role="group" aria-label="Quem escala o time">
            <button
              type="button"
              className={tela.auto ? 'ativo' : ''}
              aria-pressed={tela.auto}
              title={porque([[ocupado, AGUARDE]], 'A maquina monta o melhor time toda semana')}
              disabled={ocupado}
              onClick={() => aoAgir({ tipo: 'auto', ligada: true })}
            >
              Automatico
            </button>
            <button
              type="button"
              className={!tela.auto ? 'ativo' : ''}
              aria-pressed={!tela.auto}
              title={porque([[ocupado, AGUARDE]], 'O time e seu: so repomos quem nao pode jogar')}
              disabled={ocupado}
              onClick={() => aoAgir({ tipo: 'auto', ligada: false })}
            >
              Manual
            </button>
          </div>

          <span className="comando-divisor" aria-hidden="true" />

          {/* sem rotulo visivel: a opcao ja comeca pelo nome do esquema (4-4-2) */}
          <select
            className="seletor seletor-formacao"
            aria-label="Formacao"
            value={tela.formacao}
            disabled={ocupado || editando}
            onChange={(e) => aoAgir({ tipo: 'esquema', formacao: e.target.value })}
          >
            {tela.personalizada && <option value="Personalizada">{tela.personalizada.rotulo}</option>}
            {tela.formacoes.map((g) => (
              <optgroup key={g.nome} label={g.nome}>
                {g.itens.map((f) => (
                  <option key={f.id} value={f.id}>
                    {rotuloOpcao(f.rotulo, f.contagem, f.sem_laterais)}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
          <button
            type="button"
            ref={botaoEditar}
            className="bt-fantasma"
            aria-pressed={editando}
            title={porque([[ocupado && !editando, AGUARDE]])}
            disabled={ocupado && !editando}
            onClick={() => (editando ? sairDoEditor() : setEditando(true))}
          >
            {editando ? 'Fechar editor' : 'Editar formacao'}
          </button>

          <button
            type="button"
            className={`bt-fantasma bt-abrir${taticaAberta ? ' aberto' : ''}`}
            aria-expanded={taticaAberta}
            aria-controls="escalacao-tatica"
            onClick={abrirTatica}
          >
            <span>
              Tatica: <strong>{tela.tatica}</strong>
              {!tela.plano.padrao && ' · plano ajustado'}
            </span>
            <IconeSeta tamanho={14} />
          </button>

          <span className="espaco" />
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[ocupado, AGUARDE]], 'Monta o melhor XI disponivel para a formacao atual')}
            disabled={ocupado}
            onClick={() => aoAgir({ tipo: 'montar' })}
          >
            Montar melhor time
          </button>
        </div>

        <div id="escalacao-tatica" className="comando-tatica" hidden={!taticaAberta}>
          <div className="tatica-cab">
            <span className="painel-titulo">Plano de jogo</span>
            <div className="plano-efeitos" aria-label="Efeito do plano de jogo">
              {tela.plano.efeitos.map((e) => (
                <span key={e.nome}>
                  {e.nome} <strong>{e.valor}</strong>
                </span>
              ))}
            </div>
            <button
              type="button"
              className="bt-fantasma bt-mini"
              title={porque([[ocupado, AGUARDE], [tela.plano.padrao, 'O plano ja esta neutro']])}
              disabled={ocupado || tela.plano.padrao}
              onClick={() => aoAgir({ tipo: 'plano-padrao' })}
            >
              Voltar ao padrao
            </button>
          </div>
          <div className="plano-grade" role="group" aria-label="Plano de jogo">
            <label className="plano-eixo">
              <span className="plano-nome">Mentalidade</span>
              <select
                className="seletor"
                value={tela.tatica}
                disabled={ocupado}
                onChange={(e) => aoAgir({ tipo: 'esquema', tatica: e.target.value })}
              >
                {tela.taticas.map((t) => (
                  <option key={t}>{t}</option>
                ))}
              </select>
              <span className="plano-desc">pesa no ataque e na defesa; nunca remonta o time</span>
            </label>
            {tela.plano.eixos.map((eixo) => {
              const atual = eixo.opcoes.find((o) => o.id === eixo.valor)
              return (
                <label className="plano-eixo" key={eixo.id}>
                  <span className="plano-nome">{eixo.nome}</span>
                  <select
                    className="seletor"
                    value={eixo.valor}
                    disabled={ocupado}
                    onChange={(e) => aoAgir({ tipo: 'plano', eixo: eixo.id, valor: e.target.value })}
                  >
                    {eixo.opcoes.map((o) => (
                      <option key={o.id} value={o.id}>
                        {o.id}
                      </option>
                    ))}
                  </select>
                  <span className="plano-desc">{atual?.desc}</span>
                </label>
              )
            })}
          </div>

          {/* instrucao pre-jogo: o jogo nao pausa, a regra decide no intervalo e aos 71' */}
          <div className="condicionais" role="group" aria-labelledby="condicionais-titulo">
            <div className="tatica-cab">
              <span className="painel-titulo" id="condicionais-titulo">
                Se o jogo apertar
              </span>
              <span className="tag-fraco">vale enquanto o placar pedir; virou, volta a mentalidade de antes</span>
            </div>
            {tela.condicionais.regras.map((r) => (
              <div className="condicional" key={r.condicao}>
                <span className="plano-nome">{r.rotulo}</span>
                <select
                  className="seletor"
                  aria-label={`${r.rotulo}: a partir de`}
                  value={r.minuto ?? ''}
                  disabled={ocupado}
                  onChange={(e) => {
                    const minuto = e.target.value ? Number(e.target.value) : null
                    const tatica = r.tatica ?? (r.condicao === 'perdendo' ? 'Ofensivo' : 'Contra-ataque')
                    aoAgir({ tipo: 'condicional', condicao: r.condicao, minuto, tatica: minuto ? tatica : null })
                  }}
                >
                  <option value="">sem instrucao</option>
                  {tela.condicionais.minutos.map((m) => (
                    <option key={m} value={m}>
                      a partir dos {m}'
                    </option>
                  ))}
                </select>
                <select
                  className="seletor"
                  aria-label={`${r.rotulo}: mentalidade`}
                  value={r.tatica ?? ''}
                  title={porque([[r.minuto === null, 'Escolha antes a partir de quando']])}
                  disabled={ocupado || r.minuto === null}
                  onChange={(e) =>
                    aoAgir({ tipo: 'condicional', condicao: r.condicao, minuto: r.minuto, tatica: e.target.value })
                  }
                >
                  {r.minuto === null && <option value="">mentalidade</option>}
                  {tela.taticas.map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </div>
            ))}
            <label className="avanco-parada filtro-marca">
              <input
                type="checkbox"
                checked={tela.intervalo_interativo}
                disabled={ocupado}
                onChange={(e) => aoAgir({ tipo: 'intervalo', ligado: e.target.checked })}
              />
              Parar no intervalo dos meus jogos (liga, copas e estadual) para mexer no time
            </label>
          </div>
        </div>
      </section>

      {editando && (
        <section className="painel compacto" aria-label="Editar formacao">
          <EditorFormacao
            clube={tela.cabecalho.clube}
            inicial={tela.contagem}
            limites={tela.limites}
            ocupado={ocupado}
            aoSair={sairDoEditor}
            aoAplicar={(contagem) => {
              aoAgir({ tipo: 'esquema', contagem })
              sairDoEditor()
            }}
          />
        </section>
      )}

      {/* ------------------------------------------------------- quem joga */}
      <div className="esc-corpo" ref={corpoRef} hidden={editando}>
        <div className="esc-forca">
          <div className="metricas" role="group" aria-label="Forca do time">
            {tela.metricas.map((m) => (
              <div className="metrica" key={m.nome}>
                <div className={`valor ${m.estado ?? ''}`}>{m.valor}</div>
                <div className="nome">{m.nome}</div>
              </div>
            ))}
          </div>
          <p className="tag-fraco">{tela.subtitulo}</p>
        </div>

        <section className="painel esc-principal" aria-label="Campo">
          <div className="esc-cab">
            <h3 className="painel-titulo">Em campo · {tela.formacao_rotulo}</h3>
            {!pedeAtencao && (
              <span className="esc-pronto tag-ok" aria-live="polite">
                {iconeDeEstado('ok', 16)}
                <strong>{tela.prontidao.titulo}</strong>
                <span className="tag-fraco">{tela.prontidao.detalhe}</span>
              </span>
            )}
          </div>
          <CampoTime
            jogadores={tela.titulares}
            vagasAbertas={tela.vagas_abertas}
            clube={tela.cabecalho.clube}
            marcados={conjunto}
            novaVaga={novaVaga}
            aoMarcar={alternar}
            aoAbrir={abrirDeDuploClique}
          />
          {atencao.length > 0 && (
            <ul className="esc-atencao" aria-label="Titulares que pedem atencao">
              {atencao.map((j) => (
                <li key={j.id}>
                  <strong className={j.estado === 'critico' ? 'tag-critico' : 'tag-atencao'}>{j.nome}</strong>
                  <span>
                    {[j.improvisado ? `${j.pos} jogando de ${j.vaga}` : j.vaga, j.obs, j.cond < LIMITE_CANSADO ? `fisico ${j.cond}` : '']
                      .filter(Boolean)
                      .join(' · ')}
                  </span>
                  {novaVaga.has(j.id) && <span className="selo-nova-vaga">nova vaga</span>}
                </li>
              ))}
            </ul>
          )}
          <div className="legenda-campo">
            <span className="txt-atencao">
              <i className="ponto" /> fisico abaixo de {LIMITE_CANSADO}
            </span>
            <span className="txt-critico">
              <i className="ponto" /> improviso grave ou desgaste
            </span>
            <span className="txt-acao">
              <i className="ponto cheio" /> marcado para a troca
            </span>
          </div>
        </section>

        <aside className="painel esc-lado" aria-label="Reservas">
          <Reservas
            banco={tela.banco}
            clube={tela.cabecalho.clube}
            marcados={conjunto}
            aoMarcar={alternar}
            aoAbrir={aoAbrirFicha}
            aoDuploClique={abrirDeDuploClique}
          />
          {tela.capitao.opcoes.length > 0 && (
            <div className="esc-capitao">
              <label className="campo-rotulo">
                Capitao
                <select
                  className="seletor"
                  value={tela.capitao.id ?? ''}
                  disabled={ocupado}
                  onChange={(e) => aoAgir({ tipo: 'capitao', id: Number(e.target.value) })}
                >
                  {tela.capitao.opcoes.map((o) => (
                    <option key={o.id} value={o.id}>
                      {o.nome} ({o.pos}){o.titular ? '' : ', reserva'}
                    </option>
                  ))}
                </select>
              </label>
              <span className="tag-fraco">a bracadeira segura um ponto de moral na derrota</span>
            </div>
          )}
        </aside>

        {/* a barra da troca fica presa: a lista do banco e longa e o botao nao
            pode sumir da vista depois de marcar alguem la no fim */}
        <div className={`painel barra-acoes barra-fixa${validos.length > 0 ? ' com-marca' : ''}`} hidden={editando}>
          <span className="resumo" aria-live="polite" title={troca.resumo}>
            {troca.resumo}
          </span>
          {validos.length === 1 && (
            <button type="button" className="bt-fantasma" onClick={() => aoAbrirFicha(validos[0])}>
              Ver ficha
            </button>
          )}
          <button
            type="button"
            className="bt-fantasma bt-limpar"
            title={porque([[validos.length === 0, 'Nada marcado para limpar']])}
            disabled={validos.length === 0}
            onClick={() => setMarcados([])}
          >
            Limpar
          </button>
          <button
            type="button"
            className="bt-acao bt-media"
            title={porque([[!troca.acao, 'Marque dois jogadores para trocar'], [ocupado, AGUARDE]])}
            disabled={!troca.acao || ocupado}
            onClick={trocar}
          >
            Trocar
          </button>
        </div>
      </div>
    </div>
  )
}

type Ordem = 'motor' | 'pos' | 'ovr' | 'fis'
const ORDENS: { id: Ordem; rotulo: string }[] = [
  { id: 'motor', rotulo: 'Padrao' },
  { id: 'pos', rotulo: 'Posicao' },
  { id: 'ovr', rotulo: 'Overall' },
  { id: 'fis', rotulo: 'Fisico' },
]
const FILA_POS = ['GOL', 'ZAG', 'LAT', 'VOL', 'MEI', 'ATA']

function ordenar(banco: JogadorBanco[], ordem: Ordem) {
  const lista = [...banco]
  const fila = (j: JogadorBanco) => FILA_POS.indexOf(j.pos.split('/')[0].trim().toUpperCase())
  if (ordem === 'pos') lista.sort((a, b) => fila(a) - fila(b) || b.ovr - a.ovr)
  if (ordem === 'ovr') lista.sort((a, b) => b.ovr - a.ovr)
  if (ordem === 'fis') lista.sort((a, b) => a.cond - b.cond)
  return lista
}

interface PropsReservas {
  banco: JogadorBanco[]
  clube: string
  marcados: Set<number>
  aoMarcar: (id: number) => void
  aoAbrir: (id: number) => void
  /** duplo clique na linha: abre a ficha sem deixar a linha marcada */
  aoDuploClique: (id: number) => void
}

/** Banco e reservas em linhas compactas: clicar marca para a troca, "Ficha" abre. */
function Reservas({ banco, clube, marcados, aoMarcar, aoAbrir, aoDuploClique }: PropsReservas) {
  const [ordem, setOrdem] = useState<Ordem>('motor')
  const lista = ordenar(banco, ordem)
  return (
    <>
      <div className="esc-res-cab">
        <h3 className="painel-titulo">Reservas</h3>
        <span className="tag-fraco">{banco.length}</span>
        <span className="espaco" />
        <div className="alavanca" role="group" aria-label="Ordenar reservas">
          {ORDENS.map((o) => (
            <button
              key={o.id}
              type="button"
              className={ordem === o.id ? 'ativo' : ''}
              aria-pressed={ordem === o.id}
              onClick={() => setOrdem(o.id)}
            >
              {o.rotulo}
            </button>
          ))}
        </div>
      </div>
      {lista.length === 0 && <p className="tag-fraco esc-vazio">Sem reservas no elenco.</p>}
      <ul className="esc-res">
        {lista.map((j) => {
          const marcado = marcados.has(j.id)
          const classe = ['esc-res-linha', marcado ? 'escolhido' : '', j.disponivel ? '' : 'indisponivel']
          return (
            <li key={j.id} className={classe.filter(Boolean).join(' ')}>
              <button
                type="button"
                className="esc-res-marca"
                aria-pressed={marcado}
                aria-label={`${j.nome}, reserva, ${j.pos}, overall ${j.ovr}, fisico ${j.cond}${j.situacao ? `, ${j.situacao}` : ''}`}
                title="Clique marca para trocar; duplo clique abre a ficha"
                onClick={(e) => e.detail < 2 && aoMarcar(j.id)}
                onDoubleClick={() => aoDuploClique(j.id)}
              >
                <Avatar nome={j.nome} clube={clube} tamanho={28} />
                {seloPos(j.pos)}
                <span className="esc-res-nome">
                  {j.nome}
                  {j.capitao && seloCapitao()}
                  {j.situacao && <small>{j.situacao}</small>}
                </span>
                {seloOvr(j.ovr)}
                {barraFisico(j.cond, LIMITE_CANSADO)}
              </button>
              <button type="button" className="esc-res-ficha" aria-label={`Abrir a ficha de ${j.nome}`} onClick={() => aoAbrir(j.id)}>
                Ficha
              </button>
            </li>
          )
        })}
      </ul>
    </>
  )
}
