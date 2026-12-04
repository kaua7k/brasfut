// Unico ponto que fala com o Python: por HTTP com o server.py ou, no modo
// navegador (build do GitHub Pages), por mensagem com o worker do motor.
//
// Nenhum componente chama fetch: se a API mudar de forma, muda aqui e so aqui.
// Erro do servidor vira ErroDaApi com a mensagem que o Python escreveu - a
// tela mostra essa frase em vez de um "algo deu errado" que nao ajuda ninguem.

import type {
  Ajuda,
  ArquivoSave,
  RespostaImportar,
  BoasVindas,
  ResumoTemporada,
  TelaCarreira,
  TelaClube,
  TelaEstatisticas,
  Config,
  OpcaoDificuldade,
  OpcoesCarreira,
  AbaMercado,
  Cabecalho,
  EventoCaos,
  OndaCaos,
  Reforco,
  TituloNovo,
  OpcaoAvanco,
  Paradas,
  Contagem,
  FiltrosMercado,
  LinhaCessao,
  LinhaPrecoVitrine,
  PreviaRenovacao,
  Mesa,
  Origem,
  PropostaMesa,
  TelaCompeticoes,
  TelaMercado,
  TipoMesa,
  DadosPainel,
  Pendencia,
  FichaJogador,
  PreviaEsquema,
  RespostaAcao,
  RespostaAvanco,
  RespostaEstado,
  SlotSave,
  DadosEscudo,
  TelaBase,
  TelaCalendario,
  TelaElenco,
  TelaEscalacao,
  TelaEstadio,
  TelaFinancas,
  TelaInfra,
  TelaNoticias,
  LinhaAposentado,
  TelaTabela,
  TelaTreino,
} from './tipos'
import { MODO_NAVEGADOR } from './modo'

export class ErroDaApi extends Error {
  status: number
  constructor(mensagem: string, status: number) {
    super(mensagem)
    this.name = 'ErroDaApi'
    this.status = status
  }
}

// O salvamento automatico do servidor falhou (disco cheio, pasta sem permissao,
// arquivo preso por outro programa)? Toda resposta traz o motivo em
// `save_falhou` enquanto durar; a tela escuta aqui e mantem o aviso ate o jogo
// voltar a gravar. Antes a falha era muda e o jogador so descobria ao reabrir.
let falhaAoSalvar: string | null = null
const ouvintesDoSave = new Set<(motivo: string | null) => void>()

export function ouvirFalhaAoSalvar(ouvinte: (motivo: string | null) => void): () => void {
  ouvintesDoSave.add(ouvinte)
  ouvinte(falhaAoSalvar)
  return () => {
    ouvintesDoSave.delete(ouvinte)
  }
}

function anotarSave(dados: unknown) {
  const motivo = (dados as { save_falhou?: string } | null)?.save_falhou ?? null
  if (motivo === falhaAoSalvar) return
  falhaAoSalvar = motivo
  ouvintesDoSave.forEach((f) => f(motivo))
}

async function pedir<T>(caminho: string, corpo?: unknown): Promise<T> {
  if (MODO_NAVEGADOR) return pedirNoNavegador<T>(caminho, corpo)
  let resposta: Response
  try {
    resposta = await fetch(caminho, {
      method: corpo === undefined ? 'GET' : 'POST',
      headers: corpo === undefined ? undefined : { 'Content-Type': 'application/json' },
      body: corpo === undefined ? undefined : JSON.stringify(corpo),
    })
  } catch {
    // servidor fechado no meio da partida: acontece se a janela do Python morreu
    throw new ErroDaApi('o servidor do jogo não respondeu. Ele ainda está aberto?', 0)
  }
  const dados = await resposta.json().catch(() => ({}))
  if (!resposta.ok) {
    throw new ErroDaApi(dados?.erro ?? `erro ${resposta.status}`, resposta.status)
  }
  anotarSave(dados)
  return dados as T
}

/** Modo navegador (GitHub Pages): o mesmo pedido vai ao motor no Web Worker. */
async function pedirNoNavegador<T>(caminho: string, corpo?: unknown): Promise<T> {
  const { pedirAoMotor } = await import('./motor/cliente')
  let r: { status: number; corpo: unknown }
  try {
    r = await pedirAoMotor(corpo === undefined ? 'GET' : 'POST', caminho, corpo)
  } catch (e) {
    throw new ErroDaApi(`o motor do jogo não respondeu: ${e instanceof Error ? e.message : e}`, 0)
  }
  const dados = (r.corpo ?? {}) as { erro?: string }
  if (r.status < 200 || r.status >= 300) throw new ErroDaApi(dados.erro ?? `erro ${r.status}`, r.status)
  anotarSave(dados)
  return dados as T
}

