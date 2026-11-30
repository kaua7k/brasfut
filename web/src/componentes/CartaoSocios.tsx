// O cartão dos sócios-torcedores: quantos são, por que sobem ou caem, e o preço
// da mensalidade.
//
// A prévia do preço não vai ao servidor: o motor manda a `curva` (sete pontos
// entre o mínimo e o máximo, com o alvo de sócios e a receita de cada um) e a
// tela só interpola entre eles. Quem aplica e prende na faixa é o servidor.

import { useEffect, useState } from 'react'
import { dinheiro } from '../formato'
import { AGUARDE, porque } from '../motivo'
import type { Socios } from '../tipos'

interface Props {
  socios: Socios
  ocupado: boolean
  aoAplicar: (valor: number) => void
}

const milhar = (n: number) => Math.round(n).toLocaleString('pt-BR')
const comSinal = (n: number) => (n > 0 ? `+${milhar(n)}` : n < 0 ? `-${milhar(-n)}` : '0')

/** O valor de `chave` na curva para um preço qualquer, interpolando entre os dois pontos vizinhos. */
export function naCurva(curva: Socios['curva'], preco: number, chave: 'alvo' | 'receita_mes'): number {
  if (curva.length === 0) return 0
  if (preco <= curva[0].mensalidade) return curva[0][chave]
  for (let i = 1; i < curva.length; i++) {
    const a = curva[i - 1]
    const b = curva[i]
    if (preco <= b.mensalidade) {
      const t = (preco - a.mensalidade) / Math.max(1, b.mensalidade - a.mensalidade)
      return a[chave] + (b[chave] - a[chave]) * t
    }
  }
  return curva[curva.length - 1][chave]
}

const TENDENCIA = {
  sobe: { texto: 'tende a subir', tom: 'ok' },
  cai: { texto: 'tende a cair', tom: 'critico' },
  estavel: { texto: 'estável', tom: 'neutro' },
} as const

/** Os últimos meses do número de sócios, em uma linha só. */
function Historico({ pontos }: { pontos: Socios['historico'] }) {
  if (pontos.length < 2) return null
  const valores = pontos.map((p) => p[1])
  const menor = Math.min(...valores)
  const maior = Math.max(...valores)
  const faixa = Math.max(1, maior - menor)
  const linha = pontos
    .map((p, i) => `${(i / (pontos.length - 1)) * 100},${28 - ((p[1] - menor) / faixa) * 24}`)
    .join(' ')
  return (
    <div className="socios-historico">
      <svg viewBox="0 0 100 32" preserveAspectRatio="none" role="img" aria-label={`Sócios nas últimas ${pontos.length} semanas, de ${milhar(valores[0])} a ${milhar(valores[valores.length - 1])}`}>
        <polyline points={linha} vectorEffect="non-scaling-stroke" />
      </svg>
      <span className="tag-fraco">últimas {pontos.length} semanas</span>
    </div>
  )
}

