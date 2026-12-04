# -*- coding: utf-8 -*-
"""Nomes com acento na tela, sem tocar no motor nem no save.

O motor escreve sem acento ("Sao Paulo", "Gremio", "Maracana"): os nomes sao CHAVE de ELENCOS_EMBUTIDOS, HISTORIA, ESCUDOS e
SITUACAO_2026, e estao dentro do save. Trocar isso quebraria tudo. Aqui fica so a camada de exibicao: `despachar` (api/rotas.py,
o ponto por onde passam a web e o celular) passa o que sai de cada rota por `exibir`, que troca o nome ASCII pelo nome com acento
em TODO texto que a tela recebe (nome do clube em tabela, noticia, relato, manchete, ficha, titulo de tela), inclusive no que o
motor monta com c["nome"] direto e no que ja esta gravado em save antigo.

O que entra no mapa: clubes brasileiros (os 80 do jogo e uns poucos de fora que aparecem em historia), estadios brasileiros, nomes
de competicao e os titulos/rotulos de tela. O que fica de fora de proposito: nome de jogador (area do Mosaico: "Junior" e
"Brazao" tem de ficar como vem), clube e estadio estrangeiro, e frase inteira do motor (a acentuacao de texto corrido e outra
passagem). So entra texto que o motor/a API manda para a tela: chave, id e o que a tela envia de volta nao mudam.
"""

import re

# ---- clubes brasileiros (chave = nome do motor, valor = como a torcida escreve)
CLUBES = {
    "Sao Paulo": "São Paulo", "Gremio": "Grêmio", "Atletico-MG": "Atlético-MG", "Atletico-GO": "Atlético-GO",
    "Vitoria": "Vitória", "Ceara": "Ceará", "Goias": "Goiás", "Cuiaba": "Cuiabá", "Criciuma": "Criciúma",
    "Nautico": "Náutico", "Avai": "Avaí", "Maringa": "Maringá", "Ferroviaria": "Ferroviária",
    "Ferroviario": "Ferroviário", "Operario-PR": "Operário-PR", "Sao Bernardo": "São Bernardo",
    "America-MG": "América-MG", "America-RN": "América-RN", "Confianca": "Confiança",
    "Sampaio Correa": "Sampaio Corrêa", "Retro": "Retrô", "Nova Iguacu": "Nova Iguaçu",
    "Marcilio Dias": "Marcílio Dias", "Aguia de Maraba": "Águia de Marabá", "Sao Jose-RS": "São José-RS",
    "Anapolis": "Anápolis", "Maranhao": "Maranhão", "Uberlandia": "Uberlândia", "Sao Caetano": "São Caetano",
    "Sao Raimundo": "São Raimundo",
}

# ---- estadios brasileiros (os do CLUBES_A..D do motor; sem os estrangeiros)
ESTADIOS = {
    "Maracana": "Maracanã", "Mineirao": "Mineirão", "Castelao": "Castelão", "Castelao-MA": "Castelão",
    "Mangueirao": "Mangueirão", "Barradao": "Barradão", "Almeidao": "Almeidão", "Almeidao-MG": "Almeidão-MG",
    "Aluizao": "Aluízão", "Amigao": "Amigão", "Anibal Batista": "Aníbal Batista", "Antonio Accioly": "Antônio Accioly",
    "Arena Conda": "Arena Condá", "Arena da Amazonia": "Arena da Amazônia", "Arena do Gremio": "Arena do Grêmio",
    "Baenao": "Baenão", "Batistao": "Batistão", "Cafe": "Café", "Caninde": "Canindé", "Centenario": "Centenário",
    "Domingao": "Domingão", "Frasqueirao": "Frasqueirão", "Hercilio Luz": "Hercílio Luz",
    "Independencia": "Independência", "Laranjao": "Laranjão", "Major Levy Sobrinho": "Major José Levy Sobrinho",
    "Major Jose Levy Sobrinho": "Major José Levy Sobrinho", "Mendoncao": "Mendonção",
    "Moises Lucarelli": "Moisés Lucarelli", "Municipal de Balneario Camboriu": "Municipal de Balneário Camboriú",
    "Neo Quimica Arena": "Neo Química Arena", "Olimpico Regional": "Olímpico Regional", "Rei Pele": "Rei Pelé",
    "Sao Januario": "São Januário", "Germano Kruger": "Germano Krüger", "Novelli Junior": "Novelli Júnior",
    "1o de Maio": "1º de Maio",
}

# ---- competicoes (frase inteira: "Junior" sozinho e nome de jogador)
COMPETICOES = {
    "Brasileirao Serie A": "Brasileirão Série A", "Brasileirao Serie B": "Brasileirão Série B",
    "Brasileirao Serie C": "Brasileirão Série C", "Brasileirao Serie D": "Brasileirão Série D",
    "Copa dos Campeoes": "Copa dos Campeões", "Copa Sao Paulo de Futebol Junior": "Copa São Paulo de Futebol Júnior",
    "Campeonato Gaucho": "Campeonato Gaúcho", "Gaucho": "Gaúcho", "Brasileirao": "Brasileirão",
    "Serie A": "Série A", "Serie B": "Série B", "Serie C": "Série C", "Serie D": "Série D",
}

