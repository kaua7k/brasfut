// O contrato com a API, escrito uma vez so.
//
// Estes tipos sao o espelho de api/dto.py. Quando uma tela nova for migrada,
// o DTO dela entra aqui junto - e o TypeScript passa a cobrar a tela inteira
// se o Python mudar um campo de nome.

export type Estado = 'ok' | 'atencao' | 'critico' | 'neutro'

export interface ItemMenu {
  id: string
  nome: string
  pronta: boolean
}

export interface ChipTopo {
  label: string
  valor: string
  estado?: Estado
}

/** A confianca da diretoria no topo: o numero, a tendencia de 4 semanas e a cor. */
export interface ConfiancaTopo {
  valor: number
  /** pontos ganhos (+) ou perdidos (-) nas ultimas 4 semanas */
  tendencia: number
  estado: Estado
  fala: string
  /** a diretoria ja deu o ultimato */
  aviso: boolean
}

export interface Cabecalho {
  clube: string
  divisao: string
  /** liga + quando: o que a tela larga mostra */
  subtitulo: string
  /** o nome da liga */
  liga: string
  /** onde o ano esta ("Temporada 2026 · semana 12 de 38"): o celular mostra so isto */
  quando: string
  fase: string
  acao: string
  chips: ChipTopo[]
  confianca: ConfiancaTopo
  menu: ItemMenu[]
  /** o jogo do meu clube nesta semana (liga ou estadual em andamento): o botao vira "Jogar" */
  jogo_semana?: { adversario: string | null; competicao: string; em_casa: boolean | null; jogos: number } | null
}

export interface Prontidao {
  estado: Estado
  titulo: string
  detalhe: string
  acao: { label: string; destino: string } | null
}

export interface Forca {
  meu: number
  dele: number | null
}

// ---------------------------------------------------------------------------
// Contrato do redesign FIFA 17 (api/dto.py, `competicao`): a chave estavel
// escolhe a pele da competicao; o formato diz se a tela mostra tabela, chave
// ou grupos. Detalhes em ARQUITETURA-WEB.md, secao "Contrato do redesign".
// ---------------------------------------------------------------------------
export type ChaveCompeticao =
  | 'serie-a' | 'serie-b' | 'serie-c' | 'serie-d'
  | `estadual:${string}`
  | 'copa-do-nordeste' | 'copa-verde' | 'regional'
  | 'copa-do-brasil' | 'libertadores' | 'sul-americana' | 'supercopa' | 'recopa'
  | 'copinha' | 'intercontinental' | 'mundial' | 'outra'

export type FormatoCompeticao = 'pontos' | 'mata-mata' | 'grupos'

/** Espalhado em todo jogo, tabela e chave que pertence a uma competicao. */
export interface DeCompeticao {
  competicao_chave: ChaveCompeticao
  competicao_formato: FormatoCompeticao
}

/** Noticia ligada a uma competicao pelo nome que o texto cita (null se nenhuma). */
export interface ComChaveOpcional {
  competicao_chave: ChaveCompeticao | null
}

/** Posicao do meu clube hoje e com vitoria, empate e derrota (placar minimo: 1x0, 0x0, 0x1). */
export interface EmJogo {
  vitoria: number
  empate: number
  derrota: number
  atual: number
  pontos: { atual: number; vitoria: number; empate: number; derrota: number }
  /** quantos de cima seguem (G4, acesso, mata-mata) e o que isso quer dizer */
  vagas: number
  vagas_rotulo: string | null
}

export interface GrupoDaSemana {
  nome: string | null
  vagas: number
  linhas: { pos: number; clube: string; p: number; j: number; sg: number; eu: boolean; zona: 'alta' | '' }[]
}

/** Um jogo do meu clube nesta semana (Painel `jogos_semana`), na ordem em que a semana joga. */
export interface JogoDaSemana extends DeCompeticao {
  /** nome da competicao como o motor escreve (sem acento) */
  competicao: string
  /** "Rodada 12 de 38", "Oitavas de final", "Grupo A, rodada 3 de 6" */
  fase: string | null
  /** mata-mata: fase_n de fase_total ("3a fase de 6") */
  fase_n: number | null
  fase_total: number | null
  mando: 'casa' | 'fora' | 'neutro'
  /** null so quando o confronto ainda nao existe (Intercontinental) */
  adversario_id: number | null
  adversario: string | null
  /** so no mata-mata (estadual inclusive); "unica" = jogo unico */
  perna: 'ida' | 'volta' | 'unica' | null
  /** [meus gols, gols dele] nas pernas ja jogadas; [0, 0] antes da ida; null no jogo unico */
  agregado: [number, number] | null
  /** clubes que ja esperam a proxima fase (os sorteios sao refeitos a cada fase: sem "ou") */
  espera: string[] | null
  /** passar de fase vale; na decisao (`final`) e o premio do titulo; null sem premio */
  premio_fase: number | null
  proxima_fase: { nome: string; semana: number } | null
  final: boolean
  /** liga e primeira fase do estadual */
  em_jogo: EmJogo | null
  /** fase de grupos (copa) e estadual com grupos: a tabela do meu grupo */
  grupo: GrupoDaSemana | null
  /** os ultimos 5 resultados do rival em qualquer competicao (mais antigo primeiro); [] sem jogo na temporada */
  forma_adversario: { letra: 'V' | 'E' | 'D'; descricao: string }[]
  /** derbi do motor (eng.eh_classico) */
  classico: boolean
  /** estadio do mandante; campo neutro: nome e capacidade null */
  estadio: { nome: string | null; capacidade: number | null; neutro: boolean }
  /** a semana tem pontos corridos E copa: vale poupar o time no campeonato */
  poupar: boolean
}

/** Titular do XI com fisico abaixo de 70 (Painel `cansados`), o mais cansado primeiro. */
export interface Cansado {
  id: number
  nome: string
  curto: string
  iniciais: string
  pos: string
  vaga: string
  cond: number
}

export interface Proximo {
  tipo: 'jogo' | 'copa' | 'folga' | 'pretemporada'
  adversario: string
  legenda: string
  em_casa: boolean | null
  forte?: boolean
  extras: number
  /** meu ataque x defesa do adversario (dele = defesa dele) */
  ataque: Forca
  /** minha defesa x ataque do adversario (dele = ataque dele) */
  defesa: Forca
  /** estilo do adversario (maquina) e a mentalidade com que ele deve vir */
  estilo?: { nome: string; desc: string; tatica: string }
}

