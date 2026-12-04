// O Painel (a Central) responde uma pergunta so: posso avancar a semana agora?
//
// Em cima ficam os avisos (o veredito e o que pede resposta), depois o jogo
// da semana (Central.tsx: dia de jogo com o hero, ou o mosaico quando nao ha
// jogo) e, abaixo, a memoria: a ultima partida, o objetivo, as noticias e o
// resto do futebol.

import { useState } from 'react'
import { ResumoPartida } from '../componentes/Partida'
import { iconeDeEstado } from '../icones'
import { Chip } from '../componentes/Competicao'
import { DiaDeJogo, Mosaico } from './Central'
import '../estilo/central.css'
import type {
  AvisoAposentadoria,
  AvisoContratos,
  Confianca,
  DadosPainel,
  Manchete,
  Noticia,
  Objetivo,
  Prontidao,
  PropostaEmprego,
  Resultados,
} from '../tipos'

interface Props {
  dados: DadosPainel
  aoDefinirAuto: (ligada: boolean) => void
  mudandoAuto: boolean
  aoIr: (destino: string) => void
  /** renova esses jogadores (varios: renovacao em lote; um: a mesa) */
  aoRenovar: (ids: number[]) => void
  aoResponderProposta: (id: number, aceitar: boolean) => void
  /** "Jogar sem assistir" (como o Avancar) e "Jogar ao vivo" (como o Jogar do topo) */
  aoAvancar: () => void
  aoJogar: () => void
  ocupado: boolean
}

export function Painel({ dados, aoDefinirAuto, mudandoAuto, aoIr, aoRenovar, aoResponderProposta, aoAvancar, aoJogar, ocupado }: Props) {
  // o botao da faixa leva a outra tela; se ela ainda nao migrou, ele avisa
  const prontas = new Set(dados.cabecalho.menu.filter((m) => m.pronta).map((m) => m.id))
  const jogo = dados.jogos_semana[0] ?? null
  const a = { aoIr, aoAvancar, aoJogar, aoDefinirAuto, mudandoAuto, ocupado }
  // pronto (verde) vai na etiqueta do hero; o resto vira aviso em cima
  const prontoNoHero = jogo !== null && dados.prontidao.estado === 'ok'
  return (
    <div className="central">
      <div className="avisos">
        {!prontoNoHero && <FaixaProntidao prontidao={dados.prontidao} prontas={prontas} aoIr={aoIr} />}
        {dados.aposentadoria && <FaixaAposentadoria aviso={dados.aposentadoria} aoIr={aoIr} />}
        {dados.contratos && <FaixaContratos aviso={dados.contratos} aoRenovar={aoRenovar} />}
        {dados.propostas_jogadores && (
          <section className="painel faixa ok">
            <div className="faixa-icone">{iconeDeEstado('ok')}</div>
            <div className="encolhe">
              <div className="faixa-titulo">{dados.propostas_jogadores.texto}</div>
              <div className="faixa-detalhe">
                {dados.propostas_jogadores.itens
                  .map((p) => `${p.jogador} (${p.pos}): ${p.clube} oferece ${p.valor}`)
                  .join(' · ')}
                {dados.propostas_jogadores.total > dados.propostas_jogadores.itens.length &&
                  ` · e mais ${dados.propostas_jogadores.total - dados.propostas_jogadores.itens.length}`}
              </div>
            </div>
            <div className="espaco" />
            <button type="button" className="bt-fantasma" onClick={() => aoIr('mercado:vitrine')}>
              Ver propostas
            </button>
          </section>
        )}
        {dados.propostas_emprego.map((o) => (
          <FaixaProposta key={o.id} proposta={o} aoResponder={aoResponderProposta} />
        ))}
        {dados.patrocinio_vago && (
          <section className="painel faixa atencao">
            <div className="faixa-icone">{iconeDeEstado('atencao')}</div>
            <div className="encolhe">
              <div className="faixa-titulo">Patrocinio a escolher: {dados.patrocinio_vago.join(' e ')}</div>
              <div className="faixa-detalhe">
                Tres propostas por espaco. Sem escolha, a equilibrada assina quando a bola rolar.
              </div>
            </div>
            <div className="espaco" />
            <button type="button" className="bt-fantasma" onClick={() => aoIr('financas')}>
              Ver propostas
            </button>
          </section>
        )}
        {dados.selecao && (
          <section className="painel faixa atencao">
            <div className="faixa-icone">{iconeDeEstado('atencao')}</div>
            <div className="encolhe">
              <div className="faixa-titulo">{dados.selecao.titulo}</div>
              <div className="faixa-detalhe">{dados.selecao.detalhe}</div>
            </div>
            <div className="espaco" />
            <button type="button" className="bt-fantasma" onClick={() => aoIr('escalacao')}>
              Ver escalacao
            </button>
          </section>
        )}
      </div>

      {jogo ? <DiaDeJogo dados={dados} jogo={jogo} a={a} /> : <Mosaico dados={dados} a={a} />}

      <div className="central-baixo">
        <div className="coluna">
          {dados.resultados.partidas.length > 0 ? (
            <ResumoPartida partidas={dados.resultados.partidas} alerta={dados.resultados.alerta} />
          ) : (
            <FaixaResultados resultados={dados.resultados} />
          )}
          {jogo && <CardNoticias noticias={dados.noticias} />}
        </div>
        <div className="coluna">
          <CardObjetivo objetivo={dados.objetivo} />
          <CardMundo mundo={dados.mundo} aoIr={aoIr} />
        </div>
      </div>
    </div>
  )
}

