// A Central com dado de exemplo, so em desenvolvimento (vitrine.html?ver=central&caso=...).
// Casos: serie (liga), liberta (mata-mata com 3 jogos e cansados), grupos, mosaico.

import { Painel } from './telas/Painel'
import type { DadosPainel, JogoDaSemana } from './tipos'

const nomes = ['Botafogo', 'Flamengo', 'Palmeiras', 'Fortaleza', 'Sao Paulo', 'Racing', 'Penarol', 'Gremio']

const jogador = (i: number, x: number, y: number, vaga: string, estado: string, cond: number) => ({
  id: i, nome: `Jogador ${i}`, curto: `J. ${i}`, iniciais: 'JJ', pos: vaga, vaga, improvisado: false, afinidade: 100,
  ovr: 70 + i, cond, estado, obs: estado === 'ok' ? '' : 'custa rendimento', x, y, numero: i, capitao: false,
})

const jogo = (over: Partial<JogoDaSemana>): JogoDaSemana => ({
  competicao_chave: 'serie-a', competicao_formato: 'pontos', competicao: 'Brasileirao Serie A', fase: 'Rodada 12 de 38',
  fase_n: null, fase_total: null, mando: 'casa', adversario_id: 2, adversario: 'Flamengo', perna: null, agregado: null,
  espera: null, premio_fase: null, proxima_fase: null, final: false, grupo: null,
  forma_adversario: [], classico: false, estadio: { nome: 'Maracana', capacidade: 78838, neutro: false }, poupar: false,
  em_jogo: { vitoria: 2, empate: 3, derrota: 5, atual: 3, pontos: { atual: 24, vitoria: 27, empate: 25, derrota: 24 }, vagas: 4, vagas_rotulo: 'G4' },
  ...over,
})