export interface JogadorEmCampo {
  id: number
  nome: string
  curto: string
  iniciais: string
  pos: string
  vaga: string
  improvisado: boolean
  afinidade: number
  ovr: number
  cond: number
  estado: Estado
  obs: string
  x: number
  y: number
  numero: number
  capitao: boolean
}

export interface Escalacao {
  formacao: string
  tatica: string
  auto: boolean
  estado: Estado
  jogadores: JogadorEmCampo[]
  vagas_abertas: number
}

export interface Objetivo {
  texto: string
  pos: number | null
  total: number
  alvo: number
  comecou: boolean
  estado: Estado
  diretoria: string
  folga: number | null
  progresso: number
  marca: number
  confianca: Confianca
}

export interface Confianca {
  valor: number
  estado: Estado
  fala: string
  aviso: boolean
  /** soma das ultimas 4 semanas */
  tendencia: number
  limite_aviso: number
  limite_demissao: number
  causas: { texto: string; estado: Estado }[]
}

export interface LinhaTabela {
  pos: number
  clube: string
  j: number
  sg: number
  v: number
  pts: number
  eu: boolean
  zona: 'alta' | 'baixa' | ''
  /** a zona em palavras: "G4", "acesso", "rebaixamento", "vai ao mata-mata" */
  zona_texto?: string | null
}

export interface Tabela extends DeCompeticao {
  titulo: string
  vazio: string | null
  linhas: LinhaTabela[]
}

export interface Destaque {
  id: number
  nome: string
  iniciais: string
  pos: string
  ovr: number
  g: number
  a: number
  /** o que a carta FUT mostra */
  idade: number
  /** selecao, codigo de tres letras ("BRA") */
  pais: string
  /** leitura do olheiro ("74-80") */
  teto: string
  cond: number
}

export interface Placar extends DeCompeticao {
  eu: number
  ele: number
  em_casa: boolean
  adversario: string
  estado: Estado
}

export interface Resultados {
  placares: Placar[]
  forma: { letra: 'V' | 'E' | 'D'; descricao: string }[]
  alerta: { texto: string; estado: Estado } | null
  /** as ultimas partidas guardadas (dto.partida), da mais antiga a mais nova */
  partidas: Partida[]
}

/** lado 0 e o mandante, 1 o visitante */
export type Lado = 0 | 1

export interface LinhaNota {
  vaga: string
  nome: string
  nota: number
}

/** Uma chance da partida (so em memoria no motor): o que a 2D mostra. `lado` 0 = mandante. */
export interface Chance {
  minuto: number
  lado: Lado
  desfecho: 'gol' | 'defesa' | 'escanteio' | 'fora'
}

export interface Partida extends DeCompeticao {
  chave: string
  comp: string
  rodada: string
  resultado: 'V' | 'E' | 'D'
  estado: Estado
  eu: Lado
  times: [string, string]
  placar: [number, number]
  gols: { minuto: number; lado: Lado; autor: string; assist: string }[]
  cartoes: { minuto: number; lado: Lado; tipo: 'amarelo' | 'vermelho' | 'segundo_amarelo'; nome: string }[]
  /** trocas de mentalidade em campo (instrucao condicional ou a regra da maquina) */
  instrucoes: { minuto: number; lado: Lado; tatica: string; motivo: string }[]
  posse: [number, number]
  chutes: [number, number]
  no_gol: [number, number]
  melhor: { nome: string; vaga: string; nota: number; time: string } | null
  detalhes: {
    notas: [LinhaNota[], LinhaNota[]]
    subs: { minuto: number; lado: Lado; entra: string; sai: string }[]
    lesoes: { minuto: number; lado: Lado; nome: string }[]
    estatisticas: { rotulo: string; valores: [number, number] }[]
    publico: string | null
    decisao: string | null
  }
  /** as chances do jogo, para a 2D (so quando a partida acabou de ser jogada nesta sessao) */
  chances?: Chance[]
}

export interface Noticia extends ComChaveOpcional {
  texto: string
  estado: Estado
  quando: string
}

export interface DadosPainel {
  cabecalho: Cabecalho
  prontidao: Prontidao
  proximo: Proximo
  escalacao: Escalacao
  objetivo: Objetivo
  tabela: Tabela
  destaques: Destaque[]
  resultados: Resultados
  noticias: Noticia[]
  /** os jogos do meu clube nesta semana (vazio sem jogo); dto.jogos_semana */
  jogos_semana: JogoDaSemana[]
  /** titulares do XI com fisico abaixo de 70 */
  cansados: Cansado[]
  /** quem esta no ultimo ano (ou venceu): atalho para a fila de renovacao */
  contratos: AvisoContratos | null
  /** meus jogadores que ja avisaram que pendurem as chuteiras ao fim da temporada */
  aposentadoria: AvisoAposentadoria | null
  /** propostas da semana pelos meus jogadores (dto._propostas_jogadores) */
  propostas_jogadores: AvisoPropostas | null
  /** clubes querendo o treinador */
  propostas_emprego: PropostaEmprego[]
  /** espacos de patrocinio sem contrato (pre-temporada): atalho para Financas */
  patrocinio_vago: string[] | null
  /** data FIFA desta semana com jogador meu convocado (desfalca o time) */
  selecao: AvisoSelecao | null
  /** o resto do futebol: as ultimas manchetes */
  mundo: Manchete[]
}

export interface AvisoSelecao {
  titulo: string
  detalhe: string
  nomes: string[]
}

export interface PropostaEmprego {
  id: number
  clube: string
  divisao: string
  liga: string
  reputacao: number
  semanas: number
}

export interface Manchete extends ComChaveOpcional {
  texto: string
  tipo: 'resultado' | 'tabela' | 'copa' | 'titulo' | 'mercado' | 'lesao' | string
  rotulo: string
  quando: string
}

