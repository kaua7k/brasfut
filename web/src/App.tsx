// A casca do jogo: cabecalho, abas do topo e a tela da vez.
//
// O estado do mundo mora no Python. Aqui so se guarda o retrato mais recente
// dele - toda acao devolve a tela ja recalculada pelo servidor, entao a tela
// nunca tenta adivinhar sozinha o que mudou. Foi assim que a janela tkinter
// manteve cinco pontos da interface dando o mesmo veredito.

import { Suspense, lazy, useCallback, useEffect, useRef, useState } from 'react'
import { api, ErroDaApi, ouvirFalhaAoSalvar } from './api'
import { MODO_NAVEGADOR } from './modo'
import { AbrirPartida } from './partida'
import { BarraTopo } from './componentes/BarraTopo'
import { Confirmacao } from './componentes/Confirmacao'
import { DialogoCeder } from './componentes/DialogoCeder'
import { DialogoVitrine } from './componentes/DialogoVitrine'
import { DialogoRenovar } from './componentes/DialogoRenovar'
// a ficha traz a carta FUT e o avatar: carrega so quando a primeira abre
const Ficha = lazy(() => import('./componentes/Ficha').then((m) => ({ default: m.Ficha })))
// o dialogo de Simular sai do pacote de entrada: o chunk e puxado em ocioso e, de qualquer jeito, antes de abrir
const puxarSimular = () => import('./componentes/DialogoAvanco')
const DialogoAvanco = lazy(() => puxarSimular().then((m) => ({ default: m.DialogoAvanco })))
import { JogoAoVivo, type ModoJogo } from './componentes/JogoAoVivo'
import { CamadaMomentos } from './componentes/CamadaMomentos'
import { anunciarTitulos, momentos } from './momentos'
import { JanelaPendencia } from './componentes/JanelaPendencia'
import { Mesa } from './componentes/Mesa'
import { Resumo } from './componentes/Resumo'
import { Ajuda, BoasVindas } from './componentes/Ajuda'
import { AbasTopo } from './componentes/AbasTopo'
import { useAtalhos } from './atalhos'
import { abaDaTela, abaVizinha, destinoDaAba, type Aba } from './navegacao'
import type { AcaoBase } from './telas/Base'
import type { AcaoElenco } from './telas/Elenco'
import type { AcaoEscalacao } from './telas/Escalacao'
import type { AcaoEstadio } from './telas/Estadio'
import type { AcaoMercado } from './telas/Mercado'
import type { AcaoTreino } from './telas/Treino'
import {
  Abertura, Base, Calendario, Carreira, Classificacao, Clube, Competicoes, Elenco, Escalacao,
  Estadio, Estatisticas, Financas, Infra, Mercado, Noticias, Painel, Treino, carregarTela,
} from './telas/sobDemanda'
import { Plantao } from './componentes/Plantao'
import { guardarEscudos } from './componentes/Escudo'
import type {
  AbaMercado,
  Ajuda as DadosAjuda,
  BoasVindas as DadosBoasVindas,
  Cabecalho,
  ClubeOpcao,
  Config,
  OpcoesCarreira,
  SlotSave,
  EventoCaos,
  OndaCaos,
  RespostaAvanco,
  Confirmar,
  DadosPainel,
  FichaJogador,
  Origem,
  Pendencia,
  RespostaAcao,
  ResumoTemporada,
  SituacaoJogo,
  Partida,
  TelaBase,
  TelaCarreira,
  TelaClube,
  TelaEstatisticas,
  TelaCompeticoes,
  TelaElenco,
  TelaEscalacao,
  TelaEstadio,
  TelaFinancas,
  TelaInfra,
  TelaMercado,
  TelaNoticias,
  TelaCalendario,
  TelaTabela,
  TelaTreino,
  TipoMesa,
  RespostaImportar,
} from './tipos'

/** O conteudo da area principal. Cada tela traz o seu proprio cabecalho. */
type Conteudo =
  | { tipo: 'painel'; dados: DadosPainel }
  | { tipo: 'elenco'; dados: TelaElenco }
  | { tipo: 'base'; dados: TelaBase }
  | { tipo: 'tabela'; dados: TelaTabela }
  /** comAlvo: veio de um link para um torneio (o detalhe abre direto); sem ele, o mosaico */
  | { tipo: 'copas'; dados: TelaCompeticoes; comAlvo: boolean }
  | { tipo: 'financas'; dados: TelaFinancas }
  | { tipo: 'infra'; dados: TelaInfra }
  | { tipo: 'noticias'; dados: TelaNoticias }
  | { tipo: 'calendario'; dados: TelaCalendario }
  | { tipo: 'carreira'; dados: TelaCarreira }
  | { tipo: 'clube'; dados: TelaClube }
  | { tipo: 'estatisticas'; dados: TelaEstatisticas }
  | { tipo: 'escalacao'; dados: TelaEscalacao }
  | { tipo: 'treino'; dados: TelaTreino }
  | { tipo: 'estadio'; dados: TelaEstadio }
  | { tipo: 'mercado'; dados: TelaMercado }

/** Confirmacao pendente: o texto que o servidor mandou e o que fazer no sim. */
interface Pergunta {
  confirmar: Confirmar
  aoConfirmar: () => Promise<void>
  /** Tela onde se conserta o problema, quando existe uma. */
  destino?: string
}

