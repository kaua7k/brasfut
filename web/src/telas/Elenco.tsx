// O elenco profissional, com as acoes em lote.
//
// A tela guarda so o que esta marcado; quem busca e quem manda agir e o App.
// Por a venda, ceder e renovar abrem os dialogos do Mercado (vitrine em lote,
// cessao e a mesa de renovacao); o resto e acao direta com confirmacao.

import { porque, AGUARDE, MARQUE } from '../motivo'
import { useEffect, useMemo, useState } from 'react'
import { barraFisico, seloCapitao, seloOvr, seloPos } from '../componentes/Celulas'
import { CabecalhoTela } from '../componentes/CabecalhoTela'
import { alternarMarca, Grade, type Coluna } from '../componentes/Grade'
import { dinheiro, plural } from '../formato'
import { Avatar } from '../componentes/Avatar'
import { LegendaCores } from '../componentes/LegendaCores'
import { PainelJogador } from '../componentes/PainelJogador'
import { useTelaLarga } from '../estreita'
import type { Cedido, JogadorElenco, TelaElenco } from '../tipos'

export type AcaoElenco = 'tirar' | 'rescindir' | 'opcao' | 'chamar' | 'vender' | 'ceder' | 'renovar'

interface Props {
  tela: TelaElenco
  ocupado: boolean
  aoAbrirFicha: (id: number) => void
  aoAgir: (acao: AcaoElenco, ids: number[]) => void
}

/** Os setores do filtro: a posicao principal ("ZAG/LAT" conta como ZAG). */
const SETORES: { id: string; nome: string; pos: string[] }[] = [
  { id: 'todos', nome: 'Todos', pos: [] },
  { id: 'gol', nome: 'Goleiros', pos: ['GOL'] },
  { id: 'def', nome: 'Defesa', pos: ['ZAG', 'LAT'] },
  { id: 'mei', nome: 'Meio', pos: ['VOL', 'MEI'] },
  { id: 'ata', nome: 'Ataque', pos: ['ATA'] },
]

function noSetor(j: JogadorElenco, pos: string[]) {
  return pos.length === 0 || pos.includes(j.pos.split('/')[0].trim().toUpperCase())
}

/** Sem acento e sem caixa, para a busca por nome achar "Joao" em "João". */
function limpo(t: string) {
  return t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase()
}

/** Jogo e Mercado numa coluna so: o que tira o jogador do proximo jogo e o que o
 *  mercado ve dele, cada um num selo. Vazia na maioria das linhas, entao a coluna
 *  so existe quando alguem tem o que dizer. */
function situacao(j: JogadorElenco) {
  if (!j.jogo && !j.mercado && !j.pendura) return null
  return (
    <span className="selos-situacao">
      {j.pendura && <span className="selo atencao" title="Avisou: pendura as chuteiras ao fim da temporada">pendura</span>}
      {j.jogo && <span className={`selo ${j.jogo.startsWith('pendurado') ? 'atencao' : 'critico'}`}>{j.jogo}</span>}
      {j.mercado && <span className="selo neutro">{j.mercado}</span>}
    </span>
  )
}