export interface PassagemCarreira {
  clube: string
  divisao: string
  liga: string
  periodo: string
  atual: boolean
  saida: string | null
  j: number
  v: number
  e: number
  d: number
  gp: number
  gc: number
  aproveitamento: number | null
  titulos: string[]
  marcos: string[]
  /** save de antes da sala de trofeus: o registro comeca no meio */
  parcial: boolean
}

export interface RankingEstat {
  id: string
  titulo: string
  sub?: string
  itens: { id: number; nome: string; pos: string; clube: string; meu: boolean; jogos: number; valor: string; num: number }[]
}

export interface TelaEstatisticas {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  alvo: string
  torneios: (DeCompeticao & { id: string; nome: string; grupo: string })[]
  rankings: RankingEstat[]
}

export interface TelaClube {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  id: number
  /** o clube do treinador (os outros aparecem pelo seletor) */
  meu: boolean
  info: { nome: string; valor: string }[]
  metricas: Metrica[]
  destaques: { id: number; nome: string; pos: string; ovr: number; idade: number }[]
  artilheiro: { nome: string; gols: number; jogos: number } | null
  /** real ate 2025 e do jogo somados; anos ja vem em texto */
  sala: { nome: string; qtd: number; anos: string; no_jogo: boolean }[]
  no_jogo: { nome: string; temporada: number }[]
  tem_historia: boolean
  clubes: { id: number; nome: string; divisao: string }[]
}

export interface TelaCarreira {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  tecnico: {
    nome: string
    reputacao: number
    rotulo: string
    /** a proxima faixa de reputacao; null no topo */
    proxima: { rotulo: string; falta: number; em: number } | null
  }
  totais: {
    clubes: number
    temporadas: number
    titulos: number
    j: number
    v: number
    e: number
    d: number
    gp: number
    gc: number
  }
  trofeus: { nome: string; qtd: number; anos: string[] }[]
  passagens: PassagemCarreira[]
  opcoes: { dificuldade: string; sem_demissao: boolean; investidor: boolean }
  propostas: PropostaEmprego[]
  pode_pedir_demissao: boolean
}

export interface AvisoAposentadoria {
  /** aviso: vao parar ao fim da temporada; pararam: ja pararam na virada */
  tipo: 'aviso' | 'pararam'
  ids: number[]
  jogadores: { id: number; nome: string; pos: string; idade: number; ovr: number; onde: string }[]
  extras: number
  estado: Estado
  texto: string
}

export interface AvisoContratos {
  ids: number[]
  jogadores: { id: number; nome: string; pos: string; ovr: number; vencido: boolean }[]
  extras: number
  estado: Estado
  texto: string
}

/** Decisao que trava o jogo: clube novo depois de demissao, ou fim de carreira. */
export interface Pendencia {
  tipo: 'novo_clube' | 'carreira_encerrada' | string
  titulo: string
  motivo?: string
  de?: string
  opcoes: {
    id: number
    nome: string
    divisao: string
    reputacao?: number
    caixa?: string
    elenco?: number
  }[]
  historico?: string[]
}

export interface ResumoTemporada {
  previa: boolean
  temporada: number
  titulo: string
  subtitulo: string
  /** o que foi ganho no ano: titulos e acesso, em destaque no topo */
  conquistas: { nome: string; tipo: 'titulo' | 'acesso' }[]
  /** so os campeonatos que o clube jogou, com onde parou em cada um */
  campanhas: { nome: string; resultado: string; estado: Estado; titulo: boolean }[]
  vereditos: { texto: string; estado: Estado }[]
  tiles: { nome: string; valor: string; sub: string; estado: Estado }[]
  secoes: { titulo: string; itens: { texto: string; estado: Estado }[] }[]
  nota: string
}

export interface Confirmacao {
  titulo: string
  texto: string
  destino: string
}

export interface OpcaoAvanco {
  id: 'jogo' | 'semana' | 'mes' | 'janela' | 'temporada'
  rotulo: string
  semanas: number
  nota: string
}

// a janela abrir nao e opcional: para sempre (avanco.MOTIVO_JANELA)
export type Paradas = Record<'lesao' | 'proposta' | 'quebrado' | 'emprego', boolean>

export interface LinhaRelato {
  texto: string
  estado: Estado
}

/** Um jogo do meu clube no relato do Simular (mandante primeiro) */
export interface JogoRelato {
  resultado: 'V' | 'E' | 'D'
  estado: Estado
  times: [string, string]
  placar: [number, number]
  eu: 0 | 1
  comp: string
  /** mata-mata que se decidiu nesta semana: classificado, eliminado, campeao... */
  decisao: LinhaRelato | null
}

export interface RelatoSemana {
  titulo: string
  jogos: JogoRelato[]
  avisos: LinhaRelato[]
  /** minha posicao na liga depois da semana (so liga: estadual e copas nao tem posicao unica) */
  tabela?: { posicao: number; de: number; pontos: number } | null
  /** os placares da rodada inteira da liga ou do estadual (o meu jogo marcado) */
  rodada?: { comp: string; jogos: { times: [string, string]; placar: [number, number]; meu: boolean }[] } | null
}

export interface RespostaAvanco {
  encerrada?: boolean
  log?: string
  virou_o_ano?: boolean
  fim_do_estadual?: boolean
  painel?: DadosPainel
  pendencia?: Pendencia | null
  confirmar?: Confirmacao
  // avanco em ritmos
  semana?: RelatoSemana
  jogou?: boolean
  /** as partidas desta semana (dto.partida), para o resumo no fim do Simular */
  partidas?: Partida[]
  parar?: string
  /** a janela de transferencias abriu nesta semana: o Simular fecha e avisa */
  janela_abriu?: boolean
  opcoes?: OpcaoAvanco[]
  cabecalho?: Cabecalho
  /** veio na virada do ano: a tela abre o resumo antes de qualquer outra coisa */
  resumo?: ResumoTemporada
  /** modo caos: os plantoes da semana */
  plantao?: EventoCaos[]
  /** modo caos: ondas ativas na liga */
  ondas_caos?: OndaCaos[]
  /** titulos que o meu clube conquistou nesta semana: o momento da taca abre por aqui */
  titulos?: TituloNovo[]
  /** um jogo meu parou no intervalo: a tela decide antes do segundo tempo */
  intervalo?: Intervalo
  /** semana com outro jogo meu: o placar final do que acabou de terminar (o
   *  intervalo do proximo vem junto, e a semana ainda nao andou) */
  partida?: Partida
}