export function App() {
  const [situacao, setSituacao] = useState<SituacaoJogo | null>(null)
  const [clubes, setClubes] = useState<ClubeOpcao[]>([])
  const [versao, setVersao] = useState('')
  const [slots, setSlots] = useState<SlotSave[]>([])
  const [plantao, setPlantao] = useState<EventoCaos[]>([])
  const [ondasCaos, setOndasCaos] = useState<OndaCaos[]>([])
  const [jogo, setJogo] = useState<ModoJogo | null>(null)
  // muda a cada jogo da semana: a tela do jogo ao vivo recomeca do zero no proximo
  const [jogoN, setJogoN] = useState(0)
  // "Ver lance a lance": a partida ja jogada abre na mesma tela do jogo ao vivo, em modo resultado
  const abrirResultado = useCallback((p: Partida) => {
    setJogoN((n) => n + 1)
    setJogo({ tipo: 'resultado', partida: p })
  }, [])
  // a partida e uma tela: enquanto ela esta aberta o topo e as abas ficam travados (nada de sair no meio do jogo
  // parado no intervalo); ao fechar o foco volta para a tela de baixo
  const jogoAberto = useRef(false)
  useEffect(() => {
    const travar = (travado: boolean) =>
      document.querySelectorAll<HTMLElement>('header.topo, .navtopo, a.pular').forEach((el) => (el.inert = travado))
    travar(!!jogo)
    if (jogo) jogoAberto.current = true
    else if (jogoAberto.current) {
      jogoAberto.current = false
      // com o Simular guardado por baixo, o foco volta para ele (o Esc dele so vale com o foco dentro); senao, para a tela
      const simular = document.querySelector<HTMLElement>('[aria-label="Simular"] .modal')
      ;(simular ?? document.getElementById('conteudo-tela'))?.focus({ preventScroll: true })
    }
  }, [jogo])
  const [config, setConfig] = useState<Config | null>(null)
  // modo navegador: a primeira abertura espera o Python subir no aparelho
  const [etapaMotor, setEtapaMotor] = useState('')
  useEffect(() => {
    if (!MODO_NAVEGADOR) return
    let parar = () => {}
    import('./motor/cliente').then((m) => {
      parar = m.aoProgresso(setEtapaMotor)
    })
    return () => parar()
  }, [])

  // escala e animacoes valem para o jogo inteiro, nao so para o menu
  useEffect(() => {
    if (!config) return
    document.documentElement.style.setProperty('zoom', `${config.escala}%`)
    document.documentElement.classList.toggle('sem-animacao', config.reduzir_animacoes)
    momentos.ligar(config.momentos)
  }, [config])
  const [conteudo, setConteudo] = useState<Conteudo | null>(null)
  const [erro, setErro] = useState<string | null>(null)
  const [recado, setRecado] = useState<string | null>(null)
  const [ocupado, setOcupado] = useState(false)
  const [mudandoAuto, setMudandoAuto] = useState(false)
  const [salvando, setSalvando] = useState(false)
  const [pergunta, setPergunta] = useState<Pergunta | null>(null)
  // o salvamento automatico falhou no servidor: aviso fixo ate voltar a gravar
  const [falhaAoSalvar, setFalhaAoSalvar] = useState<string | null>(null)
  useEffect(() => ouvirFalhaAoSalvar(setFalhaAoSalvar), [])
  const [pendencia, setPendencia] = useState<Pendencia | null>(null)
  const [ficha, setFicha] = useState<FichaJogador | null>(null)
  // dialogos do mercado: mesa de negociacao, vitrine e renovacao em lote, cessao.
  const [mesa, setMesa] = useState<{ tipo: TipoMesa; id: number } | null>(null)
  const [dialogoVitrine, setDialogoVitrine] = useState<number[] | null>(null)
  const [dialogoRenovar, setDialogoRenovar] = useState<number[] | null>(null)
  const [dialogoCeder, setDialogoCeder] = useState<number[] | null>(null)
  const [simulando, setSimulando] = useState(false)
  // o resumo do ano: abre sozinho na virada e pelo Painel na pre-temporada.
  // Enquanto ele esta aberto a janela de demissao espera - o resumo explica
  // a demissao, entao vem antes dela
  const [resumo, setResumo] = useState<ResumoTemporada | null>(null)
  // ajuda pelo menu; boas-vindas so na carreira nova, logo depois de escolher o clube
  const [ajuda, setAjuda] = useState<DadosAjuda | null>(null)
  const [boasVindas, setBoasVindas] = useState<DadosBoasVindas | null>(null)
  // o Desfazer oferecido junto do recado: vale alguns segundos e some
  const [desfazer, setDesfazer] = useState<(() => void) | null>(null)

  useEffect(() => {
    if (!desfazer) return
    const t = window.setTimeout(() => setDesfazer(null), 8000)
    return () => window.clearTimeout(t)
  }, [desfazer])

  const comErro = useCallback(async (acao: () => Promise<void>) => {
    setErro(null)
    try {
      await acao()
    } catch (e) {
      // a pergunta aberta sai da frente: o erro aparece na faixa de recado, que
      // fica atras do veu do dialogo ("cliquei em Confirmar e nada aconteceu")
      setPergunta(null)
      setErro(e instanceof ErroDaApi ? e.message : String(e))
    }
  }, [])

  /** Busca uma tela pelo id do menu e a coloca na area principal. */
  const irPara = useCallback(
    (id: string, alvo?: string) =>
      comErro(async () => {
        setOcupado(true)
        setRecado(null)
        // o arquivo da tela baixa junto da busca na API; a tela so entra
        // depois dos dois, entao o Suspense nao chega a aparecer
        const baixando = carregarTela(id)
        baixando.catch(() => {})
        const mostrar = async (novo: Conteudo) => {
          await baixando
          setConteudo(novo)
        }
        try {
          switch (id) {
            case 'painel':
              await mostrar({ tipo: 'painel', dados: (await api.painel()).painel })
              break
            case 'elenco':
              await mostrar({ tipo: 'elenco', dados: (await api.elenco()).tela })
              break
            case 'base':
              await mostrar({ tipo: 'base', dados: (await api.base()).tela })
              break
            case 'tabela':
              await mostrar({ tipo: 'tabela', dados: (await api.tabela(alvo)).tela })
              break
            case 'copas':
              // o item do menu continua 'copas' (hash antigo segue valendo), mas
              // a tela agora e Competicoes: estaduais, series e copas juntos
              await mostrar({ tipo: 'copas', dados: (await api.competicoes(alvo)).tela, comAlvo: Boolean(alvo) })
              break
            case 'financas':
              await mostrar({ tipo: 'financas', dados: (await api.financas()).tela })
              break
            case 'infra':
              await mostrar({ tipo: 'infra', dados: (await api.infra()).tela })
              break
            case 'noticias':
              await mostrar({ tipo: 'noticias', dados: (await api.noticias()).tela })
              break
            case 'calendario':
              await mostrar({ tipo: 'calendario', dados: (await api.calendario()).tela })
              break
            case 'estatisticas':
              await mostrar({ tipo: 'estatisticas', dados: (await api.estatisticas(alvo)).tela })
              break
            case 'clube':
              await mostrar({ tipo: 'clube', dados: (await api.clube(alvo ? Number(alvo) : undefined)).tela })
              break
            case 'carreira':
              await mostrar({ tipo: 'carreira', dados: (await api.carreira()).tela })
              break
            case 'escalacao':
              await mostrar({ tipo: 'escalacao', dados: (await api.escalacao()).tela })
              break
            case 'treino':
              await mostrar({ tipo: 'treino', dados: (await api.treino()).tela })
              break
            case 'estadio':
              await mostrar({ tipo: 'estadio', dados: (await api.estadio()).tela })
              break
            case 'mercado':
              await mostrar({ tipo: 'mercado', dados: (await api.mercado((alvo as AbaMercado) || 'compra')).tela })
              break
            default:
              // tela ainda nao migrada: o menu ja impede o clique, isto e a rede
              setRecado('Essa tela ainda nao migrou. Use o jogo na janela antiga.')
          }
          setSituacao('pronto')
          if (window.location.hash.slice(1) !== id) window.location.hash = id
        } finally {
          setOcupado(false)
        }
      }),
    [comErro],
  )

  // os escudos do mundo aberto: uma leitura por mundo, qualquer tela desenha pelo nome
  useEffect(() => {
    if (situacao === 'pronto' || situacao === 'escolher_clube')
      api.escudos().then((r) => guardarEscudos(r.escudos)).catch(() => {})
  }, [situacao])

  useEffect(() => {
    comErro(async () => {
      // os arquivos das duas telas de entrada baixam junto da primeira chamada
      const abertura = carregarTela('abertura')
      carregarTela('painel').catch(() => {})
      const r = await api.estado()
      await abertura
      setSituacao(r.jogo)
      setVersao(r.versao ?? '')
      setSlots(r.slots ?? [])
      if (r.config) setConfig(r.config)
      // a pendencia (demissao) vai no save: reabrir o jogo tem que mostra-la
      if (r.pendencia) setPendencia(r.pendencia)
      // o hash manda na primeira tela: F5 nao joga o usuario de volta no Painel
      const inicial = window.location.hash.slice(1) || 'painel'
      if (r.jogo === 'pronto') await irPara(inicial)
    })
  }, [comErro, irPara])

  // Voltar/Avancar do navegador e hash digitado a mao trocam de tela. O ref
  // evita recarregar a tela que o proprio irPara acabou de marcar no hash.
  const telaAtual = useRef<string | null>(null)
  useEffect(() => {
    telaAtual.current = conteudo?.tipo ?? null
  }, [conteudo])
  useEffect(() => {
    const aoMudarHash = () => {
      const id = window.location.hash.slice(1)
      if (id && id !== telaAtual.current && situacao === 'pronto') irPara(id)
    }
    window.addEventListener('hashchange', aoMudarHash)
    return () => window.removeEventListener('hashchange', aoMudarHash)
  }, [irPara, situacao])

  useEffect(() => {
    if (situacao !== 'pronto') return
    const id = window.setTimeout(() => void puxarSimular().catch(() => {}), 2500)
    return () => window.clearTimeout(id)
  }, [situacao])

  // ------------------------------------------------------------------ abertura
  const abrir = (slot: number) =>
    comErro(async () => {
      setOcupado(true)
      try {
        const r = await api.abrir(slot)
        if (r.pendencia) setPendencia(r.pendencia)
      } finally {
        setOcupado(false)
      }
      await irPara('painel')
    })

  const apagarSlot = (slot: number) =>
    comErro(async () => {
      setSlots((await api.apagarSlot(slot)).slots)
    })

  // salva e fecha a carreira: o menu principal volta com os slots
  const voltarAoMenu = () =>
    comErro(async () => {
      setOcupado(true)
      try {
        const r = await api.menu()
        setSlots(r.slots ?? [])
        setConteudo(null)
        setPendencia(null)
        setSituacao(r.jogo)
        window.location.hash = ''
      } finally {
        setOcupado(false)
      }
    })

  const criar = (nome: string, opcoes: OpcoesCarreira, slot: number) =>
    comErro(async () => {
      setOcupado(true)
      try {
        const r = await api.novo(nome, opcoes, slot)
        setClubes(r.clubes ?? [])
        setSituacao('escolher_clube')
      } finally {
        setOcupado(false)
      }
    })

  // ----------------------------------------------------------------- carreira
  const pedirDemissao = () =>
    comErro(async () => {
      setOcupado(true)
      try {
        const r = await api.pedirDemissao()
        setPendencia(r.pendencia)
      } finally {
        setOcupado(false)
      }
    })

  const responderProposta = (id: number, aceitar: boolean) =>
    comErro(async () => {
      setOcupado(true)
      try {
        const r = await api.responderProposta(id, aceitar)
        setRecado(r.recado)
        setConteudo({ tipo: 'painel', dados: r.painel })
        if (window.location.hash.slice(1) !== 'painel') window.location.hash = 'painel'
      } finally {
        setOcupado(false)
      }
    })

  const gravarConfig = (mudanca: Partial<Config>) =>
    comErro(async () => {
      setConfig((await api.gravarConfig(mudanca)).config)
    })

  const escolherClube = (id: number) =>
    comErro(async () => {
      setOcupado(true)
      try {
        await api.escolherClube(id)
      } finally {
        setOcupado(false)
      }
      await irPara('painel')
      const r = await api.ajuda()
      setBoasVindas(r.boas_vindas)
    })

  const abrirAjuda = () =>
    comErro(async () => {
      setAjuda((await api.ajuda()).ajuda)
    })

  // --------------------------------------------------------------------- acoes
  const tratarAvanco = (r: RespostaAvanco) => {
    setJogo(null)
    setPergunta(null)
    if (r.plantao?.length) setPlantao(r.plantao)
    if (r.ondas_caos) setOndasCaos(r.ondas_caos)
    anunciarTitulos(r)
    if (r.painel) setConteudo({ tipo: 'painel', dados: r.painel })
    if (r.resumo) setResumo(r.resumo)
    if (r.pendencia) setPendencia(r.pendencia)
    if (r.encerrada) setRecado('Carreira encerrada.')
    else if (r.resumo) setRecado(`Ano novo: pre-temporada ${r.resumo.temporada + 1}, mercado aberto.`)
    else if (r.painel?.cabecalho.fase === 'encerrada')
      setRecado(`A temporada acabou. ${r.painel.cabecalho.acao} vira o ano e mostra o resumo.`)
    else if (r.fim_do_estadual) setRecado('O estadual acabou. Comeca a Serie A.')
    else if (r.janela_abriu) setRecado('A janela de transferencias abriu. Semana processada e salva.')
    else setRecado('Semana processada e salva.')
  }

  // o segundo tempo do jogo parado no intervalo: devolve a resposta para a
  // tela do jogo continuar o relogio; o Painel so muda no "Continuar"
  const segundoTempo = async (tatica: string, trocas: [number, number][], desligar: boolean) => {
    setOcupado(true)
    try {
      if (desligar) await api.preferenciaIntervalo(false)
      return await api.segundoTempo(tatica, trocas)
    } catch (e) {
      setErro(e instanceof ErroDaApi ? e.message : String(e))
      setJogo(null)
      return null
    } finally {
      setOcupado(false)
    }
  }

  const perguntarSeQuebrado = (r: RespostaAvanco, repetir: () => Promise<void>) => {
    if (!r.confirmar) return false
    // time quebrado: a decisao de entrar em campo assim e do usuario, e
    // ele precisa ver o estrago antes de tomar
    setPergunta({
      confirmar: { titulo: r.confirmar.titulo, texto: r.confirmar.texto, perigo: true },
      aoConfirmar: repetir,
      destino: r.confirmar.destino,
    })
    return true
  }

  // "Avancar semana": rapido, sem assistir; o resultado vem no cartao do Painel
  const avancar = (confirmar = false) =>
    comErro(async () => {
      setOcupado(true)
      setRecado(null)
      try {
        const r = await api.avancar(confirmar, false)
        if (perguntarSeQuebrado(r, () => avancar(true))) return
        tratarAvanco(r)
      } finally {
        setOcupado(false)
      }
    })

  // "Jogar": os jogos da semana ao vivo, cada um parando no intervalo (liga,
  // copa e estadual). Sem jogo meu na semana, vira um avanco comum
  const jogar = (confirmar = false) =>
    comErro(async () => {
      setOcupado(true)
      setRecado(null)
      try {
        const r = await api.avancar(confirmar, true)
        if (r.intervalo) {
          setPergunta(null)
          setJogo({ tipo: 'intervalo', dados: r.intervalo })
          return
        }
        if (perguntarSeQuebrado(r, () => jogar(true))) return
        if (r.partidas?.length) {
          setPergunta(null)
          setJogo({ tipo: 'inteiro', resposta: r })
          return
        }
        tratarAvanco(r)
      } finally {
        setOcupado(false)
      }
    })

  // "Ir para o jogo": pula as semanas sem jogo e para antes do proximo
  const irParaOJogo = () =>
    comErro(async () => {
      setOcupado(true)
      setRecado(null)
      try {
        const r = await api.ateOJogo()
        anunciarTitulos(r)
        if (r.plantao?.length) setPlantao(r.plantao)
        if (r.ondas_caos) setOndasCaos(r.ondas_caos)
        setConteudo({ tipo: 'painel', dados: r.painel })
        if (r.pendencia) setPendencia(r.pendencia)
        setRecado(r.recado)
      } finally {
        setOcupado(false)
      }
    })

  /**
   * Executa uma ação de tela. Se o servidor pedir confirmação, guarda a
   * pergunta e repete a mesma chamada com `confirmar` no sim — assim a conta
   * mostrada e a conta cobrada são sempre a mesma.
   */
  function despachar<T>(
    chamar: (confirmar: boolean) => Promise<RespostaAcao<T>>,
    aplicar: (dados: T) => void,
    aoDesfazer?: () => void,
  ) {
    const executar = (confirmar: boolean) =>
      comErro(async () => {
        setOcupado(true)
        setRecado(null)
        setDesfazer(null)
        try {
          const r = await chamar(confirmar)
          if (r.confirmar) {
            setPergunta({ confirmar: r.confirmar, aoConfirmar: () => executar(true) })
            return
          }
          setPergunta(null)
          if (r.tela) aplicar(r.tela)
          if (r.recado) setRecado(r.recado)
          if (r.desfazer && aoDesfazer) setDesfazer(() => aoDesfazer)
        } finally {
          setOcupado(false)
        }
      })
    return executar(false)
  }

  const agirElenco = (acao: AcaoElenco, ids: number[]) => {
    if (acao === 'vender') return setDialogoVitrine(ids)
    if (acao === 'ceder') return setDialogoCeder(ids)
    if (acao === 'renovar') {
      // um jogador: a mesa, para negociar; varios: a renovacao em lote
      if (ids.length > 1) return setDialogoRenovar(ids)
      return setMesa({ tipo: 'renovacao', id: ids[0] })
    }
    const rota = {
      tirar: api.tirarDaVitrine,
      rescindir: api.rescindir,
      opcao: api.exercerOpcao,
      chamar: api.chamarDeVolta,
    }[acao]
    despachar<TelaElenco>(
      (c) => rota(ids, c),
      (dados) => setConteudo({ tipo: 'elenco', dados }),
    )
  }

  const agirBase = (acao: AcaoBase, ids: number[]) => {
    const rota = acao === 'subir' ? api.subirDaBase : api.liberarDaBase
    despachar<TelaBase>(
      (c) => rota(ids, c),
      (dados) => setConteudo({ tipo: 'base', dados }),
    )
  }

  const investir = (id: string) =>
    despachar<TelaInfra>(
      (c) => api.investir(id, c),
      (dados) => setConteudo({ tipo: 'infra', dados }),
    )

  const agirEscalacao = (acao: AcaoEscalacao) => {
    const aplicar = (dados: TelaEscalacao) => setConteudo({ tipo: 'escalacao', dados })
    if (acao.tipo === 'auto') {
      comErro(async () => {
        setMudandoAuto(true)
        setRecado(null)
        try {
          const r = await api.definirAutoNaEscalacao(acao.ligada)
          aplicar(r.tela)
          if (r.mudou) {
            setRecado(acao.ligada
              ? 'Escalacao automatica ligada - o XI foi remontado.'
              : 'Escalacao manual ligada - voce responde pelo XI.')
          }
        } finally {
          setMudandoAuto(false)
        }
      })
      return
    }
    const chamar = () => {
      switch (acao.tipo) {
        case 'esquema':
          return api.mudarEsquema({
            formacao: acao.formacao,
            tatica: acao.tatica,
            contagem: acao.contagem,
          })
        case 'trocar':
          return api.trocarTitular(acao.titular, acao.reserva)
        case 'inverter':
          return api.inverterTitulares(acao.a, acao.b)
        case 'plano':
          return api.mudarPlano(acao.eixo, acao.valor)
        case 'plano-padrao':
          return api.planoPadrao()
        case 'condicional':
          return api.mudarCondicional(acao.condicao, acao.minuto, acao.tatica)
        case 'montar':
          return api.montarMelhor()
        case 'capitao':
          return api.capitaoNaEscalacao(acao.id)
        case 'intervalo':
          return api.preferenciaIntervalo(acao.ligado)
      }
    }
    despachar<TelaEscalacao>(chamar, aplicar, () =>
      despachar<TelaEscalacao>(() => api.desfazerEsquema(), aplicar),
    )
  }

  const agirTreino = (acao: AcaoTreino) => {
    const aplicar = (dados: TelaTreino) => setConteudo({ tipo: 'treino', dados })
    if (acao.tipo === 'regime') despachar<TelaTreino>(() => api.escolherRegime(acao.nome), aplicar)
    else if (acao.tipo === 'foco') despachar<TelaTreino>(() => api.alternarFoco(acao.ids), aplicar)
    else despachar<TelaTreino>(() => api.limparFoco(), aplicar)
  }

  const peneiraNaBase = (regiao: string | null, foco: string | null) =>
    despachar<TelaBase>(
      () => api.peneira(regiao, foco),
      (dados) => setConteudo({ tipo: 'base', dados }),
    )

  const candidatoNaBase = (cid: number, aceitar: boolean) =>
    despachar<TelaBase>(
      () => api.candidato(cid, aceitar),
      (dados) => setConteudo({ tipo: 'base', dados }),
    )

  const focoNaBase = (ids: number[]) =>
    despachar<TelaBase>(
      () => api.alternarFocoNaBase(ids),
      (dados) => setConteudo({ tipo: 'base', dados }),
    )

  const agirEstadio = (acao: AcaoEstadio) => {
    const aplicar = (dados: TelaEstadio) => setConteudo({ tipo: 'estadio', dados })
    if (acao.tipo === 'preco') despachar<TelaEstadio>(() => api.mudarPreco(acao.preco), aplicar)
    else despachar<TelaEstadio>((c) => api.contratarObra(acao.lugares, c), aplicar)
  }

  /** De onde veio a acao em lote do mercado, para a resposta trazer a mesma tela. */
  const origem = (): Origem =>
    conteudo?.tipo === 'mercado'
      ? { tela: 'mercado', aba: conteudo.dados.aba, filtros: conteudo.dados.filtros }
      : { tela: 'elenco' }

  /** Aplica a tela que voltou de uma acao do mercado: Elenco ou Mercado. */
  const aplicarVolta = (dados: unknown) => {
    const d = dados as TelaElenco | TelaMercado
    if ('aba' in d) setConteudo({ tipo: 'mercado', dados: d })
    else setConteudo({ tipo: 'elenco', dados: d })
  }

  const recarregarAtual = async () => {
    if (conteudo?.tipo === 'mercado') {
      return comErro(async () => {
        const r = await api.mercado(conteudo.dados.aba, conteudo.dados.filtros)
        setConteudo({ tipo: 'mercado', dados: r.tela })
      })
    }
    if (conteudo) await irPara(conteudo.tipo)
  }

  const agirMercado = (acao: AcaoMercado) => {
    const aplicar = (dados: TelaMercado) => setConteudo({ tipo: 'mercado', dados })
    switch (acao.tipo) {
      case 'buscar':
        return comErro(async () => {
          setOcupado(true)
          try {
            aplicar((await api.mercado(acao.aba, acao.filtros)).tela)
          } finally {
            setOcupado(false)
          }
        })
      case 'negociar':
        return setMesa({ tipo: acao.mesa, id: acao.id })
      case 'reprecificar':
        return setDialogoVitrine(acao.ids)
      case 'tirar':
        return despachar<unknown>(() => api.tirarDaVitrineMercado(acao.ids, origem()), aplicarVolta)
      case 'aceitar':
        return despachar<TelaMercado>((c) => api.aceitarPropostas(acao.itens, c), aplicar)
      case 'recusar':
        return despachar<TelaMercado>(() => api.recusarPropostas(acao.itens), aplicar)
      case 'contra':
        return despachar<TelaMercado>(() => api.contraproposta(acao.id, acao.clube_id, acao.valor), aplicar)
      case 'renovar':
        // o mesmo caminho do Elenco: varios vao para a renovacao em lote
        return agirElenco('renovar', acao.ids)
      case 'cancelar':
        return despachar<unknown>((c) => api.cancelarAgendadas(acao.indices, origem(), c), aplicarVolta)
      case 'observar':
        return comErro(async () => {
          setOcupado(true)
          try {
            const r = await api.observar(acao.id, acao.observar)
            if (conteudo?.tipo === 'mercado') {
              aplicar((await api.mercado(conteudo.dados.aba, conteudo.dados.filtros)).tela)
            }
            setRecado(r.recado)
          } finally {
            setOcupado(false)
          }
        })
    }
  }

  const fecharMesa = async (fechou: boolean, texto: string | null) => {
    setMesa(null)
    // o negocio mexeu em caixa, elenco e folha - e uma renovacao rompida mexe
    // na moral: a tela de tras se refaz. O recado vem depois, senao a recarga
    // (que limpa o recado da tela anterior) apagaria a noticia do negocio
    if (fechou || conteudo?.tipo === 'elenco') await recarregarAtual()
    if (texto) setRecado(texto)
  }

  const definirAuto = (ligada: boolean) =>
    comErro(async () => {
      setMudandoAuto(true)
      try {
        const r = await api.definirAuto(ligada)
        setConteudo({ tipo: 'painel', dados: r.painel })
        if (r.mudou) {
          setRecado(ligada
            ? 'Escalacao automatica ligada - o XI foi remontado.'
            : 'Escalacao manual ligada - voce responde pelo XI.')
        }
      } finally {
        setMudandoAuto(false)
      }
    })

  const salvar = () =>
    comErro(async () => {
      setSalvando(true)
      try {
        await api.salvar()
        setRecado('Jogo salvo.')
      } finally {
        setSalvando(false)
      }
    })

  // levar a carreira entre aparelhos: o save vira arquivo (gzip) e o arquivo vira save (D6)
  const exportarSave = (slot?: number) =>
    comErro(async () => {
      const r = await api.exportarSave(slot)
      // o helper de arquivo sai do pacote de entrada: so carrega quando alguem exporta ou importa
      ;(await import('./arquivoSave')).baixarSave(r)
      setRecado(`Save exportado: ${r.arquivo}`)
    })

  /** Confere (ou, com `confirmar`, grava) o arquivo num slot; null se o servidor recusou (o erro ja esta na tela). */
  const importarArquivo = async (dados: string, slot: number | undefined, confirmar: boolean) => {
    const achado: { r: RespostaImportar | null } = { r: null }
    await comErro(async () => {
      const r = await api.importarSave(dados, { slot, confirmar })
      if (r.slots) setSlots(r.slots)
      achado.r = r
    })
    return achado.r
  }

  // pelo menu do jogo: o arquivo troca a carreira aberta, depois de a tela perguntar
  const importarSave = (arquivo: File) =>
    comErro(async () => {
      const dados = await (await import('./arquivoSave')).lerSave(arquivo)
      const r = await api.importarSave(dados)
      if (!r.confirmar) return
      setPergunta({
        confirmar: r.confirmar,
        aoConfirmar: () =>
          comErro(async () => {
            setPergunta(null)
            setOcupado(true)
            try {
              const feito = await api.importarSave(dados, { confirmar: true })
              if (feito.slots) setSlots(feito.slots)
              setPendencia(feito.pendencia ?? null)
              setRecado('Save importado: esta carreira agora e a do arquivo.')
            } finally {
              setOcupado(false)
            }
            await irPara('painel')
          }),
      })
    })

  const abrirFicha = (id: number) =>
    comErro(async () => {
      setFicha((await api.ficha(id)).ficha)
    })

  const observarDaFicha = (id: number, observar: boolean) =>
    comErro(async () => {
      const r = await api.observar(id, observar)
      setFicha(r.ficha)
      setRecado(r.recado)
      if (conteudo?.tipo === 'mercado') {
        setConteudo({ tipo: 'mercado', dados: (await api.mercado(conteudo.dados.aba, conteudo.dados.filtros)).tela })
      }
    })

  const tornarCapitao = (id: number) =>
    comErro(async () => {
      const r = await api.capitao(id)
      setFicha(r.ficha)
      setRecado(r.recado)
      if (conteudo?.tipo === 'elenco') irPara('elenco')
    })

  // ---------------------------------------------------------- abas e atalhos
  // a ultima tela aberta em cada aba: sair para outra aba e voltar cai onde
  // se estava; tocar na aba em que ja se esta volta a primeira tela dela
  const ultimaDaAba = useRef<Record<string, string>>({})
  const telaAberta = conteudo?.tipo
  useEffect(() => {
    const aba = telaAberta ? abaDaTela(telaAberta) : undefined
    if (telaAberta && aba) ultimaDaAba.current[aba.id] = telaAberta
  }, [telaAberta])

  const irParaAba = (aba: Aba) => {
    if (!conteudo) return
    const destino = destinoDaAba(aba, conteudo.tipo, conteudo.dados.cabecalho.menu, ultimaDaAba.current)
    if (destino && destino !== conteudo.tipo) irPara(destino)
  }

  // Q e E andam de aba em aba, Espaco avanca (atalhos.ts)
  useAtalhos({
    ativo: situacao === 'pronto' && conteudo !== null,
    ocupado,
    aoTrocarAba: (passo) => {
      if (!conteudo) return
      const aba = abaVizinha(conteudo.tipo, passo, conteudo.dados.cabecalho.menu)
      if (aba) irParaAba(aba)
    },
    aoAvancar: () => avancar(false),
  })

  // --------------------------------------------------------------------- telas
  if (situacao === null) {
    return (
      <div className="centro-tela">
        <span className="carregando" role="status">
          {etapaMotor ? `abrindo o jogo: ${etapaMotor}…` : 'abrindo o jogo…'}
        </span>
        {MODO_NAVEGADOR && erro && <span className="erro">{erro}</span>}
      </div>
    )
  }

  if (situacao !== 'pronto' || !conteudo) {
    return (
      <Suspense fallback={null}>
        <Abertura
          situacao={situacao}
          clubes={clubes}
          versao={versao}
          slots={slots}
          config={config}
          erro={erro}
          ocupado={ocupado}
          aoAbrir={abrir}
          aoCriar={criar}
          aoApagar={apagarSlot}
          aoExportar={exportarSave}
          aoImportar={importarArquivo}
          aoEscolher={escolherClube}
          aoConfig={gravarConfig}
        />
      </Suspense>
    )
  }

  const cabecalho: Cabecalho = conteudo.dados.cabecalho

  return (
    <AbrirPartida.Provider value={abrirResultado}>
    <div className="app">
      {/* 1a parada de Tab; o hash e a rota das telas, entao o link nao navega: so passa o foco */}
      <a
        href="#conteudo-tela"
        className="so-leitor bt-acao pular"
        onClick={(e) => {
          e.preventDefault()
          document.getElementById('conteudo-tela')?.focus()
        }}
      >
        Pular para o conteúdo
      </a>
      <div className="conteudo">
        <BarraTopo
          cabecalho={cabecalho}
          aoAvancar={() => avancar(false)}
          aoJogar={() => jogar(false)}
          aoIrParaOJogo={irParaOJogo}
          aoSimular={() =>
            puxarSimular().then(
              () => setSimulando(true),
              () => setErro('Nao deu para abrir o Simular. Recarregue a pagina (F5): o jogo pode ter sido atualizado.'),
            )
          }
          avancando={ocupado}
          aoSalvar={salvar}
          aoMenu={voltarAoMenu}
          aoAjuda={abrirAjuda}
          salvando={salvando}
          momentos={config?.momentos ?? true}
          aoMomentos={(ligado) => gravarConfig({ momentos: ligado })}
          campo2d={config?.campo_2d ?? true}
          aoCampo2d={(ligado) => gravarConfig({ campo_2d: ligado })}
          aoExportar={() => exportarSave()}
          aoImportar={importarSave}
        />
        <AbasTopo
          menu={cabecalho.menu}
          atual={conteudo.tipo}
          acaoEspaco={cabecalho.acao}
          aoAba={irParaAba}
          aoTela={(id) => irPara(id)}
        />

        {falhaAoSalvar && (
          <div role="alert" className="recado-app erro aviso-save">
            <strong>O jogo nao esta sendo salvo.</strong> Confira o espaco em disco e se a pasta do jogo aceita
            gravacao, depois use Salvar no menu de tres pontos. Motivo: {falhaAoSalvar}
          </div>
        )}

        {(erro || recado) && (
          <div role={erro ? 'alert' : 'status'} className={erro ? 'recado-app erro' : 'recado-app'}>
            {erro ?? recado}
            {!erro && desfazer && (
              <button type="button" className="bt-fantasma bt-mini bt-desfazer" onClick={desfazer}>
                Desfazer
              </button>
            )}
          </div>
        )}

        <main id="conteudo-tela" className="conteudo" tabIndex={-1} hidden={!!jogo}>
        <Suspense fallback={null}>
        {conteudo.tipo === 'painel' && (
          <Painel
            dados={conteudo.dados}
            aoResponderProposta={responderProposta}
            aoDefinirAuto={definirAuto}
            mudandoAuto={mudandoAuto}
            aoIr={(destino) =>
              destino === 'resumo'
                ? comErro(async () => setResumo((await api.resumo()).resumo))
                : irPara(...(destino.split(':') as [string, string?]))
            }
            aoRenovar={(ids) => agirElenco('renovar', ids)}
            aoAvancar={() => avancar(false)}
            aoJogar={() => jogar(false)}
            ocupado={ocupado}
          />
        )}
        {conteudo.tipo === 'elenco' && (
          <Elenco
            tela={conteudo.dados}
            ocupado={ocupado}
            aoAbrirFicha={abrirFicha}
            aoAgir={agirElenco}
          />
        )}
        {conteudo.tipo === 'base' && (
          <Base
            tela={conteudo.dados}
            ocupado={ocupado}
            aoAbrirFicha={abrirFicha}
            aoAgir={agirBase}
            aoAlternarFoco={focoNaBase}
            aoPeneira={peneiraNaBase}
            aoCandidato={candidatoNaBase}
          />
        )}
        {conteudo.tipo === 'tabela' && (
          <Classificacao
            tela={conteudo.dados}
            ocupado={ocupado}
            aoTrocarTorneio={(alvo) => irPara('tabela', alvo)}
          />
        )}
        {conteudo.tipo === 'copas' && (
          <Competicoes tela={conteudo.dados} comAlvo={conteudo.comAlvo} ocupado={ocupado} aoTrocar={(alvo) => irPara('copas', alvo)} aoIrPara={(id) => irPara(id)} />
        )}
        {conteudo.tipo === 'financas' && (
          <Financas
            tela={conteudo.dados}
            ocupado={ocupado}
            aoAssinarPatrocinio={(espaco, indice) =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.assinarPatrocinio(espaco, indice)
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
            aoAssinarEquilibradas={() =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.assinarEquilibradas()
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
            aoMudarMensalidade={(valor) =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.definirMensalidade(valor)
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
            aoMudarBicho={(nivel) =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.definirBicho(nivel)
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
            aoTomarCredito={(valor, meses) =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.tomarCredito(valor, meses)
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
            aoQuitarCredito={() =>
              comErro(async () => {
                setOcupado(true)
                try {
                  const r = await api.quitarCredito()
                  setConteudo({ tipo: 'financas', dados: r.tela })
                  setRecado(r.recado)
                } finally {
                  setOcupado(false)
                }
              })
            }
          />
        )}
        {conteudo.tipo === 'infra' && (
          <Infra tela={conteudo.dados} ocupado={ocupado} aoInvestir={investir} />
        )}
        {conteudo.tipo === 'noticias' && <Noticias tela={conteudo.dados} />}
        {conteudo.tipo === 'calendario' && <Calendario tela={conteudo.dados} />}
        {conteudo.tipo === 'estatisticas' && (
          <Estatisticas tela={conteudo.dados} aoAbrirFicha={abrirFicha}
          aoTrocar={(alvo) => irPara('estatisticas', alvo)} />
        )}
        {conteudo.tipo === 'clube' && (
          <Clube tela={conteudo.dados} aoAbrirFicha={abrirFicha} aoTrocar={(id) => irPara('clube', String(id))} />
        )}
        {conteudo.tipo === 'carreira' && (
          <Carreira
            tela={conteudo.dados}
            ocupado={ocupado}
            aoPedirDemissao={pedirDemissao}
            aoResponderProposta={responderProposta}
          />
        )}
        {conteudo.tipo === 'escalacao' && (
          <Escalacao
            tela={conteudo.dados}
            ocupado={ocupado || mudandoAuto}
            mercadoPronto={cabecalho.menu.some((m) => m.id === 'mercado' && m.pronta)}
            aoAbrirFicha={abrirFicha}
            aoAgir={agirEscalacao}
            aoIr={(destino) => irPara(destino)}
          />
        )}
        {conteudo.tipo === 'treino' && (
          <Treino tela={conteudo.dados} ocupado={ocupado} aoAbrirFicha={abrirFicha} aoAgir={agirTreino} />
        )}
        {conteudo.tipo === 'mercado' && (
          <Mercado tela={conteudo.dados} ocupado={ocupado} aoAbrirFicha={abrirFicha} aoAgir={agirMercado} />
        )}
        {conteudo.tipo === 'estadio' && (
          <Estadio tela={conteudo.dados} ocupado={ocupado} aoAgir={agirEstadio} />
        )}
        </Suspense>
        </main>
        {jogo && (
          <JogoAoVivo
            modo={jogo}
            campo2d={config?.campo_2d ?? true}
            ocupado={ocupado}
            aoSegundoTempo={segundoTempo}
            key={jogoN}
            aoFechar={() => setJogo(null)}
            aoTerminar={(r) => {
              // outro jogo meu na semana: a tela recomeca no intervalo dele
              if (r.intervalo) {
                setJogo({ tipo: 'intervalo', dados: r.intervalo })
                setJogoN((n) => n + 1)
                return
              }
              tratarAvanco(r)
            }}
          />
        )}
      </div>

      {ficha && (
        <Suspense fallback={null}>
        <Ficha
          ficha={ficha}
          aoFechar={() => setFicha(null)}
          acoes={[
            ...(ficha.pode_observar
              ? [{ rotulo: ficha.observado ? 'Parar de observar' : 'Observar',
                   aoClicar: () => observarDaFicha(ficha.id, !ficha.observado) }]
              : []),
            ...((conteudo.tipo !== 'mercado' || conteudo.dados.aba === 'vitrine'
              ? ficha.pode_capitao
                ? [{ rotulo: 'Tornar capitao', aoClicar: () => tornarCapitao(ficha.id) }]
                : undefined
              : conteudo.dados.aba === 'emprestimo'
                ? [{ rotulo: 'Pegar emprestado', principal: true,
                     aoClicar: () => { setFicha(null); setMesa({ tipo: 'emprestimo', id: ficha.id }) } }]
                : [
                    ...(ficha.clube !== 'sem clube'
                      ? [{ rotulo: 'Pedir emprestado',
                           aoClicar: () => { setFicha(null); setMesa({ tipo: 'emprestimo', id: ficha.id }) } }]
                      : []),
                    { rotulo: ficha.clube === 'sem clube' ? 'Negociar contrato' : 'Negociar compra',
                      principal: true,
                      aoClicar: () => { setFicha(null); setMesa({ tipo: 'compra', id: ficha.id }) } },
                  ]) ?? []),
          ]}
        />
        </Suspense>
      )}

      {simulando && (
        <Suspense fallback={null}>
        <DialogoAvanco
          oculto={!!jogo}
          aoAbrirEscalacao={() => {
            setSimulando(false)
            irPara('escalacao')
          }}
          aoFechar={(houve, p, eventos, recado, ondas) => {
            setSimulando(false)
            if (p) setPendencia(p)
            if (eventos?.length) setPlantao(eventos)
            if (ondas) setOndasCaos(ondas)
            // o mundo andou: a tela de tras (e o topo) se refazem
            if (houve && conteudo) {
              if (conteudo.tipo === 'mercado') recarregarAtual()
              else irPara(conteudo.tipo)
            }
            // depois do irPara, que limpa o recado ao trocar de tela
            if (recado) setRecado(recado)
          }}
        />
        </Suspense>
      )}

      {mesa && <Mesa key={`${mesa.tipo}-${mesa.id}`} tipo={mesa.tipo} id={mesa.id} aoFechar={fecharMesa} />}

      {dialogoVitrine && (
        <DialogoVitrine
          ids={dialogoVitrine}
          ocupado={ocupado}
          aoFechar={() => setDialogoVitrine(null)}
          aoConfirmar={(precos) => {
            setDialogoVitrine(null)
            despachar<unknown>(() => api.porAVenda(precos, origem()), aplicarVolta)
          }}
        />
      )}

      {dialogoRenovar && (
        <DialogoRenovar
          ids={dialogoRenovar}
          ocupado={ocupado}
          aoFechar={() => setDialogoRenovar(null)}
          aoConfirmar={(anos) => {
            const ids = dialogoRenovar
            setDialogoRenovar(null)
            comErro(async () => {
              setOcupado(true)
              try {
                const r = await api.renovarLote(ids, anos)
                await recarregarAtual()
                setRecado(r.recado)
              } finally {
                setOcupado(false)
              }
            })
          }}
        />
      )}

      {dialogoCeder && (
        <DialogoCeder
          ids={dialogoCeder}
          ocupado={ocupado}
          aoFechar={() => setDialogoCeder(null)}
          aoConfirmar={(itens) => {
            setDialogoCeder(null)
            despachar<unknown>((c) => api.ceder(itens, origem(), c), aplicarVolta)
          }}
        />
      )}

      {pergunta && (
        <Confirmacao
          confirmar={pergunta.confirmar}
          destino={
            pergunta.destino && pergunta.destino !== conteudo.tipo
              ? (cabecalho.menu.find((m) => m.id === pergunta.destino)?.nome ?? pergunta.destino)
              : undefined
          }
          ocupado={ocupado}
          aoCancelar={() => setPergunta(null)}
          aoConfirmar={() => pergunta.aoConfirmar()}
          aoAbrirDestino={() => {
            const destino = pergunta.destino as string
            setPergunta(null)
            irPara(destino)
          }}
        />
      )}

      {resumo && (
        <Resumo
          resumo={resumo}
          rotuloFechar={
            pendencia ? 'Continuar' : resumo.previa ? 'Fechar' : `Comecar a pre-temporada ${resumo.temporada + 1}`
          }
          aoFechar={() => setResumo(null)}
        />
      )}

      <CamadaMomentos />

      {plantao.length > 0 && !resumo && (
        <Plantao eventos={plantao} ondas={ondasCaos} aoFechar={() => setPlantao([])} />
      )}

      {boasVindas && (
        <BoasVindas
          dados={boasVindas}
          aoFechar={() => setBoasVindas(null)}
          aoVerAjuda={() => {
            setBoasVindas(null)
            abrirAjuda()
          }}
        />
      )}

      {ajuda && <Ajuda ajuda={ajuda} aoFechar={() => setAjuda(null)} />}

      {pendencia && !resumo && (
        <JanelaPendencia
          pendencia={pendencia}
          ocupado={ocupado}
          aoEscolher={(id) =>
            comErro(async () => {
              const r = await api.escolherClube(id)
              setPendencia(r.pendencia ?? null)
              await irPara('painel')
              setRecado('Carreira segue: bem-vindo ao clube novo.')
            })
          }
          aoEncerrar={() =>
            comErro(async () => {
              const r = await api.encerrarCarreira()
              setPendencia(r.pendencia ?? null)
            })
          }
          aoNovaCarreira={() => {
            // volta ao menu: carreira nova passa pelo nome e pelas opcoes
            setPendencia(null)
            setSituacao('tem_save')
          }}
        />
      )}
    </div>
    </AbrirPartida.Provider>
  )
}