function colunasDoElenco(clube: string): Coluna<JogadorElenco>[] {
  return [
  { chave: 'pos', rotulo: 'Pos', largura: '46px', classe: 'centro', render: (j) => seloPos(j.pos) },
  {
    chave: 'nome',
    rotulo: 'Jogador',
    largura: 'minmax(140px, 1.6fr)',
    classe: 'corta',
    render: (j) => (
      <>
        <Avatar nome={j.nome} clube={clube} tamanho={24} />
        <span className={`tag-${j.tag}`}>{j.nome}</span>
        {j.capitao && seloCapitao()}
      </>
    ),
  },
  { chave: 'idade', secundaria: true, rotulo: 'Idade', largura: '52px', classe: 'num', render: (j) => j.idade },
  { chave: 'ovr', rotulo: 'Ovr', largura: '44px', classe: 'num', render: (j) => seloOvr(j.ovr) },
  { chave: 'pot', secundaria: true, rotulo: 'Pot', largura: '62px', classe: 'centro', render: (j) => <span className="preco-fraco">{j.teto}</span> },
  {
    chave: 'fis',
    rotulo: 'Físico',
    largura: '72px',
    classe: 'num',
    render: (j) => barraFisico(j.cond),
  },
  { chave: 'sal', secundaria: true, rotulo: 'Salário', largura: '92px', classe: 'num', render: (j) => j.salario, ordem: (j) => j.salario_num },
  { chave: 'val', secundaria: true, rotulo: 'Valor', largura: '92px', classe: 'num', render: (j) => j.valor, ordem: (j) => j.valor_num },
  {
    chave: 'ct',
    secundaria: true,
    rotulo: 'Contrato',
    largura: '84px',
    classe: 'centro',
    // o ! avisa o ultimo ano: sem renovar ele sai de graça
    render: (j) => (
      <span className={j.ultimo_ano ? 'chip-ultimo-ano' : undefined}>
        {plural(j.contrato, 'ano')}{j.ultimo_ano ? ' !' : ''}
      </span>
    ),
  },
  {
    chave: 'situacao',
    secundaria: true,
    rotulo: 'Situacao',
    largura: 'minmax(120px, 1fr)',
    classe: 'corta',
    ordem: (j) => (j.jogo || j.mercado ? `${j.jogo} ${j.mercado}`.trim() : null),
    render: situacao,
  },
  ]
}

const COLUNAS_CEDIDOS: Coluna<Cedido>[] = [
  {
    chave: 'nome',
    rotulo: 'Jogador',
    largura: 'minmax(130px, 1.4fr)',
    classe: 'corta',
    render: (j) => <span className={`tag-${j.tag}`}>{j.nome}</span>,
  },
  { chave: 'pos', rotulo: 'Pos', largura: '46px', classe: 'centro', render: (j) => seloPos(j.pos) },
  { chave: 'ovr', rotulo: 'Ovr', largura: '44px', classe: 'num', render: (j) => seloOvr(j.ovr) },
  { chave: 'clube', rotulo: 'Está no', largura: 'minmax(110px, 1.2fr)', classe: 'corta', render: (j) => j.clube },
  { chave: 'pct', rotulo: 'Eles pagam', largura: '86px', classe: 'centro', render: (j) => `${j.emp_pct}%` },
  { chave: 'custo', rotulo: 'Custa a você', largura: '96px', classe: 'num', render: (j) => j.custo },
  { chave: 'op', rotulo: 'Opção', largura: '92px', classe: 'num', render: (j) => j.opcao ?? '-' },
]