/** Um titulo do meu clube; `chave` escolhe a pele da competicao (ChaveCompeticao). */
export interface TituloNovo {
  chave: string
  nome: string
  temporada: number
}

/** Quem chegou numa compra, emprestimo ou livre fechados: os dados da carta FUT e como chegou. */
export interface Reforco {
  carta: {
    nome: string
    overall: number
    posicao: string
    idade: number
    pais: string
    potencial: string
    fisico: number
    clube: string
  }
  chegada: 'novo' | 'agendado' | 'emprestimo' | 'emprestimo-agendado' | 'precontrato'
}

export interface Intervalo {
  comp: string
  times: [string, string]
  eu: Lado
  placar: [number, number]
  lances: { minuto: number; lado: Lado; tipo: string; texto: string; extra: string }[]
  posse: [number, number]
  chutes: [number, number]
  no_gol: [number, number]
  titulares: {
    id: number; nome: string; pos: string; vaga: string; ovr: number; cond: number
    nota: number; amarelo: boolean; lesionado: boolean
  }[]
  banco: { id: number; nome: string; pos: string; ovr: number; cond: number }[]
  trocas_restantes: number
  tatica: string
  taticas: string[]
  /** as chances do 1o tempo, para a 2D */
  chances: Chance[]
}

export interface EventoCaos {
  id?: string
  titulo: string
  texto: string
  gravidade: 'leve' | 'grave' | 'tragedia'
  clube: string
  meu: boolean
  temporada: number
  semana: number
}

export interface OndaCaos {
  id: string
  titulo: string
  resumo: string
  escopo: string
  restam: number
}

export interface ClubeOpcao {
  id: number
  nome: string
  divisao: string
  /** "Serie A", "Premier League"... */
  liga?: string
  reputacao: number
  /** media de overall dos 11 melhores do elenco (a que a tela de escolha mostra) */
  forca: number
}

export type SituacaoJogo = 'pronto' | 'tem_save' | 'sem_save' | 'escolher_clube'

export interface RespostaEstado {
  jogo: SituacaoJogo
  cabecalho?: Cabecalho
  clubes?: ClubeOpcao[]
  pendencia?: Pendencia | null
  versao?: string
  config?: Config
  /** quem esta no save, para o menu dizer o que Continuar abre */
  save?: { tecnico: string; clube: string; temporada: number; semana: number } | null
  /** os tres slots de save, com o resumo de cada um */
  slots?: SlotSave[]
  slot?: number
}

/** O save de um slot como arquivo (POST /api/save/exportar): gzip do JSON do save, em base64. */
export interface ArquivoSave {
  arquivo: string
  dados: string
  bytes: number
  resumo: SlotSave | null
}

/** POST /api/save/importar: sem `confirmar` e a pergunta; com ele o resultado (da carreira aberta vem como /api/abrir). */
export interface RespostaImportar extends Partial<RespostaEstado> {
  slot: number
  confirmar?: Confirmar
  novo?: SlotSave
  atual?: SlotSave | null
}

/** O escudo de um clube (api/dto.py, escudo_de): so dado, o Escudo desenha. */
export interface DadosEscudo {
  nome: string
  sigla: string
  cor1: string
  cor2: string
  padrao: 'liso' | 'vertical' | 'horizontal' | 'diagonal' | 'metade'
  forma: number
}

export interface SlotSave {
  escudo?: DadosEscudo
  slot: number
  vazio: boolean
  tecnico?: string
  clube?: string
  divisao?: string
  temporada?: number
  semana?: number
  modo?: string
  caos_nivel?: NivelCaos
  titulos?: number
  salvo_em?: string
}

export type Dificuldade = 'facil' | 'normal' | 'dificil'

/** Preferencias fora do save (brasfut_config.json). */
export interface Config {
  escala: 90 | 100 | 110 | 125
  reduzir_animacoes: boolean
  /** contratacao, gol e titulo com animacao de destaque (padrao ligado) */
  momentos: boolean
  /** o campo 2D da partida ao vivo (padrao ligado) */
  campo_2d: boolean
  /** padroes que a tela de carreira nova ja traz marcados */
  dificuldade: Dificuldade
  sem_demissao: boolean
  investidor: boolean
  modo: ModoCarreira
  caos_nivel: NivelCaos
}

export interface OpcaoDificuldade {
  id: Dificuldade
  nome: string
  desc: string
}

/** O que vale pelo save inteiro, escolhido na carreira nova. */
export type ModoCarreira = 'classico' | 'caos'

/** Frequencia dos plantoes do modo caos. */
export type NivelCaos = 'calmo' | 'normal' | 'caotico'

export interface OpcoesCarreira {
  dificuldade: Dificuldade
  sem_demissao: boolean
  investidor: boolean
  modo: ModoCarreira
  caos_nivel: NivelCaos
}

// ============================================================================
// Telas migradas depois do Painel.
//
// Todas carregam o mesmo `cabecalho`, porque o topo e o menu são os mesmos em
// qualquer tela — é o App que decide o que desenhar embaixo.
// ============================================================================

export interface Metrica {
  valor: string | number
  nome: string
  estado?: Estado | null
}

export interface Confirmar {
  titulo: string
  texto: string
  perigo?: boolean
}

/** Toda ação devolve o recado e a tela já recalculada, ou pede confirmação. */
export interface RespostaAcao<T> {
  recado?: string
  /** A acao pode ser desfeita: a tela oferece o botao por alguns segundos. */
  desfazer?: boolean
  tela?: T
  confirmar?: Confirmar
}

export interface JogadorElenco {
  /** lesao, suspensao, pendurado */
  jogo: string
  /** contrato e vitrine: sem contrato, a venda, emprestado */
  mercado: string
  /** avisou que pendura as chuteiras ao fim da temporada */
  pendura: boolean
  id: number
  pos: string
  nome: string
  capitao: boolean
  idade: number
  ovr: number
  /** leitura do olheiro ("74-80"), a mesma da ficha */
  teto: string
  cond: number
  salario: string
  salario_num: number
  valor: string
  valor_num: number
  contrato: number
  ultimo_ano: boolean
  situacao: string
  listado: boolean
  emprestado_aqui: boolean
  estado: string
  tag: string
}

