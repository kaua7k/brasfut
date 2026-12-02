// O cabecalho: o clube, onde o ano esta, o dinheiro, a diretoria e a acao da
// semana. As abas das telas moram logo abaixo (AbasTopo.tsx).
//
// A mesma regra da janela tkinter: so a acao da semana fica aqui; Salvar,
// Ajuda e Menu principal vivem no botao de tres pontos (MenuJogo.tsx). No
// celular a acao desce para uma barra presa no pe da tela (telas-casca.css).

import { porque, AGUARDE } from '../motivo'
import { IconeSeta } from '../icones'
import { Escudo } from './Escudo'
import { MenuJogo } from './MenuJogo'
import type { Cabecalho, ConfiancaTopo } from '../tipos'

interface Props {
  cabecalho: Cabecalho
  aoAvancar: () => void
  /** o jogo da semana ao vivo (liga para no intervalo) */
  aoJogar: () => void
  /** pula as semanas sem jogo e para antes do proximo */
  aoIrParaOJogo: () => void
  /** Abre o painel de ritmos: jogo a jogo, mes, janela, temporada. */
  aoSimular: () => void
  avancando: boolean
  aoSalvar: () => void
  /** salva e volta ao menu principal (trocar de slot) */
  aoMenu: () => void
  aoAjuda: () => void
  salvando: boolean
  momentos: boolean
  aoMomentos: (ligado: boolean) => void
  campo2d: boolean
  aoCampo2d: (ligado: boolean) => void
  aoExportar: () => void
  aoImportar: (arquivo: File) => void
}

/** A confianca da diretoria: o numero na cor do estado e a seta da tendencia. */
function ChipDiretoria({ conf }: { conf: ConfiancaTopo }) {
  const sobe = conf.tendencia > 0
  const cai = conf.tendencia < 0
  const rumo = sobe ? 'subiu' : cai ? 'caiu' : 'ficou igual'
  const detalhe = `Confiança da diretoria: ${conf.valor} (${conf.fala}). Nas últimas 4 semanas ${rumo}${
    conf.tendencia !== 0 ? ` ${Math.abs(conf.tendencia)}` : ''
  }.`
  return (
    <div className="chip chip-diretoria" title={detalhe}>
      <span className="rotulo">Diretoria</span>
      <span className={`valor estado-${conf.estado}`}>
        {conf.valor}
        <span className={`tendencia ${sobe ? 'sobe' : cai ? 'cai' : 'estavel'}`}>
          <span className="tendencia-seta" aria-hidden="true" />
          {conf.tendencia !== 0 && <span aria-hidden="true">{Math.abs(conf.tendencia)}</span>}
        </span>
        <span className="so-leitor">{`, ${rumo} nas últimas 4 semanas`}</span>
      </span>
    </div>
  )
}

export function BarraTopo({ cabecalho, aoAvancar, aoJogar, aoIrParaOJogo, aoSimular, avancando, aoSalvar, aoMenu, aoAjuda, salvando, momentos, aoMomentos, campo2d, aoCampo2d, aoExportar, aoImportar }: Props) {
  // durante a temporada o botao principal e o do jogo, como no Brasfoot: com
  // jogo na semana ele e "Jogar" (ao vivo); sem, "Ir para o jogo" pula ate ele.
  // Avancar semana fica ao lado, para quem quer andar rapido sem assistir.
  const emTemporada = cabecalho.fase === 'liga' || cabecalho.fase === 'estadual'
  const jogo = cabecalho.jogo_semana
  return (
    <header className="topo">
      <Escudo nome={cabecalho.clube} tamanho={40} />
      {/* o nome e o subtitulo cedem espaco (com reticencias) antes dos chips e
          do botao: o botao da acao nunca pode sair da tela */}
      <div className="topo-titulo">
        <h1>{cabecalho.clube}</h1>
        <div className="topo-sub">
          {cabecalho.liga && <span className="topo-liga">{cabecalho.liga} · </span>}
          {cabecalho.quando || cabecalho.subtitulo}
        </div>
      </div>

      <div className="espaco" />

      {cabecalho.chips.map((chip) => (
        <div className={`chip chip-${chip.label.split("/")[0].toLowerCase()}`} key={chip.label}>
          <span className="rotulo">{chip.label}</span>
          <span className={`valor${chip.estado === 'critico' ? ' critico' : ''}`}>{chip.valor}</span>
        </div>
      ))}
      {cabecalho.confianca && <ChipDiretoria conf={cabecalho.confianca} />}

      <div className="topo-acoes">
        <button
          type="button"
          className="bt-fantasma bt-simular"
          onClick={aoSimular}
          title={porque([[avancando, AGUARDE]], 'Jogo a jogo, 1 mes, ate a janela ou a temporada toda')}
          disabled={avancando}
        >
          Simular…
        </button>
        {emTemporada && (
          <button
            type="button"
            className="bt-fantasma bt-semana"
            onClick={aoAvancar}
            title={porque([[avancando, AGUARDE]], 'Joga a semana sem assistir: o resultado vem no Painel (atalho: Espaço)')}
            disabled={avancando}
          >
            {cabecalho.acao}
          </button>
        )}
        {emTemporada ? (
          <button
            type="button"
            className="bt-acao bt-jogo"
            onClick={jogo ? aoJogar : aoIrParaOJogo}
            title={porque([[avancando, AGUARDE]],
              jogo ? 'Assistir ao jogo ao vivo e mexer no intervalo' : 'Pula as semanas sem jogo do seu time e para antes dele')}
            disabled={avancando}
          >
            <span className="bt-jogo-textos">
              <span>{avancando ? 'Processando…' : jogo ? 'Jogar' : 'Ir para o jogo'}</span>
              {jogo && !avancando && (
                <span className="bt-jogo-sub">
                  {jogo.adversario ? `${jogo.em_casa === false ? 'em ' : 'x '}${jogo.adversario}` : jogo.competicao}
                </span>
              )}
            </span>
            <IconeSeta />
          </button>
        ) : (
          <button type="button" className="bt-acao" onClick={aoAvancar} title={porque([[avancando, AGUARDE]], 'Atalho: Espaço')}
          disabled={avancando}>
            {avancando ? 'Processando…' : cabecalho.acao}
            <IconeSeta />
          </button>
        )}
      </div>
      <MenuJogo
        aoSalvar={aoSalvar}
        aoMenu={aoMenu}
        aoAjuda={aoAjuda}
        salvando={salvando}
        momentos={momentos}
        aoMomentos={aoMomentos}
        campo2d={campo2d}
        aoCampo2d={aoCampo2d}
        aoExportar={aoExportar}
        aoImportar={aoImportar}
      />
    </header>
  )
}