// ------------------------------------------------------------------- veredito
function FaixaProntidao({
  prontidao,
  prontas,
  aoIr,
}: {
  prontidao: Prontidao
  prontas: Set<string>
  aoIr: (destino: string) => void
}) {
  const acao = prontidao.acao
  // 'resumo' nao e tela do menu: abre a janela do resumo do ano
  const migrou = acao ? prontas.has(acao.destino) || acao.destino === 'resumo' : false
  return (
    <section className={`painel faixa ${prontidao.estado}`}>
      <div className="faixa-icone">{iconeDeEstado(prontidao.estado)}</div>
      <div className="encolhe">
        <div className="faixa-titulo">{prontidao.titulo}</div>
        <div className="faixa-detalhe">{prontidao.detalhe}</div>
      </div>
      <div className="espaco" />
      {acao && (
        <button
          type="button"
          className="bt-fantasma"
          disabled={!migrou}
          title={migrou ? undefined : `${acao.label}: essa tela ainda nao migrou`}
          onClick={() => aoIr(acao.destino)}
        >
          {acao.label}
        </button>
      )}
    </section>
  )
}

// ------------------------------------------------------ aposentadoria do meu clube
function FaixaAposentadoria({ aviso, aoIr }: { aviso: AvisoAposentadoria; aoIr: (destino: string) => void }) {
  const nomes = aviso.jogadores
    .map((j) => `${j.nome} (${j.pos}, ${j.idade})${j.onde ? ` - ${j.onde}` : ''}`)
    .join(', ')
  return (
    <section className={`painel faixa ${aviso.estado}`}>
      <div className="faixa-icone">{iconeDeEstado(aviso.estado)}</div>
      <div className="encolhe">
        <div className="faixa-titulo">{aviso.texto}</div>
        <div className="faixa-detalhe">
          {nomes}
          {aviso.extras > 0 && ` e mais ${aviso.extras}`}
        </div>
      </div>
      <div className="espaco" />
      <button
        type="button"
        className="bt-fantasma"
        onClick={() => aoIr(aviso.tipo === 'pararam' ? 'noticias' : 'elenco')}
      >
        {aviso.tipo === 'pararam' ? 'Ver aposentados' : 'Ver elenco'}
      </button>
    </section>
  )
}

// ------------------------------------------------------ contratos acabando
function FaixaContratos({
  aviso,
  aoRenovar,
}: {
  aviso: AvisoContratos
  aoRenovar: (ids: number[]) => void
}) {
  const nomes = aviso.jogadores.map((j) => `${j.nome} (${j.pos}, ${j.ovr})`).join(', ')
  return (
    <section className={`painel faixa ${aviso.estado}`}>
      <div className="faixa-icone">{iconeDeEstado(aviso.estado)}</div>
      <div className="encolhe">
        <div className="faixa-titulo">{aviso.texto}</div>
        <div className="faixa-detalhe">
          {nomes}
          {aviso.extras > 0 && ` e mais ${aviso.extras}`}
        </div>
      </div>
      <div className="espaco" />
      <button type="button" className="bt-fantasma" onClick={() => aoRenovar(aviso.ids)}>
        Renovar {aviso.ids.length > 1 ? `os ${aviso.ids.length}` : ''}
      </button>
    </section>
  )
}