export interface Cedido {
  id: number
  nome: string
  pos: string
  ovr: number
  clube: string
  emp_pct: number
  custo: string
  opcao: string | null
  tag: string
}

export interface TelaElenco {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  mercado_aberto: boolean
  metricas: Metrica[]
  jogadores: JogadorElenco[]
  cedidos: Cedido[]
}

export interface Garoto {
  id: number
  pos: string
  nome: string
  idade: number
  ovr: number
  teto: string
  em_foco: boolean
  situacao: string
  estado: string
  tag: string
  /** meses que o clube ja observa o garoto: a faixa do teto estreita com isso */
  obs: number
}

export interface TelaBase {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  metricas: Metrica[]
  garotos: Garoto[]
  elenco_profissional: number
  teto_profissional: number
  peneira: {
    atual: { regiao: string; nome: string; foco: string | null; custo: string; proxima: number } | null
    regioes: { id: string; nome: string; custo: string; vies: string; talento: string }[]
    posicoes: string[]
    a_cada: number
    vale: number
  }
  candidatos: {
    cid: number
    nome: string
    pos: string
    idade: number
    ovr: number
    faixa: string
    regiao: string
    semanas: number
  }[]
  vagas_livres: number
  revelados: {
    nome: string
    pos: string
    temporada: number
    ovr_subida: number
    ovr_hoje: number | null
    onde: string
    em_casa: boolean
  }[]
}

export interface LinhaClassificacao {
  pos: number
  clube: string
  p: number
  j: number
  v: number
  e: number
  d: number
  gp: number
  gc: number
  sg: number
  eu: boolean
  zona: 'alta' | 'baixa' | 'media' | ''
  zona_texto?: string | null
  /** so no estadual com grupos: "Grupo A"... (a posicao conta dentro dele) */
  grupo?: string | null
}

export interface GrupoTabela {
  nome: string
  linhas: LinhaClassificacao[]
}

export interface TelaTabela extends DeCompeticao {
  cabecalho: Cabecalho
  titulo: string
  subtitulo?: string
  torneios: (DeCompeticao & { id: string; nome: string; grupo: string })[]
  alvo: string
  legenda: string | null
  vazio: string | null
  linhas: LinhaClassificacao[]
  grupos?: GrupoTabela[] | null
}

export interface CopaItem extends DeCompeticao {
  id: string
  nome: string
  encerrada: boolean
  campeao: string | null
  fase: string | null
  clubes: number
  proxima: number | null
  vivo: boolean
}

export interface TelaCopas {
  cabecalho: Cabecalho
  titulo: string
  copas: CopaItem[]
}

export interface LinhaDinheiro {
  nome: string
  valor: string
  estado?: string
  /** uma frase: de onde vem esse dinheiro */
  dica?: string
  destaque?: boolean
}

export interface ContratoPatrocinio {
  empresa: string
  perfil: string
  semanal: string
  temporadas: string
  meta: string
  bonus: string | null
  ano: string
}

export interface Patrocinio {
  contratos: (ContratoPatrocinio & { espaco: string; nome: string })[]
  vagos: { espaco: string; nome: string; ofertas: (ContratoPatrocinio & { indice: number })[] }[]
  explica: string
}

/** Um ponto da curva de preço: o que a mensalidade rende, já contando quem sai. */
export interface PontoCurvaSocios {
  mensalidade: number
  alvo: number
  receita_mes: number
}

/** O painel de sócios-torcedores (`eng.socios_painel`); null para clube de fora do Brasil. */
export interface Socios {
  numero: number
  variacao_4sem: number
  mensalidade: number
  referencia: number
  min: number
  max: number
  receita_mes: number
  alvo: number
  tendencia: 'sobe' | 'cai' | 'estavel'
  causas: string[]
  /** [semana absoluta, sócios], as últimas 20 semanas */
  historico: [number, number][]
  /** 7 pontos de min a max, para a prévia do seletor sem ir ao servidor */
  curva: PontoCurvaSocios[]
}

export interface TelaFinancas {
  cabecalho: Cabecalho
  titulo: string
  /** credito do clube (emprestimo financeiro): o que esta aberto, ou o limite */
  credito: CreditoClube
  /** o ano ate agora, por categoria; a soma fecha com o caixa */
  extrato: {
    temporada: number
    entradas: LinhaDinheiro[]
    saidas: LinhaDinheiro[]
    caixa_ini: string
    caixa: string
    resultado: string
    estado: Estado
  }
  /** o que entra e sai toda semana, sem bilheteria nem premio */
  linhas: LinhaDinheiro[]
  premiacao: LinhaDinheiro[]
  patrocinio: Patrocinio
  /** bicho prometido ao elenco: pago a cada vitoria, da moral a quem jogou */
  bicho: { nivel: string; niveis: { id: string; rotulo: string; custo: string; moral: number }[] }
  mensal: VerbaMensal
  elenco: { valor: string; folha_mes: string; jogadores: number; emprestados: number }
  maiores: { id: number; nome: string; pos: string; salario: string; valor: string; obs: string }[]
  socios: Socios | null
}

export interface VerbaMensal {
  linhas: { nome: string; valor: string; estado: string; destaque?: boolean }[]
  caixa: string
  reserva: string
  meses: number
  verba: string
  estado: Estado
  explica: string
  queima: string | null
}

export interface ItemInfra {
  id: string
  nome: string
  descricao: string
  nivel: number
  maximo: number
  custo: string | null
  custo_num: number | null
  pode_pagar: boolean
}

export interface TelaInfra {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  itens: ItemInfra[]
}

/** Um jogo do meu clube no calendario. placar e [meus gols, gols dele], so depois de jogado. */
export interface JogoCalendario extends DeCompeticao {
  comp: string
  competicao: string
  detalhe: string
  adversario_id: number | null
  adversario: string | null
  mando: 'casa' | 'fora' | 'neutro' | 'ida_volta' | null
  placar: [number, number] | null
  resultado: 'v' | 'e' | 'd' | null
}