export function Elenco({ tela, ocupado, aoAbrirFicha, aoAgir }: Props) {
  const [marcados, setMarcados] = useState<Set<number>>(new Set())
  const [marcadosCedidos, setMarcadosCedidos] = useState<Set<number>>(new Set())

  // a tela voltou do servidor (vendeu, rescindiu, cedeu): marcacao antiga
  // apontaria para quem ja saiu do elenco
  useEffect(() => {
    setMarcados(new Set())
    setMarcadosCedidos(new Set())
  }, [tela])

  // filtros: setor e nome. A lista (e o "marcar todos") so enxerga o que passa
  const [setor, setSetor] = useState('todos')
  const [busca, setBusca] = useState('')
  const [foco, setFoco] = useState<number | null>(null)
  const conta = useMemo(
    () => Object.fromEntries(SETORES.map((x) => [x.id, tela.jogadores.filter((j) => noSetor(j, x.pos)).length])),
    [tela.jogadores],
  )
  const visiveis = useMemo(() => {
    const pos = SETORES.find((x) => x.id === setor)?.pos ?? []
    const nome = limpo(busca.trim())
    return tela.jogadores.filter((j) => noSetor(j, pos) && (!nome || limpo(j.nome).includes(nome)))
  }, [tela.jogadores, setor, busca])
  // o foco cai no primeiro da lista quando o escolhido saiu do filtro
  const focoId = visiveis.some((j) => j.id === foco) ? foco : (visiveis[0]?.id ?? null)
  const jogadorFoco = tela.jogadores.find((j) => j.id === focoId)

  // o que sai do filtro (setor ou busca) sai da marcacao: Renovar, Vender e Rescindir
  // so agem no que a lista mostra, nunca num jogador escondido
  const idsVisiveis = useMemo(() => new Set(visiveis.map((j) => j.id)), [visiveis])
  const marcadosAgora = useMemo(() => new Set([...marcados].filter((id) => idsVisiveis.has(id))), [marcados, idsVisiveis])
  useEffect(() => {
    if (marcadosAgora.size !== marcados.size) setMarcados(marcadosAgora)
  }, [marcadosAgora, marcados])

  // contar o que esta marcado: acao em lote sem isso e um tiro no escuro
  const resumo = useMemo(() => {
    const js = tela.jogadores.filter((j) => marcadosAgora.has(j.id))
    if (js.length === 0) return 'nenhum jogador marcado'
    const folha = js.reduce((s, j) => s + j.salario_num, 0)
    const valor = js.reduce((s, j) => s + j.valor_num, 0)
    return `${plural(js.length, 'marcado')} · folha ${dinheiro(folha)} por mês · valor somado ${dinheiro(valor)}`
  }, [tela.jogadores, marcadosAgora])

  // Jogo e Mercado so falam quando ha o que dizer (lesao, selecao, suspensao,
  // a venda): sem nenhuma linha com texto a coluna sai, em vez de uma faixa vazia
  const larga = useTelaLarga()
  const colunas = useMemo(
    () =>
      colunasDoElenco(tela.cabecalho.clube).filter((c) => {
        if (c.chave === 'situacao') return tela.jogadores.some((j) => j.jogo || j.mercado || j.pendura)
        // com o painel ao lado a lista perde largura: idade e valor ficam na carta
        if (larga && (c.chave === 'idade' || c.chave === 'val')) return false
        return true
      }),
    [tela.jogadores, tela.cabecalho.clube, larga],
  )

  const ids = [...marcadosAgora]
  const nenhum = ids.length === 0
  // emprestado aqui nao conta: o contrato dele e com o dono
  const acabando = visiveis.filter((j) => j.contrato <= 1 && !j.emprestado_aqui).map((j) => j.id)

  return (
    <div className="tela">
      <CabecalhoTela titulo={tela.titulo} sub={tela.subtitulo} metricas={tela.metricas} />

      <div className={`lista-corpo${larga ? ' com-lateral' : ''}`}>
      <div className="lista-corpo">
      <div className="barra-filtros">
        <div className="chips-filtro" role="group" aria-label="Setor">
          {SETORES.map((x) => (
            <button
              key={x.id}
              type="button"
              className={`chip-filtro${setor === x.id ? ' ativo' : ''}`}
              aria-pressed={setor === x.id}
              onClick={() => setSetor(x.id)}
            >
              {x.nome}
              <span className="chip-conta">{conta[x.id]}</span>
            </button>
          ))}
        </div>
        <label className="busca-lista">
          <span className="so-leitor">Buscar jogador pelo nome</span>
          <input
            className="seletor"
            type="search"
            placeholder="Buscar pelo nome"
            value={busca}
            onChange={(e) => setBusca(e.target.value)}
          />
        </label>
      </div>

      <section className="painel painel-lista">
        <Grade
          colunas={colunas}
          itens={visiveis}
          idDe={(j) => j.id}
          classeDe={(j) => (j.estado === 'critico' ? 'linha-critica' : '')}
          marcados={marcadosAgora}
          aoMarcar={(id) => setMarcados((s) => alternarMarca(s, id))}
          aoMarcarTodos={(ids) => setMarcados(new Set(ids))}
          aoAbrir={(j) => aoAbrirFicha(j.id)}
          destaqueId={focoId}
          aoSelecionar={(j) => setFoco(j.id)}
          nomeDe={(j) => j.nome}
          memoria="elenco"
          vazio={tela.jogadores.length === 0 ? 'Elenco vazio. Contrate no Mercado.' : 'Ninguém com esse filtro.'}
        />
        <LegendaCores critico="machucado ou suspenso" />

        <div className="barra-acoes barra-presa" data-vazia={nenhum || undefined}>
          <span className="resumo">{resumo}</span>

          <button
            type="button"
            className="bt-fantasma"
            title={porque([[acabando.length === 0, 'Ninguém no último ano de contrato']], 'Marca quem está no último ano de contrato (ou já venceu) e não é emprestado')}
            disabled={acabando.length === 0}
            onClick={() => setMarcados(new Set(acabando))}
          >
            Contrato acabando ({acabando.length})
          </button>

          {/* com o painel ao lado, a ficha completa fica nele */}
          {!larga && (
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE]])}
            disabled={nenhum}
            onClick={() => aoAbrirFicha(ids[0])}
          >
            Ver ficha
          </button>
          )}
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]])}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('vender', ids)}
          >
            Por a venda
          </button>
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]])}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('tirar', ids)}
          >
            Tirar da vitrine
          </button>
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]])}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('ceder', ids)}
          >
            Ceder empréstimo
          </button>
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]], 'Um marcado abre a mesa para negociar; vários renovam em lote, com um prazo para todos')}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('renovar', ids)}
          >
            Renovar
          </button>
          <button
            type="button"
            className="bt-fantasma"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]])}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('opcao', ids)}
          >
            Comprar em definitivo
          </button>
          <button
            type="button"
            className="bt-fantasma bt-perigo"
            title={porque([[nenhum, MARQUE], [ocupado, AGUARDE]])}
            disabled={nenhum || ocupado}
            onClick={() => aoAgir('rescindir', ids)}
          >
            Rescindir
          </button>
        </div>

        {!tela.mercado_aberto && (
          <div className="barra-acoes colada">
            <span className="aviso">
              Janela fechada: dá para renovar e rescindir, não para vender ou emprestar.
            </span>
          </div>
        )}
      </section>
      </div>

      {larga && (
        <PainelJogador
          id={focoId}
          versao={tela}
          vazio="Escolha um jogador na lista."
          aoAbrirFicha={aoAbrirFicha}
          dados={
            jogadorFoco
              ? [
                  ['Contrato', plural(jogadorFoco.contrato, 'ano') + (jogadorFoco.ultimo_ano ? ' !' : '')],
                  ['Salario', jogadorFoco.salario],
                  ['Valor', jogadorFoco.valor],
                  ...(jogadorFoco.jogo ? ([['Jogo', jogadorFoco.jogo]] as [string, string][]) : []),
                  ...(jogadorFoco.mercado ? ([['Mercado', jogadorFoco.mercado]] as [string, string][]) : []),
                ]
              : []
          }
        />
      )}
      </div>

      {/* quem eu cedi sai do elenco e sem esta tabela simplesmente sumiria */}
      {tela.cedidos.length > 0 && (
        <>
          <div className="painel-titulo">Cedidos por empréstimo</div>
          <section className="painel painel-lista">
            <Grade
              colunas={COLUNAS_CEDIDOS}
              itens={tela.cedidos}
              idDe={(j) => j.id}
              marcados={marcadosCedidos}
              aoMarcar={(id) => setMarcadosCedidos((s) => alternarMarca(s, id))}
              aoMarcarTodos={(ids) => setMarcadosCedidos(new Set(ids))}
              memoria="cedidos"
              aoAbrir={(j) => aoAbrirFicha(j.id)}
              nomeDe={(j) => j.nome}
            />
            <div className="barra-acoes barra-presa">
              <span className="resumo">
                {tela.mercado_aberto
                  ? 'ele volta ao seu elenco e a folha inteira volta pra você'
                  : 'empréstimo só se interrompe com a janela aberta'}
              </span>
              <button
                type="button"
                className="bt-fantasma"
                title={porque([[marcadosCedidos.size === 0, 'Marque quem você quer de volta'], [ocupado, AGUARDE], [!tela.mercado_aberto, 'Só com a janela aberta']])}
                disabled={marcadosCedidos.size === 0 || ocupado || !tela.mercado_aberto}
                onClick={() => aoAgir('chamar', [...marcadosCedidos])}
              >
                Chamar de volta
              </button>
            </div>
          </section>
        </>
      )}
    </div>
  )
}