// ------------------------------------------------------ proposta de emprego
function FaixaProposta({
  proposta,
  aoResponder,
}: {
  proposta: PropostaEmprego
  aoResponder: (id: number, aceitar: boolean) => void
}) {
  // aceitar troca de clube na hora: pede um segundo clique, como no Mercado
  const [certeza, setCerteza] = useState(false)
  return (
    <section className="painel faixa atencao">
      <div className="faixa-icone">{iconeDeEstado('atencao')}</div>
      <div className="encolhe">
        <div className="faixa-titulo">
          O {proposta.clube} ({proposta.liga}, REP {proposta.reputacao}) quer voce como tecnico
        </div>
        <div className="faixa-detalhe">
          {certeza
            ? 'Aceitar deixa o clube atual agora, no meio da temporada. Confirma?'
            : proposta.semanas > 1
              ? `A proposta vale por mais ${proposta.semanas} semanas.`
              : 'A proposta vence ao avancar esta semana: responda antes.'}
        </div>
      </div>
      <div className="espaco" />
      {certeza ? (
        <>
          <button type="button" className="bt-fantasma" onClick={() => setCerteza(false)}>
            Cancelar
          </button>
          <button type="button" className="bt-acao" onClick={() => aoResponder(proposta.id, true)}>
            Confirmar
          </button>
        </>
      ) : (
        <>
          <button type="button" className="bt-fantasma" onClick={() => aoResponder(proposta.id, false)}>
            Recusar
          </button>
          <button type="button" className="bt-fantasma" onClick={() => setCerteza(true)}>
            Aceitar
          </button>
        </>
      )}
    </section>
  )
}