export interface SemanaCalendario {
  numero: number
  rotulo: string
  atual: boolean
  passada: boolean
  janela: 'abre' | 'aberta' | 'fecha' | null
  fifa: boolean
  jogos: JogoCalendario[]
}

export interface TelaCalendario {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  resumo: { agora: string; janela: string; janela_aberta: boolean; proximo: string | null }
  blocos: { id: string; titulo: string; subtitulo: string; semanas: SemanaCalendario[] }[]
}

/** Quem se aposentou: o registro que o motor guarda (clube e carreira) para o jogador nao sumir. */
export interface LinhaAposentado {
  nome: string
  pos: string
  idade: number
  clube: string
  /** a temporada em que parou */
  temporada: number
  ovr: number
  pico: number
  /** carreira no jogo */
  jogos: number
  gols: number
  premios: string[]
  /** era do meu clube */
  meu: boolean
  texto: string
}

export interface Aposentadoria {
  /** veteranos conhecidos que ja avisaram: penduram as chuteiras ao fim desta temporada */
  anunciados: { id: number; nome: string; pos: string; idade: number; ovr: number; clube: string; meu: boolean }[]
  /** a temporada da lista abaixo (a da ultima virada); null enquanto ninguem parou */
  temporada: number | null
  aposentados: LinhaAposentado[]
}

export interface TelaNoticias {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  itens: (ComChaveOpcional & { texto: string })[]
  mundo: Manchete[]
  aposentadoria: Aposentadoria
}

export interface FichaJogador {
  id: number
  nome: string
  /** usa a bracadeira no clube dele */
  capitao: boolean
  /** e do meu elenco e pode receber a bracadeira */
  pode_capitao: boolean
  observado: boolean
  pode_observar: boolean
  pos: string
  posicao_nome: string
  idade: number
  /** selecao, codigo de tres letras ("BRA") */
  pais: string
  /** leitura do olheiro ("74-80"), a mesma das listas */
  teto: string
  /** condicao fisica de 0 a 100 */
  cond: number
  clube: string
  ovr: number
  papel: string
  olheiro: string
  notas: string[]
  situacao: string
  barras: { nome: string; valor: number }[]
  temporada: { j: number; g: number; a: number; ca: number; cv: number }
  carreira: { j: number; g: number; tit: number }
  /** premios do ano que o jogador ganhou, do mais novo para o mais velho */
  premios: string[]
  /** historico de selecao (datas FIFA); null se nunca foi convocado */
  convocacoes: {
    total: number
    /** a selecao em que ele esta nesta semana, se estiver */
    agora: string | null
    resumo: string
    lista: string[]
  } | null
  /** as ultimas causas da moral, da mais nova para a mais velha */
  moral_causas: { texto: string; estado: string; quando: string }[]
  contrato: {
    anos: number
    salario: string
    valor: string
    emprestado_aqui: boolean
    emp_pct: number
  }
}

export interface JogadorBanco {
  id: number
  pos: string
  nome: string
  ovr: number
  cond: number
  situacao: string
  disponivel: boolean
  tag: string
  capitao: boolean
}

export interface EixoPlano {
  id: string
  nome: string
  valor: string
  opcoes: { id: string; desc: string }[]
}

/** Quantos de cada vaga. GOL e sempre 1; os outros somam 10. */
export type Contagem = Record<'GOL' | 'ZAG' | 'LAT' | 'VOL' | 'MEI' | 'ATA', number>

export interface OpcaoFormacao {
  id: string
  rotulo: string
  contagem: Contagem
  sem_laterais: boolean
}

/** O elenco nao tem a posicao que a formacao pede: a saida ja calculada. */
export interface SaidaEstrutural {
  vaga: string
  plural: string
  alternativa: { formacao: string; ataque: number; defesa: number; sem_laterais: boolean } | null
  mercado: boolean
}

export interface PreviaEsquema {
  valida: boolean
  motivo: string
  rotulo?: string
  ataque?: number
  defesa?: number
  improvisados?: number
  graves?: number
  mantem_os_11?: boolean
  jogadores?: JogadorEmCampo[]
  vagas_abertas?: number
}

export interface TelaEscalacao {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  metricas: Metrica[]
  prontidao: { estado: Estado; titulo: string; detalhe: string; estrutural: SaidaEstrutural | null }
  auto: boolean
  formacao: string
  formacao_rotulo: string
  contagem: Contagem
  formacoes: { nome: string; itens: OpcaoFormacao[] }[]
  personalizada: { rotulo: string; contagem: Contagem } | null
  limites: Record<string, { min: number; max: number }>
  pode_desfazer: boolean
  /** O motor aceita vaga fixada? Sem isso, so titulares da mesma vaga trocam de lugar. */
  troca_entre_vagas: boolean
  nova_vaga: number[]
  tatica: string
  taticas: string[]
  plano: {
    eixos: EixoPlano[]
    padrao: boolean
    efeitos: { nome: string; valor: string }[]
  }
  condicionais: {
    minutos: number[]
    regras: RegraCondicional[]
  }
  titulares: JogadorEmCampo[]
  vagas_abertas: number
  banco: JogadorBanco[]
  /** parar no intervalo dos jogos de liga (intervalo interativo) */
  intervalo_interativo: boolean
  /** quem usa a bracadeira e quem pode usar (titulares primeiro) */
  capitao: { id: number | null; opcoes: { id: number; nome: string; pos: string; titular: boolean }[] }
}

export interface RegraCondicional {
  condicao: 'perdendo' | 'vencendo'
  rotulo: string
  /** null = sem instrucao para essa condicao */
  minuto: number | null
  tatica: string | null
}

export interface Regime {
  nome: string
  desc: string
  ativo: boolean
  efeitos: { nome: string; texto: string; estado: Estado }[]
}

export interface JogadorTreino {
  id: number
  pos: string
  nome: string
  base: boolean
  idade: number
  ovr: number
  margem: number
  evo: string
  em_foco: boolean
  emprestado_aqui: boolean
  tag: string
}

export interface TelaTreino {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  metricas: Metrica[]
  regimes: Regime[]
  custo_por_nome: string
  vagas: number
  em_foco: number
  jogadores: JogadorTreino[]
}