export function CartaoSocios({ socios: s, ocupado, aoAplicar }: Props) {
  const [texto, setTexto] = useState(String(s.mensalidade))

  // a tela voltou do servidor com a mensalidade valendo: o campo segue ela
  useEffect(() => {
    setTexto(String(s.mensalidade))
  }, [s.mensalidade])

  const digitado = Number.parseInt(texto, 10)
  const valido = Number.isFinite(digitado) && digitado >= s.min && digitado <= s.max
  const preco = valido ? digitado : s.mensalidade
  const posicao = Number.isFinite(digitado) ? Math.min(s.max, Math.max(s.min, digitado)) : s.mensalidade

  // a prévia usa o alvo da curva (quase linear entre os pontos) vezes o preço
  // digitado; sem mudança, mostra os números exatos do motor
  const alvoNovo = preco === s.mensalidade ? s.alvo : naCurva(s.curva, preco, 'alvo')
  const receitaNova = alvoNovo * preco
  const receitaNoAlvoHoje = s.alvo * s.mensalidade
  const mudou = valido && preco !== s.mensalidade
  const sobe = preco > s.mensalidade
  const melhor = s.curva.reduce((m, p) => (p.receita_mes > m.receita_mes ? p : m), s.curva[0])
  const maiorReceita = Math.max(1, ...s.curva.map((p) => p.receita_mes))
  // a barra do preço digitado: a exata, ou as duas vizinhas quando cai entre dois pontos
  const marcada = (p: Socios['curva'][number], i: number) => {
    if (s.curva.some((q) => q.mensalidade === preco)) return p.mensalidade === preco
    const prox = s.curva[i + 1]
    const ant = s.curva[i - 1]
    return (p.mensalidade < preco && !!prox && prox.mensalidade > preco) || (p.mensalidade > preco && !!ant && ant.mensalidade < preco)
  }
  const t = TENDENCIA[s.tendencia]
  const vsReferencia = s.referencia > 0 ? Math.round((preco / s.referencia - 1) * 100) : 0

  return (
    <section className="painel enxuto socios" aria-label="Sócios-torcedores">
      <div className="painel-titulo">Sócios-torcedores</div>

      <div className="socios-topo">
        <div>
          <div className="socios-numero">{milhar(s.numero)}</div>
          <div className="tag-fraco">
            <span className={s.variacao_4sem > 0 ? 'tag-ok' : s.variacao_4sem < 0 ? 'tag-critico' : ''}>
              {comSinal(s.variacao_4sem)}
            </span>{' '}
            em 4 semanas
          </div>
        </div>
        <div className="socios-resumo">
          <span className={`socios-tendencia ${t.tom}`}>{t.texto}</span>
          <span className="tag-fraco">
            alvo {milhar(s.alvo)} · rende {dinheiro(s.receita_mes)} por mês
          </span>
        </div>
      </div>

      {s.causas.length > 0 && (
        <ul className="socios-causas">
          {s.causas.map((c) => (
            <li key={c}>{c}</li>
          ))}
        </ul>
      )}

      <form
        className="socios-form"
        onSubmit={(e) => {
          e.preventDefault()
          if (mudou) aoAplicar(preco)
        }}
      >
        <div className="socios-preco-cab">
          <span className="painel-titulo">Mensalidade</span>
          <span className="tag-fraco">
            referência R$ {s.referencia} · vale de R$ {s.min} a R$ {s.max}
          </span>
        </div>
        <div className="linha-form">
          <label className="campo-rotulo">
            Valor por mês (R$)
            <input
              className="seletor entrada"
              inputMode="numeric"
              value={texto}
              onChange={(e) => setTexto(e.target.value.replace(/\D/g, ''))}
              aria-invalid={!valido}
            />
          </label>
          <input
            type="range"
            className="estadio-deslizante"
            aria-label="Mensalidade do sócio"
            min={s.min}
            max={s.max}
            value={posicao}
            onChange={(e) => setTexto(e.target.value)}
          />
          <button
            type="submit"
            className="bt-acao bt-media"
            title={porque([[ocupado, AGUARDE], [!valido, 'Valor fora da faixa permitida'], [preco === s.mensalidade, 'Essa já é a mensalidade atual']])}
            disabled={ocupado || !mudou}
          >
            Aplicar
          </button>
        </div>
        {!valido && texto !== '' && (
          <div className="linha-critica txt-p">
            fora do limite de R$ {s.min} a R$ {s.max}
          </div>
        )}

        <div className="socios-previa" aria-live="polite">
          <div>
            <span className="tag-fraco">sócios no alvo</span>
            <strong>{milhar(alvoNovo)}</strong>
            <span className="tag-fraco">{comSinal(alvoNovo - s.numero)} que hoje ({milhar(s.numero)})</span>
          </div>
          <div>
            <span className="tag-fraco">receita por mês, no alvo</span>
            <strong>{dinheiro(receitaNova)}</strong>
            <span className="tag-fraco">
              {mudou ? `${receitaNova >= receitaNoAlvoHoje ? '+' : '-'}${dinheiro(Math.abs(receitaNova - receitaNoAlvoHoje))} que o preço atual` : 'com o preço atual'}
            </span>
          </div>
          <div>
            <span className="tag-fraco">contra a referência</span>
            <strong>{vsReferencia > 0 ? `+${vsReferencia}%` : `${vsReferencia}%`}</strong>
            <span className="tag-fraco">R$ {preco} por sócio</span>
          </div>
        </div>

        {mudou && sobe && (
          <p className="socios-aviso">
            Subir a mensalidade tira na hora metade dos sócios que passariam a sair. O resto vai saindo semana a
            semana, e baixar de novo não traz ninguém de volta de uma vez.
          </p>
        )}
      </form>

      <div className="socios-curva" role="img" aria-label="Receita mensal para cada preço da faixa">
        {s.curva.map((p, i) => {
          return (
            <div key={p.mensalidade} className={`socios-coluna${marcada(p, i) ? ' aqui' : ''}${p === melhor ? ' melhor' : ''}`}>
              <i style={{ height: `${Math.max(4, (p.receita_mes / maiorReceita) * 100)}%` }} />
              <span>R$ {p.mensalidade}</span>
            </div>
          )
        })}
      </div>
      <p className="tag-fraco socios-curva-nota">
        Receita mensal em cada preço, já contando quem sai. A mais alta é a de R$ {melhor.mensalidade}, mas o
        número só chega ao alvo aos poucos, semana a semana (sai mais depressa do que entra).
      </p>

      <Historico pontos={s.historico} />
    </section>
  )
}