// ---------------------------------------------------- o placar e a memoria curta
function FaixaResultados({ resultados }: { resultados: Resultados }) {
  const { placares, forma, alerta } = resultados
  if (!placares.length && !forma.length && !alerta) return null
  return (
    <section className="painel">
      <div className="resultados">
        {placares.length > 0 ? (
          placares.map((p, i) => (
            <div className="placar" key={i}>
              <span className={`placar-numero ${p.estado}`}>
                {p.eu} x {p.ele}
              </span>
              <span>
                <span className="placar-comp"><Chip chave={p.competicao_chave} /></span>
                <span className="placar-adv">{p.adversario}</span>
                <br />
                <span className="placar-onde">{p.em_casa ? 'em casa' : 'fora'}</span>
              </span>
            </div>
          ))
        ) : (
          <span className="painel-titulo">sem jogo na ultima semana</span>
        )}

        <div className="espaco" />

        <div className="a-direita">
          {/* a contagem e a real (no comeco do ano sao menos de 5) e a seta diz
              o sentido: o mais antigo a esquerda, o ultimo jogo a direita */}
          <div className="painel-titulo mb-1">
            {forma.length === 1 ? 'Ultimo jogo' : `Ultimos ${forma.length || 5}`}
            {forma.length > 1 && <span className="tag-fraco"> · antigo → recente</span>}
          </div>
          <div className="forma" aria-label={forma.map((f) => f.descricao).join(', ')}>
            {forma.length === 0 && <span className="placar-onde">sem historico ainda</span>}
            {forma.map((f, i) => (
              <span className={`forma-badge ${f.letra}`} key={i} title={f.descricao}>
                {f.letra}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* o diagnostico so olha lesao, suspensao e improviso: um time saudavel
          perdendo todo domingo passaria como TIME PRONTO sem este aviso */}
      {alerta && (
        <div className={`alerta-fase ${alerta.estado}`}>
          {iconeDeEstado(alerta.estado, 16)}
          {alerta.texto}
        </div>
      )}
    </section>
  )
}

// ------------------------------------------------------------------- objetivo
function CardObjetivo({ objetivo }: { objetivo: Objetivo }) {
  return (
    <section className="painel enxuto">
      <div className="painel-titulo">Objetivo da temporada</div>
      <div className="txt-m seminegrito mt-1">{objetivo.texto}</div>

      <div className="objetivo-barra">
        <div className={`cheio ${objetivo.estado}`} style={{ width: `${objetivo.progresso}%` }} />
        <div className="marca" style={{ left: `${objetivo.marca}%` }} title={`meta: top ${objetivo.alvo}`} />
      </div>

      <div className="objetivo-meta">
        <span className={`objetivo-pos ${objetivo.estado}`}>
          {objetivo.comecou ? `${objetivo.pos}º de ${objetivo.total}` : 'nao comecou'}
        </span>
        <span className="diretoria">
          meta top {objetivo.alvo}
          {objetivo.folga !== null &&
            (objetivo.folga >= 0 ? ` · ${objetivo.folga} de folga` : ` · faltam ${-objetivo.folga}`)}
        </span>
      </div>
      <ConfiancaDiretoria c={objetivo.confianca} fala={objetivo.diretoria} />
    </section>
  )
}

function ConfiancaDiretoria({ c, fala }: { c: Confianca; fala: string }) {
  const seta = c.tendencia > 0 ? '▲' : c.tendencia < 0 ? '▼' : '='
  return (
    <div className="confianca">
      <div className="confianca-cab">
        <span className="painel-titulo">Confiança da diretoria</span>
        <span className={`confianca-valor ${c.estado}`}>{c.valor}</span>
        <span className={`confianca-tendencia ${c.tendencia > 0 ? 'ok' : c.tendencia < 0 ? 'critico' : ''}`}>
          {seta} {c.tendencia > 0 ? `+${c.tendencia}` : c.tendencia} em 4 semanas
        </span>
      </div>
      <div
        className="confianca-barra"
        role="meter"
        aria-label="Confiança da diretoria"
        aria-valuemin={0}
        aria-valuemax={100}
        aria-valuenow={c.valor}
      >
        <div className={`cheio ${c.estado}`} style={{ width: `${c.valor}%` }} />
        <div className="confianca-marca" style={{ left: `${c.limite_aviso}%` }} title={`aviso abaixo de ${c.limite_aviso}`} />
        <div
          className="confianca-marca critico"
          style={{ left: `${c.limite_demissao}%` }}
          title={`demissao abaixo de ${c.limite_demissao}, depois do aviso`}
        />
      </div>
      {c.causas.length > 0 && (
        <ul className="confianca-causas" aria-label="Por que mudou na ultima semana">
          {c.causas.map((x, i) => (
            <li key={i} className={`txt-${x.estado}`}>
              {x.texto}
            </li>
          ))}
        </ul>
      )}
      <div className={`diretoria${c.aviso ? ' txt-critico negrito' : ''}`}>Diretoria: {fala}</div>
    </div>
  )
}

// ------------------------------------------------------------------- noticias
function CardNoticias({ noticias }: { noticias: Noticia[] }) {
  return (
    <section
      className="painel em-lista estica"
    >
      <div className="painel-cab cab-lista">
        <span className="painel-titulo">Notícias do clube</span>
      </div>
      <div className="noticias">
        {noticias.length === 0 ? (
          <div className="vazio">Nada por aqui ainda. Avance a semana para comecar a historia.</div>
        ) : (
          noticias.map((n, i) => (
            <div className={`noticia ${n.estado}`} key={i}>
              <i className="bolinha" />
              <div>
                <div className="texto">{n.texto}</div>
                <div className="quando">
                  {n.competicao_chave && <Chip chave={n.competicao_chave} />}
                  {n.quando}
                </div>
              </div>
            </div>
          ))
        )}
      </div>
    </section>
  )
}

// ------------------------------------------------------------- pelo mundo
function CardMundo({ mundo, aoIr }: { mundo: Manchete[]; aoIr: (destino: string) => void }) {
  return (
    <section className="painel em-lista">
      <div className="painel-cab cab-lista">
        <span className="painel-titulo">Pelo mundo</span>
        <div className="espaco" />
        <button type="button" className="bt-link" onClick={() => aoIr('noticias')}>
          ver tudo
        </button>
      </div>
      <FeedMundo mundo={mundo} vazio="O futebol ainda nao comecou. Avance a semana." />
    </section>
  )
}

export function FeedMundo({ mundo, vazio }: { mundo: Manchete[]; vazio: string }) {
  if (mundo.length === 0) return <div className="vazio">{vazio}</div>
  return (
    <ul className="feed-mundo">
      {mundo.map((m, i) => (
        <li key={i} className={`manchete ${m.tipo}`}>
          <span className="manchete-rotulo">{m.rotulo}</span>
          <span className="manchete-texto">
            {m.texto}
            {m.competicao_chave && <Chip chave={m.competicao_chave} />}
          </span>
          <span className="quando">{m.quando}</span>
        </li>
      ))}
    </ul>
  )
}