export interface TelaEstadio {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  metricas: Metrica[]
  preco: number
  preco_min: number
  preco_max: number
  obra: { lugares: string; semanas: number } | null
  /** modo caos: lugares fechados por um plantao e por quantas semanas (null = estadio inteiro) */
  interdicao: { fechados: string; semanas: number; total: string } | null
  custo_lugar: number
  lugares_min: number
  lugares_max: number
  caixa: string
  caixa_num: number
  /** os jogos em casa do ano e o que pesa no preco e na obra */
  rendimento: LinhaDinheiro[]
}

// ============================================================================
// Mercado
// ============================================================================

export type AbaMercado = 'compra' | 'emprestimo' | 'livres' | 'observados' | 'vitrine'

export interface FiltrosMercado {
  pos: string | null
  ovr: number | null
  idade: number | null
  teto: number | null
  idade_min: number | null
  /** teto minimo, pelo que o olheiro enxerga */
  pot_min: number | null
  regiao: string | null
  so_venda: boolean
}

export interface LinhaMercado {
  id: number
  pos: string
  nome: string
  idade: number
  ovr: number
  teto: string
  clube: string
  salario: string
  livre: boolean
  /** ja acertado comigo, esperando a janela abrir */
  acertado: boolean
  /** na lista do olheiro */
  observado: boolean
  /** anunciou que pendura as chuteiras ao fim da temporada */
  pendura?: boolean
  /** ultimo ano de contrato, segundo semestre: da para assinar pre-contrato */
  precontrato?: boolean
  /** aba Observados: meses na lista */
  meses?: number
  tag: string
  // compra
  pedido?: string
  pedido_num?: number
  valor: string
  valor_num: number
  marca?: '' | 'a_venda' | 'intocavel'
  emprestimo?: boolean
  // emprestimo
  pct?: number
  fatia?: string
}

export interface LinhaVitrine {
  id: number
  nome: string
  pos: string
  ovr: number
  salario: string
  valor: string
  pede: string
  pct: number
  interessado: string | null
  oferta: string | null
  tag: string
}

export interface OfertaRecebida {
  chave: string
  id: number
  clube_id: number
  nome: string
  pos: string
  ovr: number
  clube: string
  divisao: string
  oferta: string
  oferta_num: number
  pede: string
  pede_num: number
  diferenca: string
  estado: Estado
  salario_num: number
  /** valor de mercado do jogador e quanto a oferta cobre dele */
  valor: string
  valor_num: number
  pct_valor: number
  /** contrapropostas que ainda cabem nesta oferta, nesta semana */
  contras: number
  contrato: number
}

export interface Financeiro {
  caixa: string
  reserva: string
  verba: string
  verba_num: number
  meses: number
  custos_mes: string
  saldo_mes: string
  saldo_mes_num: number
  estado: Estado
}

export interface ContratoAcabando {
  id: number
  nome: string
  pos: string
  ovr: number
  idade: number
  contrato: number
  tag: string
  salario: string
  pede: string
  valor: string
  estado: Estado
  quando: string
}

export interface Agendada {
  indice: number
  jogador: string
  tipo: string
  com: string
  valor: string
  quando: string
}

export interface TelaMercado {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  aberto: boolean
  metricas: Metrica[]
  abas: { id: AbaMercado; nome: string; contador: number | null }[]
  aba: AbaMercado
  filtros: FiltrosMercado
  regioes: { id: string; nome: string }[]
  posicoes: string[]
  caixa_num: number
  jogadores: LinhaMercado[]
  vitrine: LinhaVitrine[]
  ofertas: OfertaRecebida[]
  agendadas: Agendada[]
  financeiro: Financeiro
  contratos: ContratoAcabando[]
  /** lista do olheiro: quantos nomes ja estao nela e quantos cabem */
  observacao: { usadas: number; vagas: number }
}

export type TipoMesa = 'compra' | 'emprestimo' | 'renovacao'

export interface Leitura {
  texto: string
  estado: Estado
  pct: number | null
}

export interface Atalho {
  rotulo: string
  valor: number
}

/** A proposta que esta na tela, do jeito que vai para o servidor. */
export interface PropostaMesa {
  anos?: number
  valor?: number
  salario?: number
  pct?: number
  opcao?: number
  /** compra sem passe de quem esta no ultimo ano de contrato: chega na virada */
  precontrato?: boolean
}

export interface Mesa {
  tipo: TipoMesa
  id: number
  nome: string
  descricao: string
  clube: string
  janela: string
  aberto: boolean
  caixa: string
  caixa_num: number
  /** verba de contratacao: o caixa menos a reserva de folha e custos */
  verba: string
  verba_num: number
  reserva: string
  reserva_meses: number
  salario_atual: string
  anos: number
  rodada: number
  tentativas: number
  encerrada: boolean
  falas: string[]
  fechada_com: string | null
  contexto: string
  // compra e renovacao
  exigencia?: string
  exigencia_num?: number
  salario?: number
  leitura_salario?: Leitura
  folha_depois?: string
  atalhos_salario?: Atalho[]
  // compra
  livre?: boolean
  intocavel?: boolean
  /** pre-contrato: pode (ultimo ano, segundo semestre), esta ligado, ou por que nao */
  precontrato?: { pode: boolean; ativo: boolean; porque_nao: string | null }
  /** outro clube atras do mesmo jogador nesta janela */
  disputa?: { clube: string; lance: string; lance_num: number } | null
  pedido?: string
  pedido_num?: number
  valor?: number
  leitura_passe?: Leitura | null
  caixa_depois?: string
  verba_com_salario?: string
  falta_caixa?: boolean
  atalhos_passe?: Atalho[]
  // emprestimo
  exigencia_pct?: number
  pct?: number
  opcao?: number
  piso?: string
  taxa?: string | null
  taxa_num?: number
  leitura_pct?: Leitura
  divisao?: string
  leitura_opcao?: Leitura
  atalhos_opcao?: Atalho[]
  // renovacao
  acabando?: boolean
}

export interface LinhaRenovacao {
  id: number
  nome: string
  pos: string
  ovr: number
  idade: number
  contrato: number
  tag: string
  salario: string
  pede: string
  /** "+R$ 120 mil" ou "-R$ 20 mil" em relacao ao salario de hoje */
  diferenca: string
  /** por que nao da para renovar (emprestado, de outro clube); null = pode */
  motivo: string | null
}