# ---- titulos e rotulos de tela. Palavra inteira. Os que tambem sao ID de tela (hash da URL, `tela`, `tipo`: "noticias",
# "estadio"...) so trocam em Maiuscula inicial e em MAIUSCULAS, nunca em minuscula: o id minusculo tem de chegar igual.
PALAVRAS_DE_ID = {
    "Noticias": "Notícias", "Calendario": "Calendário", "Classificacao": "Classificação",
    "Estatisticas": "Estatísticas", "Financas": "Finanças", "Estadio": "Estádio", "Competicoes": "Competições",
    "Escalacao": "Escalação", "Transferencias": "Transferências",
}
# rotulo que nunca e id: troca tambem em minuscula ("titulos" da ficha, que o CSS põe em maiuscula)
PALAVRAS_LIVRES = {
    "Titulo": "Título", "Titulos": "Títulos", "Trofeus": "Troféus", "Fundacao": "Fundação", "Reputacao": "Reputação",
    "Socios": "Sócios", "Historia": "História", "Pre-temporada": "Pré-temporada",
}


def _variantes(mapa, minuscula):
    saida = {}
    for k, v in mapa.items():
        saida[k] = v
        saida[k.upper()] = v.upper()
        if minuscula:
            saida[k.lower()] = v.lower()
    return saida


# ---- texto corrido que o jogador le (alertas, dicas, relato, frases das telas). Palavra inteira, so as que NAO tem outra leitura
# sem acento ("esta" tem regra propria; "e"/"para"/"pelo" nao entram). Troca em minuscula, Maiuscula inicial e MAIUSCULAS.
PALAVRAS_DE_TEXTO = {
    "adversario": "adversário", "alguem": "alguém", "ampliacao": "ampliação", "area": "área", "ascensao": "ascensão",
    "assistencia": "assistência", "assistencias": "assistências", "atencao": "atenção", "atras": "atrás",
    "automatico": "automático", "bonus": "bônus", "botao": "botão", "cadencia": "cadência", "calcao": "calção",
    "campeao": "campeão", "cartao": "cartão", "cartoes": "cartões", "classico": "clássico", "classicos": "clássicos",
    "comeca": "começa", "comecando": "começando", "comecar": "começar", "comeco": "começo", "comecou": "começou",
    "condicao": "condição", "confianca": "confiança", "critico": "crítico", "demissao": "demissão",
    "dificil": "difícil", "emprestimo": "empréstimo", "emprestimos": "empréstimos", "escalacao": "escalação",
    "espaco": "espaço", "estaduais": "estaduais", "estavel": "estável", "evolucao": "evolução", "facil": "fácil",
    "finalizacao": "finalização", "finalizacoes": "finalizações", "fisico": "físico", "formacao": "formação",
    "historico": "histórico", "instrucao": "instrução", "instrucoes": "instruções",
    "intocavel": "intocável", "lancamento": "lançamento", "lesao": "lesão", "lesoes": "lesões",
    "lideranca": "liderança", "manutencao": "manutenção", "maquina": "máquina", "medico": "médico",
    "milhoes": "milhões", "minimo": "mínimo", "moido": "moído", "negocio": "negócio", "negocios": "negócios",
    "ninguem": "ninguém", "nivel": "nível", "numero": "número", "numeros": "números", "nao": "não", "opcao": "opção",
    "operacao": "operação", "paciencia": "paciência", "pais": "país", "participacao": "participação",
    "patrocinio": "patrocínio", "pecas": "peças", "penaltis": "pênaltis", "posicao": "posição", "preco": "preço",
    "premiacao": "premiação", "premio": "prêmio", "premios": "prêmios", "pressao": "pressão", "previsao": "previsão",
    "proprio": "próprio", "proxima": "próxima", "proximo": "próximo", "publico": "público", "rapida": "rápida",
    "rapido": "rápido", "recuperacao": "recuperação", "reforco": "reforço", "referencia": "referência",
    "reputacao": "reputação", "revelacao": "revelação", "saida": "saída", "salario": "salário", "salarios": "salários",
    "saude": "saúde", "seguranca": "segurança", "selecao": "seleção", "serie": "série", "series": "séries",
    "socio": "sócio", "socios": "sócios", "taca": "taça", "tambem": "também", "tatica": "tática", "tecnico": "técnico",
    "titulo": "título", "titulos": "títulos", "trajetoria": "trajetória", "tras": "trás", "tres": "três",
    "trofeus": "troféus", "ultima": "última", "ultimo": "último", "ultimos": "últimos", "unica": "única",
    "varios": "vários", "vitoria": "vitória", "vitorias": "vitórias", "voce": "você", "americas": "Américas",
    "pagina": "página", "paginas": "páginas", "propria": "própria", "proprias": "próprias", "proprios": "próprios",
    "maximo": "máximo", "maxima": "máxima", "negociacao": "negociação", "estadio": "estádio", "plantao": "plantão",
    "capitao": "capitão", "versao": "versão", "forca": "força", "alteracoes": "alterações", "relacao": "relação",
    "acao": "ação", "acoes": "ações", "historia": "história", "avancar": "avançar", "automatica": "automática",
    "ja": "já", "ate": "até",
    "graca": "graça",
    "isotonico": "isotônico", "media": "média", "mes": "mês", "ja": "já", "ha": "há", "so": "só", "sao": "são",
}
# so em minuscula: "Ate", "Ha", "So", "Ja" e "Sao" maiusculos tem outras leituras (nome, sigla) mais que a frase
SO_MINUSCULA = {"graca": "graça", "ha": "há", "so": "só", "sao": "são", "media": "média", "pais": "país",
                "tras": "trás"}
