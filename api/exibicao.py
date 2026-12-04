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
    """Um texto com os nomes acentuados."""
    return _PADRAO.sub(lambda m: TROCAS[m.group(1)], frase)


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