function dados(caso: string): DadosPainel {
  const jogos: JogoDaSemana[] =
    caso === 'serie' ? [jogo({})]
    : caso === 'grupos' ? [jogo({
        competicao_chave: 'libertadores', competicao_formato: 'grupos', competicao: 'Libertadores', fase: 'Grupo F, rodada 3 de 6', em_jogo: null, adversario: 'Racing',
        grupo: { nome: 'Grupo F', vagas: 2, linhas: [
          { pos: 1, clube: 'Botafogo', p: 7, j: 3, sg: 4, eu: true, zona: 'alta' }, { pos: 2, clube: 'Racing', p: 5, j: 3, sg: 1, eu: false, zona: 'alta' },
          { pos: 3, clube: 'Penarol', p: 3, j: 3, sg: -2, eu: false, zona: '' }, { pos: 4, clube: 'Nacional', p: 1, j: 3, sg: -3, eu: false, zona: '' }] },
      })]
    : caso === 'liberta' ? [
        jogo({ competicao_chave: 'libertadores', competicao_formato: 'mata-mata', competicao: 'Libertadores', fase: 'Oitavas de final', em_jogo: null, adversario: 'Racing', perna: 'ida', agregado: [0, 0],
          premio_fase: 7200000, espera: ['Palmeiras'], proxima_fase: { nome: 'Quartas', semana: 27 } }),
        jogo({ competicao_chave: 'libertadores', competicao_formato: 'mata-mata', competicao: 'Libertadores', fase: 'Oitavas de final', em_jogo: null, adversario: 'Racing', mando: 'fora', perna: 'volta', agregado: [0, 0] }),
        jogo({ adversario: 'Gremio', fase: 'Rodada 22 de 38' })]
    : []
  const linhas = nomes.map((n, i) => ({ pos: i + 1, clube: n, j: 11, sg: 9 - i * 2, v: 8 - i, pts: 27 - i * 2, eu: i === 0, zona: i < 4 ? 'alta' : '', zona_texto: i < 4 ? 'G4' : null }))
  return {
    cabecalho: {
      clube: 'Botafogo', quando: 'Temporada 2026 · semana 12 de 38', menu: [],
      chips: [{ label: 'Caixa', valor: 'R$ 30,9 mi' }, { label: 'Folha/mes', valor: 'R$ 3,8 mi' }, { label: 'Diretoria', valor: '72', estado: 'ok' }],
    },
    prontidao: { estado: 'ok', titulo: 'Time pronto', detalhe: '', acao: null },
    proximo: { tipo: caso === 'mosaico' ? 'folga' : 'jogo', adversario: caso === 'mosaico' ? 'semana livre' : 'Flamengo', legenda: 'Serie A · rodada 12', em_casa: caso === 'mosaico' ? null : true, extras: 0,
      ataque: { meu: 71, dele: 68 }, defesa: { meu: 69, dele: 72 }, estilo: { nome: 'Pressao alta', desc: 'sufoca a saida', tatica: 'ofensivo' } },
    escalacao: { formacao: '4-3-3', tatica: 'Equilibrado', auto: true, estado: 'ok', vagas_abertas: 0, jogadores: [
      jogador(1, 8, 50, 'GOL', 'ok', 95), jogador(2, 24, 18, 'LAT', 'ok', 90), jogador(3, 22, 40, 'ZAG', 'ok', 90), jogador(4, 22, 60, 'ZAG', 'ok', 88), jogador(5, 24, 82, 'LAT', 'ok', 92),
      jogador(6, 46, 28, 'VOL', 'ok', 80), jogador(7, 42, 50, 'MEI', 'atencao', 64), jogador(8, 46, 72, 'MEI', 'ok', 85), jogador(9, 72, 22, 'ATA', 'ok', 90), jogador(10, 78, 50, 'ATA', 'ok', 93), jogador(11, 72, 78, 'ATA', 'ok', 88)] },
    objetivo: { texto: 'terminar no G4', pos: 3, total: 20, alvo: 4, comecou: true, estado: 'ok', diretoria: 'tranquila', folga: 1, progresso: 80, marca: 70,
      confianca: { valor: 72, estado: 'ok', fala: '', aviso: false, tendencia: 6, limite_aviso: 30, limite_demissao: 15, causas: [] } },
    tabela: { competicao_chave: 'serie-a', competicao_formato: 'pontos', titulo: 'Serie A', vazio: null, linhas },
    destaques: [{ id: 9, nome: 'Arthur Cabral', iniciais: 'AC', pos: 'ATA', ovr: 78, g: 7, a: 2, idade: 27, pais: 'BRA', teto: '78-82', cond: 96 }],
    resultados: { placares: [], forma: ['V', 'V', 'E', 'D', 'V'].map((letra) => ({ letra, descricao: letra })) as never, alerta: null, partidas: [] },
    noticias: [{ texto: 'Cabral marca duas vezes', estado: 'ok', quando: 'semana 11', competicao_chave: 'serie-a' }, { texto: 'Diretoria aprova a reforma', estado: 'neutro', quando: 'semana 10', competicao_chave: null }],
    mundo: [],
    jogos_semana: jogos,
    cansados: caso === 'liberta' ? [
      { id: 7, nome: 'Edenilson', curto: 'Edenilson', iniciais: 'E', pos: 'MEI', vaga: 'MEI', cond: 58 },
      { id: 5, nome: 'Alex Telles', curto: 'A. Telles', iniciais: 'AT', pos: 'LAT', vaga: 'LAT', cond: 64 },
      { id: 6, nome: 'Allan', curto: 'Allan', iniciais: 'A', pos: 'VOL', vaga: 'VOL', cond: 66 }] : [],
    contratos: null, propostas_jogadores: null, propostas_emprego: [], patrocinio_vago: null, selecao: null,
  } as unknown as DadosPainel
}

export function CentralDeExemplo({ caso }: { caso: string }) {
  const nada = () => {}
  return (
    <div className="app vit-central">
      <div className="conteudo">
        <Painel
          dados={dados(caso)}
          aoDefinirAuto={nada}
          mudandoAuto={false}
          aoIr={nada}
          aoRenovar={nada}
          aoResponderProposta={nada}
          aoAvancar={nada}
          aoJogar={nada}
          ocupado={false}
        />
      </div>
    </div>
  )
}