export interface PreviaRenovacao {
  anos: number
  linhas: LinhaRenovacao[]
  folha_mes: string
  folha_mes_depois: string
  diferenca_mes: string
}

export interface LinhaPrecoVitrine {
  id: number
  nome: string
  pos: string
  ovr: number
  contrato: number
  salario: string
  salario_num: number
  valor: string
  valor_num: number
  preco: number
  tag: string
}

export interface LinhaCessao {
  chave: string
  id: number
  clube_id: number
  nome: string
  ovr: number
  salario: string
  clube: string
  divisao: string
  reputacao: number
  pct: number
  sobra: string
  alivio_num: number
  tag: string
}

/** De onde veio a acao em lote: a resposta traz a tela de quem pediu. */
export type Origem = { tela: 'elenco' } | { tela: 'mercado'; aba: AbaMercado; filtros?: FiltrosMercado }

// ============================================================================
// Competicoes
// ============================================================================

/** Uma linha da tabela ao meu redor no bloco do hub (/api/competicoes, `resumo`). */
export interface LinhaResumo {
  pos: number
  clube: string
  p: number
  j: number
  sg: number
  eu: boolean
  zona: string
}

/** O que o bloco de um torneio meu mostra no hub: a tabela (minha linha, 2 acima e 2 abaixo) ou o meu confronto da fase. */
export type ResumoTorneio =
  | { tipo: 'tabela'; linhas: LinhaResumo[] }
  | {
      tipo: 'confronto'
      fase: string
      /** null: eu espero a fase (so `espera`) */
      adversario: string | null
      jogo_unico: boolean
      /** null: campo neutro ou sem mando (jogo unico) */
      em_casa: boolean | null
      /** [meus gols, gols dele] */
      ida: [number, number] | null
      volta: [number, number] | null
      agregado: [number, number] | null
      espera: string[]
    }

export interface ItemCompeticao extends DeCompeticao {
  id: string
  nome: string
  tipo: 'pontos' | 'mata-mata'
  meu: boolean
  estado: string
  vivo: boolean
  /** regiao no seletor: Brasil, Estaduais, America do Sul, Europa, Mundial... */
  grupo: string
  /** so nos torneios do meu clube; null quando nao ha o que mostrar (eliminado, sem sorteio) */
  resumo?: ResumoTorneio | null
}

export interface JogoRodada {
  casa: string
  fora: string
  gc: number | null
  gf: number | null
  meu: boolean
  resultado: 'V' | 'E' | 'D' | null
}

export interface Rodada {
  numero: number
  jogada: boolean
  registrada: boolean
  jogos: JogoRodada[]
}

export interface DetalhePontos extends DeCompeticao {
  tipo: 'pontos'
  titulo: string
  id: string
  legenda: string | null
  linhas: LinhaClassificacao[]
  vazio: string | null
  rodadas: Rodada[]
  rodada_atual: number
  jogadas: number
  meus_jogos: (JogoRodada & { rodada: number })[]
  aviso: string | null
  /** so nos estaduais: nome da primeira fase, grupos e o mata-mata */
  fase1?: string
  grupos?: GrupoTabela[] | null
  mata?: FaseCopa[] | null
  situacao?: { estado: Estado; texto: string } | null
}

export interface JogoCopa {
  a: string
  b: string
  ida: [number, number] | null
  volta: [number, number] | null
  agregado: [number, number] | null
  penaltis: string | null
  vencedor: string | null
  venceu_a: boolean | null
  meu: boolean
  passei: boolean | null
}

export interface FaseCopa {
  nome: string
  /** null na Supercopa e na Recopa, que caem numa rodada do estadual (vem na nota) */
  semana: number | null
  estado: 'jogada' | 'sorteada' | 'futura'
  /** troca o rotulo padrao da fase (estadual: "ida", "a definir"...) */
  nota?: string | null
  jogos: JogoCopa[]
}

export interface DetalheCopa extends DeCompeticao {
  tipo: 'mata-mata'
  titulo: string
  id: string
  campeao: string | null
  situacao: { estado: Estado; texto: string } | null
  fases: FaseCopa[]
  aviso: string | null
  /** Libertadores e Sul-Americana: a fase de grupos, o meu grupo primeiro */
  grupos?: GrupoCopa[] | null
  em_grupos?: boolean
  titulo_grupos?: string
  nota_grupos?: string | null
  /** Copinha: artilharia e destaques (premiados primeiro) e a regra em uma frase */
  destaques?: { texto: string; meu: boolean; estado: Estado }[] | null
  nota_destaques?: string | null
}

export interface GrupoCopa {
  nome: string
  meu: boolean
  linhas: LinhaClassificacao[]
  jogos: {
    rodada: number
    semana: number
    casa: string
    fora: string
    gc: number | null
    gf: number | null
    meu: boolean
    resultado: 'V' | 'E' | 'D' | null
  }[]
}

export interface TelaCompeticoes {
  cabecalho: Cabecalho
  titulo: string
  subtitulo: string
  lista: ItemCompeticao[]
  alvo: string
  detalhe: DetalhePontos | DetalheCopa
}

/** Um item de texto da ajuda: o nome de uma tela ou de um termo e a explicacao. */
export interface ItemAjuda {
  nome: string
  texto: string
}

/** GET /api/ajuda: o que cada tela faz e o que os termos querem dizer. */
export interface Ajuda {
  telas: ItemAjuda[]
  termos: ItemAjuda[]
}

/** A apresentacao da carreira nova (dto.boas_vindas). */
export interface BoasVindas {
  clube: string
  linha: string
  objetivo: string
  aviso: string
  passos: ItemAjuda[]
  sem_pressa: string
}

/** Faixa do Painel: alguem quer comprar um dos seus jogadores. */
export interface AvisoPropostas {
  total: number
  itens: { jogador: string; pos: string; clube: string; valor: string }[]
  texto: string
}

export interface CreditoClube {
  ativo: {
    valor: string
    saldo: string
    parcela: string
    restantes: number
    meses: number
    atrasos: number
    quitar: string
  } | null
  limite: string | null
  limite_num: number
  minimo_num?: number
  juros: string
  prazos: { meses: number; parcela_do_limite: string }[]
}