/** Ação que pode pedir confirmação antes de mexer no jogo. */
type Acao<T> = (ids: number[], confirmar?: boolean) => Promise<RespostaAcao<T>>

function acao<T>(caminho: string): Acao<T> {
  return (ids, confirmar = false) => pedir<RespostaAcao<T>>(caminho, { ids, confirmar })
}

export const api = {
  // ------------------------------------------------------------------ inicio
  estado: () => pedir<RespostaEstado>('/api/estado'),
  abrir: (slot: number) => pedir<RespostaEstado>('/api/abrir', { slot }),
  novo: (nome: string, opcoes: OpcoesCarreira, slot: number) =>
    pedir<RespostaEstado>('/api/novo', { nome, opcoes, slot }),
  apagarSlot: (slot: number) => pedir<{ slots: SlotSave[] }>('/api/slot/apagar', { slot }),
  menu: () => pedir<RespostaEstado>('/api/menu', {}),
  exportarSave: (slot?: number) => pedir<ArquivoSave>('/api/save/exportar', slot === undefined ? {} : { slot }),
  importarSave: (dados: string, opcoes: { slot?: number; confirmar?: boolean } = {}) =>
    pedir<RespostaImportar>('/api/save/importar', { dados, ...opcoes }),
  config: () => pedir<{ config: Config; dificuldades: OpcaoDificuldade[] }>('/api/config'),
  gravarConfig: (mudanca: Partial<Config>) =>
    pedir<{ config: Config; dificuldades: OpcaoDificuldade[] }>('/api/config', mudanca),
  escolherClube: (id: number) => pedir<RespostaEstado>('/api/clube', { id }),
  encerrarCarreira: () => pedir<RespostaEstado>('/api/clube', { encerrar: true }),
  resumo: () => pedir<{ resumo: ResumoTemporada }>('/api/resumo'),
  ajuda: () => pedir<{ ajuda: Ajuda; boas_vindas: BoasVindas | null }>('/api/ajuda'),

  // ------------------------------------------------------------------ painel
  painel: () => pedir<{ painel: DadosPainel }>('/api/painel'),
  avancar: (confirmar = false, intervalo = false) => pedir<RespostaAvanco>('/api/avancar', { confirmar, intervalo }),
  ateOJogo: () =>
    pedir<{ semanas: number; parou: string; recado: string; encerrada: boolean; painel: DadosPainel;
            cabecalho: Cabecalho; pendencia: Pendencia | null; plantao: EventoCaos[];
            ondas_caos?: OndaCaos[]; titulos?: TituloNovo[] }>('/api/avancar/ate-o-jogo', {}),
  segundoTempo: (tatica: string, trocas: [number, number][]) =>
    pedir<RespostaAvanco>('/api/partida/segundo-tempo', { tatica, trocas }),
  preferenciaIntervalo: (ligado: boolean) =>
    pedir<{ ligado: boolean; recado: string; tela: TelaEscalacao }>('/api/intervalo/preferencia', { ligado }),
  /** Um passo do avanco em ritmos: leve = sem o Painel inteiro de volta. */
  passoAvanco: (confirmar: boolean, paradas: Paradas, leve: boolean) =>
    pedir<RespostaAvanco>('/api/avancar', { confirmar, paradas, leve }),
  opcoesAvanco: () =>
    pedir<{ opcoes: OpcaoAvanco[]; paradas: Paradas; cabecalho: Cabecalho }>('/api/avanco/opcoes'),
  definirAuto: (ligada: boolean) =>
    pedir<{ mudou: boolean; painel: DadosPainel }>('/api/escalacao/auto', { ligada }),
  salvar: () => pedir<{ ok: boolean }>('/api/salvar', {}),

  // ------------------------------------------------------------------- telas
  elenco: () => pedir<{ tela: TelaElenco }>('/api/elenco'),
  base: () => pedir<{ tela: TelaBase }>('/api/base'),
  tabela: (alvo?: string) =>
    alvo === undefined
      ? pedir<{ tela: TelaTabela }>('/api/tabela')
      : pedir<{ tela: TelaTabela }>('/api/tabela', { alvo }),
  competicoes: (alvo?: string) =>
    alvo === undefined
      ? pedir<{ tela: TelaCompeticoes }>('/api/competicoes')
      : pedir<{ tela: TelaCompeticoes }>('/api/competicoes', { alvo }),
  financas: () => pedir<{ tela: TelaFinancas }>('/api/financas'),
  tomarCredito: (valor: number, meses: number) =>
    pedir<{ recado: string; tela: TelaFinancas }>('/api/credito', { acao: 'tomar', valor, meses }),
  quitarCredito: () => pedir<{ recado: string; tela: TelaFinancas }>('/api/credito', { acao: 'quitar' }),
  assinarPatrocinio: (espaco: string, indice: number) =>
    pedir<{ recado: string; tela: TelaFinancas }>('/api/patrocinio/assinar', { espaco, indice }),
  definirMensalidade: (valor: number) =>
    pedir<{ recado: string; tela: TelaFinancas }>('/api/financas/mensalidade', { valor }),
  definirBicho: (nivel: string) => pedir<{ recado: string; tela: TelaFinancas }>('/api/bicho', { nivel }),
  assinarEquilibradas: () =>
    pedir<{ recado: string; tela: TelaFinancas }>('/api/patrocinio/assinar-equilibradas', {}),
  infra: () => pedir<{ tela: TelaInfra }>('/api/infra'),
  noticias: () => pedir<{ tela: TelaNoticias }>('/api/noticias'),
  aposentados: (q: string) => pedir<{ aposentados: LinhaAposentado[] }>('/api/aposentados', { q }),
  calendario: () => pedir<{ tela: TelaCalendario }>('/api/calendario'),
  carreira: () => pedir<{ tela: TelaCarreira }>('/api/carreira'),
  clube: (id?: number) =>
    id === undefined
      ? pedir<{ tela: TelaClube }>('/api/clube/ficha')
      : pedir<{ tela: TelaClube }>('/api/clube/ficha', { id }),
  pedirDemissao: () => pedir<{ pendencia: Pendencia; cabecalho: Cabecalho }>('/api/carreira/demitir', {}),
  responderProposta: (id: number, aceitar: boolean) =>
    pedir<{ recado: string; painel: DadosPainel }>('/api/carreira/proposta', { id, aceitar }),
  ficha: (id: number) => pedir<{ ficha: FichaJogador }>('/api/ficha', { id }),
  estatisticas: (alvo?: string) =>
    alvo === undefined
      ? pedir<{ tela: TelaEstatisticas }>('/api/estatisticas')
      : pedir<{ tela: TelaEstatisticas }>('/api/estatisticas', { alvo }),
  escudos: () => pedir<{ escudos: DadosEscudo[] }>('/api/escudos'),
  observar: (id: number, observar: boolean) =>
    pedir<{ recado: string; ficha: FichaJogador }>('/api/observar', { id, observar }),
  capitao: (id: number) => pedir<{ recado: string; ficha: FichaJogador }>('/api/capitao', { id }),

  // ------------------------------------------------------------------- acoes
  tirarDaVitrine: acao<TelaElenco>('/api/elenco/tirar-vitrine'),
  rescindir: acao<TelaElenco>('/api/elenco/rescindir'),
  exercerOpcao: acao<TelaElenco>('/api/elenco/opcao'),
  chamarDeVolta: acao<TelaElenco>('/api/elenco/chamar'),
  subirDaBase: acao<TelaBase>('/api/base/subir'),
  liberarDaBase: acao<TelaBase>('/api/base/liberar'),
  peneira: (regiao: string | null, foco: string | null) =>
    pedir<RespostaAcao<TelaBase>>('/api/base/peneira', regiao ? { regiao, foco } : { desligar: true }),
  candidato: (cid: number, aceitar: boolean) =>
    pedir<RespostaAcao<TelaBase>>('/api/base/candidato', { cid, aceitar }),
  investir: (id: string, confirmar = false) =>
    pedir<RespostaAcao<TelaInfra>>('/api/infra/investir', { id, confirmar }),

  // --------------------------------------------------------------- escalacao
  escalacao: () => pedir<{ tela: TelaEscalacao }>('/api/escalacao'),
  definirAutoNaEscalacao: (ligada: boolean) =>
    pedir<{ mudou: boolean; tela: TelaEscalacao }>('/api/escalacao/auto', {
      ligada,
      tela: 'escalacao',
    }),
  mudarEsquema: (esquema: { formacao?: string; tatica?: string; contagem?: Contagem }) =>
    pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/esquema', esquema),
  previaEsquema: (contagem: Contagem) =>
    pedir<{ previa: PreviaEsquema }>('/api/escalacao/previa', { contagem }),
  desfazerEsquema: () => pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/desfazer', {}),
  montarMelhor: () => pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/montar', {}),
  capitaoNaEscalacao: (id: number) => pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/capitao', { id }),
  trocarTitular: (titular: number, reserva: number) =>
    pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/trocar', { titular, reserva }),
  inverterTitulares: (a: number, b: number) =>
    pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/inverter', { a, b }),
  mudarPlano: (eixo: string, valor: string) =>
    pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/plano', { eixo, valor }),
  planoPadrao: () => pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/plano', { padrao: true }),
  mudarCondicional: (condicao: string, minuto: number | null, tatica: string | null) =>
    pedir<RespostaAcao<TelaEscalacao>>('/api/escalacao/condicional', { condicao, minuto, tatica }),

  // ------------------------------------------------------------------ treino
  treino: () => pedir<{ tela: TelaTreino }>('/api/treino'),
  escolherRegime: (nome: string) =>
    pedir<RespostaAcao<TelaTreino>>('/api/treino/regime', { nome }),
  alternarFoco: (ids: number[]) => pedir<RespostaAcao<TelaTreino>>('/api/treino/foco', { ids }),
  alternarFocoNaBase: (ids: number[]) =>
    pedir<RespostaAcao<TelaBase>>('/api/treino/foco', { ids, tela: 'base' }),
  limparFoco: () => pedir<RespostaAcao<TelaTreino>>('/api/treino/limpar', {}),

  // ----------------------------------------------------------------- estadio
  estadio: () => pedir<{ tela: TelaEstadio }>('/api/estadio'),
  mudarPreco: (preco: number) => pedir<RespostaAcao<TelaEstadio>>('/api/estadio/preco', { preco }),
  contratarObra: (lugares: number, confirmar = false) =>
    pedir<RespostaAcao<TelaEstadio>>('/api/estadio/obra', { lugares, confirmar }),

  // ----------------------------------------------------------------- mercado
  mercado: (aba: AbaMercado = 'compra', filtros?: Partial<FiltrosMercado>) =>
    pedir<{ tela: TelaMercado }>('/api/mercado', { aba, filtros }),
  lerMesa: (tipo: TipoMesa, id: number, proposta?: PropostaMesa) =>
    pedir<{ mesa: Mesa }>('/api/mercado/mesa', { tipo, id, proposta }),
  propor: (tipo: TipoMesa, id: number, proposta: PropostaMesa) =>
    pedir<{ fechou: boolean; recado: string | null; mesa: Mesa; reforco?: Reforco }>('/api/mercado/propor', {
      tipo,
      id,
      proposta,
    }),
  linhasRenovacao: (ids: number[], anos: number) =>
    pedir<PreviaRenovacao>('/api/mercado/renovar-lote/linhas', { ids, anos }),
  renovarLote: (ids: number[], anos: number) =>
    pedir<{ recado: string; feitos: string[] }>('/api/mercado/renovar-lote', { ids, anos }),
  linhasVitrine: (ids: number[]) =>
    pedir<{ linhas: LinhaPrecoVitrine[] }>('/api/mercado/vitrine/linhas', { ids }),
  sugerirPrecos: (ids: number[], pct: number) =>
    pedir<{ precos: { id: number; preco: number }[] }>('/api/mercado/vitrine/sugerir', { ids, pct }),
  // estas respondem com a tela de quem pediu: Elenco ou Mercado
  porAVenda: (precos: { id: number; preco: number }[], origem: Origem) =>
    pedir<RespostaAcao<unknown>>('/api/mercado/vitrine/por', { precos, ...origem }),
  tirarDaVitrineMercado: (ids: number[], origem: Origem) =>
    pedir<RespostaAcao<unknown>>('/api/mercado/vitrine/tirar', { ids, ...origem }),
  ofertasCessao: (ids: number[]) =>
    pedir<{ linhas: LinhaCessao[] }>('/api/mercado/ceder/ofertas', { ids }),
  ceder: (itens: { id: number; clube_id: number }[], origem: Origem, confirmar = false) =>
    pedir<RespostaAcao<unknown>>('/api/mercado/ceder', { itens, confirmar, ...origem }),
  aceitarPropostas: (itens: { id: number; clube_id: number }[], confirmar = false) =>
    pedir<RespostaAcao<TelaMercado>>('/api/mercado/propostas/aceitar', { itens, confirmar }),
  recusarPropostas: (itens: { id: number; clube_id: number }[]) =>
    pedir<RespostaAcao<TelaMercado>>('/api/mercado/propostas/recusar', { itens }),
  contraproposta: (id: number, clube_id: number, valor: number) =>
    pedir<RespostaAcao<TelaMercado> & { desfecho: string }>('/api/mercado/propostas/contra', {
      id,
      clube_id,
      valor,
    }),
  cancelarAgendadas: (indices: number[], origem: Origem, confirmar = false) =>
    pedir<RespostaAcao<unknown>>('/api/mercado/agendadas/cancelar', { indices, confirmar, ...origem }),
}
