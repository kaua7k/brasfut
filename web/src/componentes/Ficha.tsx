// A ficha do jogador.
//
// No tkinter era um bloco de texto de terminal com barras feitas de
// caractere. Aqui os mesmos julgamentos do motor vem em campos, entao a barra
// e barra de verdade e o numero fica legivel de relance.

import { useFocoInicial } from '../foco'
import { CartaFut } from './CartaFut'
import { seloCapitao, seloPos } from './Celulas'
import type { FichaJogador } from '../tipos'

interface Props {
  ficha: FichaJogador
  aoFechar: () => void
  /** Acoes que fazem sentido de onde a ficha foi aberta (ex.: Negociar, no
   *  Mercado). Sem isso o jogador fecha a ficha e tem que achar a linha de novo. */
  acoes?: { rotulo: string; principal?: boolean; aoClicar: () => void }[]
}

function estadoDaBarra(valor: number) {
  if (valor >= 65) return 'ok'
  if (valor >= 45) return 'atencao'
  return 'critico'
}

export function Ficha({ ficha, aoFechar, acoes }: Props) {
  const caixa = useFocoInicial()
  return (
    <div
      className="fundo-modal"
      role="dialog"
      aria-modal="true"
      aria-label={`Ficha de ${ficha.nome}`}
      onClick={aoFechar}
      onKeyDown={(e) => e.key === 'Escape' && aoFechar()}
    >
      <div className="modal modal-ficha" ref={caixa} tabIndex={-1} onClick={(e) => e.stopPropagation()}>
        <div className="ficha-topo">
          <CartaFut
            tamanho="grande"
            nome={ficha.nome}
            overall={ficha.ovr}
            posicao={ficha.pos}
            idade={ficha.idade}
            pais={ficha.pais}
            potencial={ficha.teto}
            fisico={ficha.cond}
            clube={ficha.clube}
          />
          <div className="encolhe">
            <h2>
              {ficha.nome}
              {ficha.capitao && seloCapitao()}
            </h2>
            <div className="ficha-chips">
              {seloPos(ficha.pos)}
              <span className="chip-ficha">{ficha.idade} anos</span>
              <span className="chip-ficha">{ficha.clube}</span>
              <span className="chip-ficha">joga {ficha.papel}</span>
            </div>
            <div className="sub txt-fraco txt-p">{ficha.posicao_nome}</div>
          </div>
        </div>

        {ficha.situacao && <div className="ficha-aviso">{ficha.situacao}</div>}

        <div className="painel-titulo mb-2">Leitura do olheiro</div>
        <div className="ficha-olheiro">{ficha.olheiro}</div>

        <ul className="ficha-notas">
          {ficha.notas.map((n, i) => (
            <li key={i}>{n}</li>
          ))}
        </ul>

        <div className="ficha-barras">
          {ficha.barras.map((b) => (
            <div className="ficha-barra" key={b.nome}>
              <div className="ficha-barra-topo">
                <span>{b.nome}</span>
                <strong>{b.valor}</strong>
              </div>
              <div className="barra">
                <div className={estadoDaBarra(b.valor)} style={{ width: `${b.valor}%` }} />
              </div>
            </div>
          ))}
        </div>

        <div className="painel-titulo mb-2">Contrato</div>
        <div className="ficha-contrato">
          <div className="cx">
            <div className={`n${ficha.contrato.anos <= 1 ? ' critico' : ''}`}>{ficha.contrato.anos}</div>
            <div className="r">{ficha.contrato.anos === 1 ? 'ano restante' : 'anos restantes'}</div>
          </div>
          <div className="cx">
            <div className="n menor">{ficha.contrato.salario}</div>
            <div className="r">salário por mês</div>
          </div>
          <div className="cx">
            <div className="n menor">{ficha.contrato.valor}</div>
            <div className="r">valor de mercado</div>
          </div>
        </div>

        {ficha.moral_causas.length > 0 && (
          <>
            <div className="painel-titulo mt-3 mb-2">Por que a moral está assim</div>
            <ul className="mb-3 txt-p ficha-causas">
              {ficha.moral_causas.map((c, k) => (
                <li key={k}>
                  <span className={`txt-${c.estado}`}>{c.texto}</span>{' '}
                  <span className="txt-fraco">· {c.quando}</span>
                </li>
              ))}
            </ul>
          </>
        )}

        <div className="painel-titulo mt-1 mb-2">Temporada</div>
        <div className="ficha-numeros">
          <div className="cx"><div className="n">{ficha.temporada.j}</div><div className="r">jogos</div></div>
          <div className="cx"><div className="n">{ficha.temporada.g}</div><div className="r">gols</div></div>
          <div className="cx"><div className="n">{ficha.temporada.a}</div><div className="r">assist.</div></div>
          <div className="cx"><div className="n">{ficha.temporada.ca}</div><div className="r">amarelos</div></div>
          <div className="cx"><div className="n">{ficha.temporada.cv}</div><div className="r">vermelhos</div></div>
        </div>

        <div className="painel-titulo mt-3 mb-2">Carreira</div>
        <div className="ficha-numeros">
          <div className="cx"><div className="n">{ficha.carreira.j}</div><div className="r">jogos</div></div>
          <div className="cx"><div className="n">{ficha.carreira.g}</div><div className="r">gols</div></div>
          <div className="cx"><div className="n">{ficha.carreira.tit}</div><div className="r">como titular</div></div>
        </div>

        {ficha.premios.length > 0 && (
          <>
            <div className="painel-titulo mt-3 mb-2">Prêmios</div>
            <ul className="mb-0 txt-p">
              {ficha.premios.map((p) => (
                <li key={p}>{p}</li>
              ))}
            </ul>
          </>
        )}

        {ficha.convocacoes && (
          <>
            <div className="painel-titulo mt-3 mb-2">Seleção</div>
            <p className="mb-1 txt-p">
              {ficha.convocacoes.agora && (
                <span className="txt-atencao">Convocado pelo {ficha.convocacoes.agora} nesta semana. </span>
              )}
              {ficha.convocacoes.resumo}
            </p>
            <ul className="mb-0 txt-p">
              {ficha.convocacoes.lista.map((c) => (
                <li key={c}>{c}</li>
              ))}
            </ul>
          </>
        )}

        {ficha.contrato.emprestado_aqui && (
          <p className="mt-3 mb-0 txt-atencao txt-p">
            Está emprestado aqui: pagamos {ficha.contrato.emp_pct}% do salário e o passe não é nosso.
          </p>
        )}

        <div className="modal-acoes mt-4">
          {acoes?.map((a) => (
            <button
              key={a.rotulo}
              type="button"
              className={a.principal ? 'bt-acao' : 'bt-fantasma'}
              onClick={a.aoClicar}
            >
              {a.rotulo}
            </button>
          ))}
          <button type="button" className={acoes?.length ? 'bt-fantasma' : 'bt-acao'} onClick={aoFechar}>
            Fechar
          </button>
        </div>
      </div>
    </div>
  )
}