# "esta" e verbo ("esta no jogo", "esta aberta") ou demonstrativo ("esta semana", "esta mesa"): so vira "está" antes das
# palavras que so cabem depois do verbo; na duvida fica como esta
_APOS_VERBO = ("no|na|nos|nas|em|sendo|com|sem|ainda|já|ja|aberta|aberto|fechada|fechado|cheia|cheio|livre|valendo|pronto|pronta|"
               "neutro|neutra|acima|abaixo|fora|dentro|disponivel|disponível|longe|perto|muito|bem|mal|ligada|ligado|ativo|ativa|"
               "vazia|vazio|lotado|lotada|salvo|travado|travada|entre|quase|bloqueado|bloqueada|aqui|apto|apta|sob|de|do|da|"
               "pendente|vencido|vencida|ok|todo|toda|mais|menos|a venda|à|emprestado|emprestada|machucado|lesionado|suspenso|"
               "ausente|presente|pendurado|interditado|aposentado|esperando|aguardando|pensando|jogando")
_ESTA_VERBO = re.compile(r"(?<![\w\-:/])([Ee])sta(?= (?:%s)\b)" % _APOS_VERBO)
_PALAVRAS_PADRAO = None


def _variantes_texto():
    saida = {}
    for k, v in PALAVRAS_DE_TEXTO.items():
        if k in SO_MINUSCULA:
            continue
        saida[k] = v
        saida[k.capitalize()] = v[0].upper() + v[1:]
        saida[k.upper()] = v.upper()
    for k, v in SO_MINUSCULA.items():
        saida[k] = v
    return saida


TEXTO = _variantes_texto()
# palavra inteira; hifen, dois-pontos, barra e sublinhado colados = id ("serie-a", "uf-SP"), nao palavra
_PADRAO_TEXTO = re.compile(r"(?<![\w\-:/])(%s)(?![\w\-:/])" % "|".join(
    re.escape(k) for k in sorted(TEXTO, key=len, reverse=True)))
_CAPITAL = {k: v for k, v in TEXTO.items() if k not in SO_MINUSCULA and not k.islower()}
_PADRAO_CAPITAL = re.compile(r"(?<![\w\-:/])(%s)(?![\w\-:/])" % "|".join(
    re.escape(k) for k in sorted(_CAPITAL, key=len, reverse=True)))


TROCAS = {}
TROCAS.update(CLUBES)
TROCAS.update(ESTADIOS)
TROCAS.update(COMPETICOES)
TROCAS.update(_variantes(PALAVRAS_DE_ID, False))
TROCAS.update(_variantes(PALAVRAS_LIVRES, True))
TROCAS = {k: v for k, v in TROCAS.items() if k != v}

# a mais comprida primeiro ("Atletico-MG" antes de "Atletico"); sem letra ou digito colado de cada lado
_PADRAO = re.compile(r"(?<![A-Za-z0-9])(%s)(?![A-Za-z0-9])" % "|".join(
    re.escape(k) for k in sorted(TROCAS, key=len, reverse=True)))

# rotas cujo corpo nao e texto de tela (o save exportado e base64: nao se mexe)
SEM_TROCA = ("/api/save/",)

# Interruptor so dos testes: os de regra/API comparam com o dado do motor (ASCII). A camada em si e testada em
# testes/test_exibicao.py, que liga isto. No jogo fica sempre ligado.
ATIVO = True


def texto(frase):
    """Um texto com os nomes e as palavras acentuados.

    Frase (tem espaco): nomes e palavras. Palavra solta: so nomes e a forma Maiuscula/MAIUSCULA, porque a minuscula solta
    e id ("noticias", "estadio", "patrocinio") e tem de chegar igual na tela."""
    frase = _PADRAO.sub(lambda m: TROCAS[m.group(1)], frase)
    if " " in frase.strip():
        frase = _ESTA_VERBO.sub(lambda m: m.group(1) + "stá", frase)
        return _PADRAO_TEXTO.sub(lambda m: TEXTO[m.group(1)], frase)
    return _PADRAO_CAPITAL.sub(lambda m: _CAPITAL[m.group(1)], frase)


def exibir(obj):
    """O objeto da resposta (dict, lista, texto, numero) com todo texto acentuado; chaves de dict nao mudam."""
    if not ATIVO:
        return obj
    if isinstance(obj, str):
        return texto(obj)
    if isinstance(obj, dict):
        return {k: exibir(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [exibir(v) for v in obj]
    return obj
