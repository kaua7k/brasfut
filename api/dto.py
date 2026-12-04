# -*- coding: utf-8 -*-
"""De G para a tela: uma funcao por tela, nenhuma regra de jogo aqui dentro.

A tela nunca recebe G cru. O save inteiro passa de 2 MB e quase nada dele
interessa ao Painel; pior, mandar o mundo aberto faria a interface reimplementar
regra do motor para saber o que exibir. Entao cada tela tem o seu DTO: o motor
decide, esta camada traduz, o React so desenha.

Migrar uma tela nova da janela tkinter = escrever a funcao dela aqui e pendurar
uma rota. Nada mais.
"""

import re

from . import campo
from .sessao import SESSAO
import brasfut as eng
import dados_clubes

LIMPA_COR = re.compile(r"\033\[[0-9;]*m")

# o menu lateral e o mesmo do tkinter (NAV em brasfut_app.py). "pronta" diz o
# que ja migrou: o React apaga o resto em vez de fingir que leva a algum lugar
MENU = [
    ("painel", "Painel", True), ("calendario", "Calendario", True),
    ("elenco", "Elenco", True), ("base", "Base", True),
    ("treino", "Treino", True), ("escalacao", "Escalacao", True),
    ("tabela", "Classificacao", True), ("copas", "Competicoes", True),
    ("mercado", "Mercado", True), ("financas", "Financas", True),
    ("estadio", "Estadio", True), ("infra", "Infraestrutura", True),
    ("noticias", "Noticias", True), ("estatisticas", "Estatisticas", True), ("clube", "Clube", True), ("carreira", "Carreira", True),
]


def _corta(txt, n):
    txt = (txt or "").strip()
    return txt if len(txt) <= n else txt[:n - 1] + "…"


def _iniciais(nome):
    partes = [p for p in (nome or "").split() if p]
    if not partes:
        return "?"
    if len(partes) == 1:
        return partes[0][:2].upper()
    return (partes[0][0] + partes[-1][0]).upper()


# ------------------------------------------------------------------ cabecalho
def cabecalho(G):
    c = G["clubes"][G["clube"]]
    fase = G["fase"]
    # tres momentos do ano que o botao do topo precisa distinguir: a temporada
    # acabou (a virada espera o clique), a pre-temporada (mercado aberto,
    # renovar quem venceu) e o ano em andamento
    if eng.temporada_encerrada(G):
        fase = "encerrada"
        quando = "Temporada %d encerrada · a virada acontece quando voce mandar" % G["temporada"]
        acao = "Comecar o ano %d" % (G["temporada"] + 1)
    elif G["fase"] == "entretemporada":
        quando = "Pre-temporada %d · mercado aberto, o ano comeca pelo estadual" % G["temporada"]
        acao = "Comecar o estadual"
    elif G["fase"] == "estadual":
        est = eng.meu_estadual(G)
        quando = "%s · %s · semana %d de %d" % (est["nome"] if est else "Estadual",
                                                eng.etapa_estadual(est) if est else "sem jogo",
                                                int(G.get("semana_est", 1)),
                                                eng.rodadas_estaduais(G))
        acao = "Avancar rodada"
    else:
        quando = "Temporada %d · semana %d de %d" % (G["temporada"], G["semana"],
                                                     eng.SEMANAS_LIGA)
        acao = "Avancar semana"
    liga = eng.nome_da_liga(G, c["divisao"])
    conf = _confianca(G)
    return {
        "clube": c["nome"],
        "divisao": c["divisao"],
        # o subtitulo e a soma das duas partes; o celular mostra so o `quando`
        "subtitulo": "%s · %s" % (liga, quando),
        "liga": liga,
        "quando": quando,
        "fase": fase,
        "acao": acao,
        "chips": [
            {"label": "Caixa", "valor": eng.din(c["dinheiro"]),
             "estado": "ok" if c["dinheiro"] >= 0 else "critico"},
            {"label": "Verba", "valor": eng.din(eng.verba_contratacao(G, c)),
             "estado": "ok" if eng.verba_contratacao(G, c) > 0 else "critico"},
            {"label": "Folha/mes", "valor": eng.din(eng.folha_semanal(G, c) * 4)},
            {"label": "Elenco", "valor": "%d jogadores" % len(c["elenco"])},
        ],
        # a confianca da diretoria no topo: numero, tendencia das ultimas 4
        # semanas e o estado (cor) -- os mesmos valores do cartao do Painel
        "confianca": {"valor": conf["valor"], "tendencia": conf["tendencia"],
                      "estado": conf["estado"], "fala": conf["fala"], "aviso": conf["aviso"]},
        "menu": [{"id": k, "nome": n, "pronta": p} for k, n, p in MENU],
        "jogo_semana": jogo_da_semana(G) if fase in ("liga", "estadual") else None,
    }


def jogo_da_semana(G):
    """O jogo do meu clube nesta semana, se houver: e o que o botao "Jogar"
    mostra. Copa sem sorteio ainda diz so a competicao."""
    meu = G["clube"]
    jogos = eng.jogos_da_semana(G, meu)
    if not jogos:
        return None
    comp, casa, fora = jogos[0]
    if comp == "liga":
        nome_comp = eng.nome_da_liga(G, G["clubes"][meu]["divisao"])
    elif comp == "estadual":
        est = eng.meu_estadual(G)
        nome_comp = est["nome"] if est else "Estadual"
    else:
        cp = G["copas"].get(comp)
        nome_comp = cp["nome"] if cp else "Copa"
        if casa is None and cp:
            par = next((x for x in eng.sorteio_da_copa(G, comp) if meu in x), None)
            if par:
                casa, fora = par[0], par[1]
    adv = None
    if casa is not None:
        adv = eng.nome_clube(G, fora if casa == meu else casa)
    return {"adversario": adv, "competicao": nome_comp,
            "em_casa": None if casa is None else casa == meu, "jogos": len(jogos)}



# ------------------------------------------------- competicao (redesign FIFA 17)
# Contrato novo da secao 6 da ata do redesign (docs/three-amigos/2026-11-30-
# redesign-fifa17.md): cada jogo, tabela e chave diz de que competicao e, com
# uma chave estavel que a tela usa para escolher a pele, e em que formato.
# Nada aqui e regra de jogo: so leitura do G e de funcoes do motor.
FORMATO_PONTOS = "pontos"
FORMATO_MATA = "mata-mata"
FORMATO_GRUPOS = "grupos"

# chave do motor (G["copas"]) -> chave da pele. Copa que nao esta aqui (Champions,
# Europa League, copas nacionais de fora, Supercopa da UEFA) e "outra".
CHAVE_COPA = {"copa": "copa-do-brasil", "lib": "libertadores", "sul": "sul-americana",
              "supercopa": "supercopa", "recopa": "recopa",
              "intercontinental": "intercontinental", "mundial": "mundial"}

# titular com fisico abaixo disto entra no aviso de cansaco (ata, secao 3)
LIMITE_CANSADO = 70


# os tres torneios regionais (grupos "reg-*" de _grupos_estaduais) tem chave propria
CHAVE_REGIONAL = {"Verde": "copa-verde", "Nordeste": "copa-do-nordeste", "Regional": "regional"}


def _chave_estadual(chave):
    """'uf-RJ' -> 'estadual:RJ'; os regionais: 'reg-Verde' -> 'copa-verde',
    'reg-Nordeste' -> 'copa-do-nordeste', 'reg-Regional' -> 'regional'."""
    tipo, _, resto = str(chave).partition("-")
    if tipo == "reg":
        return CHAVE_REGIONAL.get(resto, "regional")
    return "estadual:" + resto


def competicao(G, comp, div=None, est=None, formato=None):
    """A chave estavel e o formato de uma competicao. Unica funcao que sabe
    isso: jogo do calendario, resultado, tabela, chave e noticia chamam esta.

    `comp` e a chave do motor: "liga", "estadual", "copinha" ou a de G["copas"].
    `div` escolhe a serie da liga (padrao: a do meu clube); `est` e o torneio
    estadual (dict ou a chave "uf-RJ"; padrao: o do meu clube). `formato` so
    para quem ja sabe (um jogo de grupo de uma copa que hoje esta no mata-mata);
    sem ele vale o formato da fase em que a competicao esta agora.

    Devolve {"competicao_chave", "competicao_formato"} para espalhar no item.
    """
    if comp == "liga":
        d = div or G["clubes"][G["clube"]]["divisao"]
        chave = "serie-" + d.lower() if d in eng.DIVISOES_BR else "outra"
        fmt = FORMATO_PONTOS
    elif comp == "estadual":
        if isinstance(est, str):
            chave_est, est = est, eng.estaduais(G).get(est)
        else:
            est = est or eng.meu_estadual(G)
            chave_est = (est.get("chave") or next(
                (k for k, v in eng.estaduais(G).items() if v is est), None)) if est else None
        chave = _chave_estadual(chave_est) if chave_est else "outra"
        if est and eng.tem_mata(est) and est["rodada"] >= len(est["rodadas"]):
            fmt = FORMATO_MATA
        else:
            fmt = FORMATO_GRUPOS if est and est.get("grupos") else FORMATO_PONTOS
    elif comp == "copinha":
        chave, fmt = "copinha", FORMATO_MATA
    else:
        cp = G["copas"].get(comp)
        chave = CHAVE_COPA.get(comp, "outra")
        fmt = FORMATO_GRUPOS if cp and eng.em_grupos(cp) else FORMATO_MATA
    return {"competicao_chave": chave, "competicao_formato": formato or fmt}


def competicao_do_alvo(G, alvo):
    """O mesmo para os ids das telas Classificacao e Competicoes: 'liga:A',
    'ext:ARG', 'est:uf-RJ', 'copa:lib', 'copinha'."""
    tipo, _, resto = (alvo or "").partition(":")
    if alvo == "copinha":
        return competicao(G, "copinha")
    if tipo == "copa":
        return competicao(G, resto)
    if tipo == "est":
        return competicao(G, "estadual", est=resto)
    return competicao(G, "liga", div=resto or None)


def _competicao_do_jogo(G, comp, casa_id):
    """Para um jogo meu (resultado da semana): a serie e a da casa."""
    div = G["clubes"][casa_id]["divisao"] if comp == "liga" and casa_id in G["clubes"] else None
    return competicao(G, comp, div=div)


def _competicao_do_registro(G, reg):
    """Para uma partida guardada: o registro so tem o nome da competicao, e o
    estadual e a serie de anos atras nao se deduzem do clube de hoje."""
    comp = reg["comp"]
    nome = reg.get("comp_nome")
    if comp == "liga":
        for d in eng.DIVISOES_BR:
            if nome == eng.nome_competicao(G, "liga", {"divisao": d}):
                return competicao(G, "liga", div=d)
        return competicao(G, "liga", div="?")
    if comp == "estadual":
        est = next((e for e in eng.estaduais(G).values() if e["nome"] == nome), None)
        if est is None:
            return {"competicao_chave": "outra", "competicao_formato": FORMATO_PONTOS}
        return competicao(G, "estadual", est=est)
    return competicao(G, comp)


def _chaves_por_nome(G):
    """[(nome da competicao, chave)], o nome mais longo primeiro ('Serie A
    Italiana' antes de 'Serie A'). O feed e as notas do clube so guardam texto:
    e daqui que a noticia descobre de que competicao fala."""
    nomes = {"Copinha": "copinha", eng.COPINHA_NOME: "copinha"}
    for d in G["ligas"]:
        chave = competicao(G, "liga", div=d)["competicao_chave"]
        nomes[eng.nome_da_liga(G, d)] = chave
        if d in eng.DIVISOES_BR:
            nomes[eng.nome_competicao(G, "liga", {"divisao": d})] = chave
    for k, cp in G["copas"].items():
        nomes[cp["nome"]] = CHAVE_COPA.get(k, "outra")
    for k, est in eng.estaduais(G).items():
        nomes[est["nome"]] = _chave_estadual(k)
    return sorted(nomes.items(), key=lambda kv: -len(kv[0]))


def _chave_gravada(G, gravada):
    """A chave da pele da competicao que o motor gravou na manchete/nota
    ([comp, sub]); None se nao gravou."""
    if not gravada or not gravada[0]:
        return None
    comp, sub = gravada[0], gravada[1] if len(gravada) > 1 else None
    if comp == "liga":
        return competicao(G, "liga", div=sub)["competicao_chave"]
    if comp == "estadual":
        return competicao(G, "estadual", est=sub)["competicao_chave"]
    return competicao(G, comp)["competicao_chave"]


def _com_competicao(G, itens):
    """Poe `competicao_chave` (ou None) em cada item de noticia. Vale o que o
    motor gravou (`_gravada` = [comp, sub], posto por quem monta o item); so
    quando falta (save antigo, manchete sem competicao) cai no palpite de ler o
    nome da competicao no texto."""
    if not itens:
        return itens
    nomes = None
    for it in itens:
        gravada = it.pop("_gravada", None)
        if "competicao_chave" in it:
            continue
        chave = _chave_gravada(G, gravada)
        if chave is None:
            if nomes is None:
                nomes = _chaves_por_nome(G)
            chave = next((c for n, c in nomes if n in it["texto"]), None)
        it["competicao_chave"] = chave
    return itens


def carta_do_jogador(G, j, clube=None):
    """Os dados da carta FUT (componentes/CartaFut.tsx) de um jogador: so o que o
    motor ja tem. `clube` e o nome do clube da camisa; sem ele vale o clube dele."""
    nac = eng.nacionalidade_de(G, j)
    return {
        "nome": j["nome"], "overall": j["ovr"], "posicao": j["pos"], "idade": j["idade"],
        "pais": eng.SELECOES.get(nac, nac), "potencial": eng.scout(G, j),
        "fisico": int(j["cond"]),
        "clube": clube if clube is not None else eng.nome_clube(G, j["clube"]),
    }


def titulos_novos(G, antes):
    """Os titulos do meu clube conquistados desde a `avanco.foto` `antes`, ja com
    a chave da pele da competicao ("outra" se o nome nao bate com nenhuma). Os
    momentos-chave do front abrem a taca por aqui."""
    c = G["clubes"].get(G["clube"])
    if c is None or antes.get("clube") != G["clube"]:
        return []
    novos = (c.get("titulos_hist") or [])[antes.get("titulos", 0):]
    if not novos:
        return []
    chaves = dict(_chaves_por_nome(G))
    return [{"chave": chaves.get(t["nome"], "outra"), "nome": t["nome"], "temporada": int(t["temporada"])}
            for t in novos]


# -------------------------------------------------------------------- painel
def _prontidao(G, d):
    if eng.temporada_encerrada(G):
        r = eng.apurar_temporada(G)
        return {"estado": "ok" if r["objetivo_ok"] else "atencao",
                "titulo": "TEMPORADA %d ENCERRADA - %do lugar na %s"
                          % (r["temporada"], r["posicao"], eng.liga_do_resumo(r)),
                "detalhe": "Meta era top %d: %s. A virada do ano (acesso, contratos, "
                           "diretoria) acontece em Comecar o ano %d."
                           % (r["alvo"], "cumprida" if r["objetivo_ok"] else "nao cumprida",
                              G["temporada"] + 1),
                "acao": {"label": "Ver como terminou", "destino": "resumo"}}
    if G["fase"] == "entretemporada":
        r = G.get("ultimo_resumo")
        return {"estado": "ok", "titulo": "PRE-TEMPORADA %d ABERTA" % G["temporada"],
                "detalhe": "Mercado aberto. Renove quem venceu contrato antes de comecar o estadual.",
                "acao": ({"label": "Resumo de %d" % r["temporada"], "destino": "resumo"} if r else
                         {"label": "Abrir mercado", "destino": "mercado"})}
    acao = None
    if d["estado"] == "critico":
        acao = {"label": "Abrir escalacao", "destino": "escalacao"}
    elif d["estado"] == "atencao":
        acao = {"label": "Revisar escalacao", "destino": "escalacao"}
    elif d["estado"] == "neutro" and eng.mercado_aberto(G):
        acao = {"label": "Abrir mercado", "destino": "mercado"}
    return {"estado": d["estado"], "titulo": d["titulo"],
            "detalhe": _corta(d["detalhe"], 120), "acao": acao}


def _proximo(G, d):
    """O proximo jogo e o duelo que decide o placar. A partida cruza ataque de
    um com defesa do outro (xG = ataque / defesa adversaria), entao a barra
    compara "meu ataque x defesa dele" e "minha defesa x ataque dele" - ataque
    contra ataque enganava. Os dois lados com o XI da competicao do jogo
    (suspensao de copa nao vale na liga)."""
    c = G["clubes"][G["clube"]]
    jogos = eng.jogos_da_semana(G, G["clube"])
    base = {"ataque": {"meu": round(d["ataque"], 1), "dele": None},
            "defesa": {"meu": round(d["defesa"], 1), "dele": None},
            "extras": max(0, len(jogos) - 1)}

    def duelo(comp, cadv, em_casa=None):
        at_m, de_m, esc_m = eng.forcas(G, c, comp)
        _, _, esc = eng.forcas(G, cadv, comp)
        # o estilo da maquina e a mentalidade com que ela deve vir contra mim; as
        # barras ja medem o adversario com ela, nao com a de base
        e = eng.ESTILOS[eng.estilo_de(G, cadv)]
        mando_dele = None if em_casa is None else (not em_casa)
        prevista = eng.tatica_do_jogo(G, cadv, esc, c, esc_m, mando_dele)
        guardada = cadv["tatica"]
        cadv["tatica"] = prevista
        try:
            at, de = eng.forcas_de(G, cadv, esc)
        finally:
            cadv["tatica"] = guardada
        base["ataque"] = {"meu": round(at_m, 1), "dele": round(de, 1)}
        base["defesa"] = {"meu": round(de_m, 1), "dele": round(at, 1)}
        base["estilo"] = {"nome": e["nome"], "desc": e["desc"], "tatica": prevista}

    if G["fase"] == "entretemporada":
        base.update(tipo="pretemporada", adversario="Pre-temporada",
                    legenda="o calendario comeca quando voce avancar", em_casa=None)
        return base
    if not jogos:
        base.update(tipo="folga", adversario="Semana livre",
                    legenda="sem jogo nesta rodada", em_casa=None)
        return base

    for comp, casa, fora in jogos:
        # liga e estadual tem mando definido; copa so depois do sorteio
        if comp in ("liga", "estadual") and casa is not None:
            adv = fora if casa == G["clube"] else casa
            cadv = G["clubes"][adv]
            if comp == "estadual":
                est = eng.meu_estadual(G)
                legenda = "%s · %s" % (_corta(est["nome"], 22) if est else "Estadual",
                                       eng.etapa_estadual(est).lower() if est else "")
            else:
                legenda = "%s · rodada %d" % (eng.nome_da_liga(G, c["divisao"]),
                                                    G["ligas"][c["divisao"]]["rodada"] + 1)
            base.update(tipo="jogo", adversario=eng.nome_clube(G, cadv["id"]), legenda=legenda,
                        em_casa=(casa == G["clube"]),
                        forte=cadv["reputacao"] > c["reputacao"])
            duelo(comp, cadv, casa == G["clube"])
            return base

    # copa: o sorteio sai assim que a fase anterior acaba, entao o adversario
    # ja e conhecido - antes ele so existia no instante do jogo
    chave, casa, fora = jogos[0]
    copa = G["copas"].get(chave)
    if copa and casa is not None:
        # fase de grupos: adversario e mando ja sao da tabela do grupo
        adv = fora if casa == G["clube"] else casa
        cadv = G["clubes"][adv]
        g = eng.grupo_de(copa, G["clube"])
        base.update(tipo="copa", adversario=eng.nome_clube(G, cadv["id"]),
                    legenda="%s · %s, rodada %d" % (copa["nome"], g["nome"] if g else eng.FASE_GRUPOS,
                                                    copa["rodada_grupo"] + 1),
                    em_casa=casa == G["clube"], forte=cadv["reputacao"] > c["reputacao"])
        duelo(chave, cadv, casa == G["clube"])
        return base
    if copa:
        par = next((p for p in eng.sorteio_da_copa(G, chave) if G["clube"] in p), None)
        if par:
            adv = par[1] if par[0] == G["clube"] else par[0]
            cadv = G["clubes"][adv]
            final = len(copa["vivos"]) == 2
            base.update(tipo="copa", adversario=eng.nome_clube(G, cadv["id"]),
                        legenda="%s · %s" % (copa["nome"], eng.fase_da_copa(copa)),
                        em_casa=None if final else (par[0] == G["clube"]),
                        forte=cadv["reputacao"] > c["reputacao"])
            duelo(chave, cadv, None if final else (par[0] == G["clube"]))
            return base
    base.update(tipo="copa", adversario=copa["nome"] if copa else "Jogo do calendario",
                legenda="adversario definido no sorteio", em_casa=None)
    return base


def _xi(G, d):
    """O XI que entra em campo, ja com o ponto no campo e o preco do improviso."""
    jogs = G["jogadores"]
    pontos = campo.posicionar(d["vagas"])
    cap = eng.capitao_de(G, G["clubes"][G["clube"]])
    fora = []
    for pid, vaga in d["vagas"]:
        j = jogs[pid]
        improvisado = vaga != j["pos"]
        afin = eng.AFINIDADE[j["pos"]][vaga]
        estado, obs = "ok", ""
        if improvisado:
            estado = "critico" if afin < 0.60 else "atencao"
            obs = "rende %d%%" % int(afin * 100)
        elif j["cond"] < 45:
            estado, obs = "critico", "desgastado"
        elif j.get("amar", {}).get("liga", 0) >= 2:
            # so a marca: pendurado nao muda o rendimento, nao pede cor de alerta
            obs = "pendurado"
        p = pontos.get(pid, {"x": 50, "y": 50, "ordem": 0})
        fora.append({
            "id": pid, "nome": j["nome"], "curto": _corta(j["nome"], 14),
            "iniciais": _iniciais(j["nome"]), "pos": j["pos"], "vaga": vaga,
            "improvisado": improvisado, "afinidade": round(afin, 2),
            "ovr": j["ovr"], "cond": j["cond"], "estado": estado, "obs": obs,
            "x": p["x"], "y": p["y"], "numero": p["ordem"],
            "capitao": pid == cap,
        })
    fora.sort(key=lambda x: x["numero"])
    return fora, 11 - len(fora)


def _objetivo(G):
    c = G["clubes"][G["clube"]]
    liga = G["ligas"][c["divisao"]]
    total = max(1, len(liga["times"]))
    alvo = G.get("objetivo_alvo", 16)
    comecou = liga["rodada"] > 0
    pos = eng.posicao_na_liga(G, c["id"]) if comecou else total

    if not comecou:
        estado, fala = "neutro", "aguardando a bola rolar"
    elif eng.tem_rebaixamento(c["divisao"]) and pos > total - 4:
        estado, fala = "critico", "zona de rebaixamento: risco alto de demissao"
    elif pos <= alvo:
        estado, fala = "ok", "tranquila"
    elif pos <= alvo + 2:
        estado, fala = "atencao", "cobrando resultado"
    elif G["semana"] <= 22:
        estado, fala = "atencao", "fora da meta, ainda da tempo"
    else:
        estado, fala = "critico", "risco real de demissao"

    conf = _confianca(G)
    if conf["aviso"] or conf["valor"] < 50:
        fala = conf["fala"]
    return {"texto": G["objetivo"], "pos": pos if comecou else None, "total": total,
            "alvo": alvo, "comecou": comecou, "estado": estado, "diretoria": fala,
            "confianca": conf,
            "folga": (alvo - pos) if comecou else None,
            "progresso": round(100.0 * (total - pos + 1) / total, 1) if comecou else 0,
            "marca": round(100.0 * (total - alvo + 1) / total, 1)}


def _confianca(G):
    """O numero da diretoria, a tendencia de 4 semanas e as causas da ultima."""
    conf = eng.confianca(G)
    valor = conf["valor"]
    aviso = conf["aviso"] is not None
    if aviso:
        estado, fala = "critico", "ultimato: abaixo de %d voce e demitido" % eng.CONFIANCA_DEMISSAO
    elif valor < eng.CONFIANCA_AVISO:
        estado, fala = "critico", "a paciencia acabou"
    elif valor < 50:
        estado, fala = "atencao", "cobrando resultado"
    elif valor < 75:
        estado, fala = "ok", "tranquila"
    else:
        estado, fala = "ok", "confiante no trabalho"
    ultima = conf["hist"][-1][2] if conf["hist"] else []
    return {
        "valor": valor, "estado": estado, "fala": fala, "aviso": aviso,
        "tendencia": eng.tendencia_confianca(G),
        "limite_aviso": eng.CONFIANCA_AVISO, "limite_demissao": eng.CONFIANCA_DEMISSAO,
        "causas": [{"texto": "%+d %s" % (d, txt), "estado": "ok" if d > 0 else "critico"}
                   for d, txt in ultima],
    }


def vagas_topo(div):
    """Quantos de cima ficam verdes e o que isso quer dizer. Liga de fora que
    manda clube para copa continental mostra as vagas de verdade."""
    if div in eng.VAGAS_LIB:
        return eng.VAGAS_LIB[div], "Libertadores"
    if div in eng.VAGAS_CHAMPIONS:
        return eng.VAGAS_CHAMPIONS[div], "Champions"
    return 4, None


def rotulo_zona(zona, div=None, estadual=False):
    """O que a faixa colorida da tabela quer dizer, em palavras: a cor sozinha
    nao chega a quem nao distingue verde de vermelho."""
    if not zona:
        return None
    if estadual:
        return "vai ao mata-mata"
    if zona == "baixa":
        return "rebaixamento"
    if div in eng.DIVISOES_BR and div != "A":
        return "acesso"
    return vagas_topo(div)[1] or "G4"


def _tabela(G, quantas=6):
    c = G["clubes"][G["clube"]]
    est = eng.meu_estadual(G) if G["fase"] == "estadual" else None
    liga = est or G["ligas"][c["divisao"]]
    titulo = est["nome"] if est else "Classificacao · %s" % eng.nome_da_liga(G, c["divisao"])
    g = eng.grupo_do_clube(est, c["id"]) if est else None
    if g is not None:
        # no estadual com grupos, a briga e dentro do meu grupo
        liga = eng.subtabela(est, est["grupos"][g])
        titulo = "%s · Grupo %s" % (est["nome"], "ABCDEFGH"[g])
    comp = competicao(G, "estadual", est=est) if est else competicao(G, "liga")
    if liga["rodada"] <= 0 or c["id"] not in liga["times"]:
        return dict(comp, titulo=titulo, linhas=[],
                    vazio="Ainda nao comecou." if liga["rodada"] <= 0
                    else "Seu clube nao esta neste torneio.")
    ordem = eng.classificacao(G, liga)
    meu = ordem.index(c["id"])
    # a janela mostra a minha vizinhanca, nao o topo: o que importa e com quem
    # eu estou brigando agora
    ini = max(0, min(meu - quantas // 2, len(ordem) - quantas))
    linhas = []
    for i in range(ini, min(len(ordem), ini + quantas)):
        cid = ordem[i]
        t = liga["tabela"][str(cid)]
        if est:
            # no estadual, a zona e a do mata-mata; nao ha rebaixamento
            zona = "alta" if i < eng.vagas_por_grupo(est) else ""
        else:
            rebaixa = eng.tem_rebaixamento(c["divisao"])
            zona = "alta" if i < vagas_topo(c["divisao"])[0] else (
                "baixa" if rebaixa and i >= len(ordem) - 4 else "")
        linhas.append({"pos": i + 1, "clube": _corta(G["clubes"][cid]["nome"], 18),
                       "j": t["j"], "sg": t["gp"] - t["gc"], "v": t.get("v", 0),
                       "pts": t["p"], "eu": cid == c["id"], "zona": zona,
                       "zona_texto": rotulo_zona(zona, c["divisao"], bool(est))})
    return dict(comp, titulo=titulo, vazio=None, linhas=linhas)


def _destaques(G, quantos=3):
    c = G["clubes"][G["clube"]]
    melhores = sorted([G["jogadores"][p] for p in c["elenco"]],
                      key=lambda x: (-x["g"], -x["a"], -x["ovr"]))[:quantos]
    if not melhores or melhores[0]["g"] == 0:
        # sem gol marcado, artilharia nao diz nada: o criterio vira qualidade
        melhores = sorted([G["jogadores"][p] for p in c["elenco"]],
                          key=lambda x: -x["ovr"])[:quantos]
    return [{"id": j["id"], "nome": _corta(j["nome"], 18), "iniciais": _iniciais(j["nome"]),
             "pos": j["pos"], "ovr": j["ovr"], "g": j["g"], "a": j["a"],
             # o que a carta FUT mostra: idade, selecao, leitura do olheiro, fisico
             "idade": j["idade"], "pais": eng.nacionalidade_de(G, j),
             "teto": eng.scout(G, j), "cond": int(j["cond"])}
            for j in melhores]


def _alerta_de_fase(G):
    """Tres tropecos seguidos e um problema, e o diagnostico nao olha para isso.

    Ele so ve lesao, suspensao e improviso: um time inteiro e saudavel perdendo
    todo domingo apareceria como TIME PRONTO.
    """
    forma = eng.forma_recente(G, 5)
    if len(forma) < 3:
        return None
    ultimos = [f[0] for f in forma[-3:]]
    if ultimos == ["D", "D", "D"]:
        return {"texto": "Tres derrotas seguidas. Reveja o plano de jogo e quem esta entrando.",
                "estado": "critico"}
    if ultimos.count("D") >= 2 and "V" not in ultimos:
        return {"texto": "Sem vencer ha tres jogos. Talvez seja hora de mexer na tatica.",
                "estado": "atencao"}
    if ultimos == ["V", "V", "V"]:
        return {"texto": "Tres vitorias seguidas. O time achou o caminho.", "estado": "ok"}
    return None


def _resultados(G):
    c = G["clubes"][G["clube"]]
    placares = []
    for r in eng.resultados_da_semana(G):
        em_casa = r["casa"] == c["id"]
        gm, gs = (r["gc"], r["gf"]) if em_casa else (r["gf"], r["gc"])
        adv = G["clubes"].get(r["fora"] if em_casa else r["casa"])
        placares.append(dict(_competicao_do_jogo(G, r["comp"], r["casa"]),
                             eu=gm, ele=gs, em_casa=em_casa,
                             adversario=_corta(adv["nome"] if adv else "-", 20),
                             estado="ok" if gm > gs else ("atencao" if gm == gs else "critico")))
    forma = [{"letra": l, "descricao": t} for l, t in eng.forma_recente(G, 5)]
    return {"placares": placares, "forma": forma, "alerta": _alerta_de_fase(G),
            "partidas": [partida(reg, G) for reg in eng.historico_do_clube(G)]}


ESTATISTICAS = (("chutes", "Chutes"), ("no_gol", "No gol"), ("posse", "Posse (%)"),
                ("escanteios", "Escanteios"), ("faltas", "Faltas"), ("defesas", "Defesas"))


# ------------------------------------------------------------------- partida 2D
# O campo 2D mostra o que o motor decidiu, minuto a minuto, e nada alem (ata 2026-12-01). As chances
# vem de eng.partida (r["chances"]: minuto, lado, desfecho) e a tela so as le: esta funcao pura e o
# espelho, em Python, do que a tela calcula a partir de (chances, eventos, minuto), para o unittest
# provar que nunca aparece nada com minuto > M.
DESFECHOS_CHANCE = ("gol", "defesa", "escanteio", "fora")
PRIORIDADE_DESFECHO = {"gol": 3, "defesa": 2, "escanteio": 1, "fora": 0}
MINUTO_FINAL = 92          # o motor joga 3 periodos: 1-45, 46-70 e 71-92 (com os acrescimos)
JANELA_PRESSAO = 12     # minutos para tras que contam como "pressao recente"
JANELA_ICONE = 3        # minutos que um cartao, lesao ou troca fica no campo
# o icone de cada tipo de lance da lista (o mesmo mapa de web/src/campo2d.ts); instrucao e gol nao viram icone
ICONE_DO_LANCE = {"amarelo": "amarelo", "vermelho": "vermelho", "segundo_amarelo": "vermelho",
                  "lesao": "lesao", "substituicao": "troca"}


def chances_json(chances):
    """[(minuto, lado, desfecho)] do motor -> [{minuto, lado, desfecho}] (lado 0 = mandante)."""
    return [{"minuto": m, "lado": l, "desfecho": d} for m, l, d in chances or []]


def campo_no_minuto(chances, eventos, minuto, janela=JANELA_PRESSAO, janela_icone=JANELA_ICONE):
    """O que o campo mostra no `minuto` M. `chances`: [{minuto, lado, desfecho}]; `eventos`: [{minuto, lado,
    tipo}] (cartao, lesao, troca; o gol ja esta nas chances). So entra o que tem minuto <= M: o futuro nao vaza.
    - bola: a chance do minuto M (lado = quem atacou, desfecho; com duas no minuto vale a de maior prioridade:
      gol > defesa > escanteio > fora) ou None: fora de uma chance a bola fica no meio
    - pressao: chances de cada lado nos ultimos `janela` minutos; truncado = nenhuma de ninguem
    - placar: gols (desfecho gol) ate M, por lado: o mesmo placar da lista de lances
    - icones: cartoes (o segundo amarelo e vermelho), lesoes e trocas dos ultimos `janela_icone` minutos, em
      {minuto, lado, tipo: amarelo|vermelho|lesao|troca}; gol e instrucao nao viram icone"""
    ate = [c for c in chances if c["minuto"] <= minuto]
    agora = [c for c in ate if c["minuto"] == minuto]
    # duas chances no mesmo minuto (uma de cada time): a bola mostra a mais importante (gol > defesa > escanteio
    # > fora; empatou, a ultima): o gol que o placar ja contou nunca fica sem o lance
    escolhida = max(enumerate(agora), key=lambda ic: (PRIORIDADE_DESFECHO[ic[1]["desfecho"]], ic[0]))[1] if agora else None
    bola = {"lado": escolhida["lado"], "desfecho": escolhida["desfecho"]} if escolhida else None
    recentes = [c for c in ate if c["minuto"] > minuto - janela]
    pressao = [sum(1 for c in recentes if c["lado"] == lado) for lado in (0, 1)]
    return {"minuto": minuto, "bola": bola, "pressao": pressao, "truncado": not any(pressao),
            "placar": [sum(1 for c in ate if c["desfecho"] == "gol" and c["lado"] == lado) for lado in (0, 1)],
            "icones": [{"minuto": e["minuto"], "lado": e["lado"], "tipo": ICONE_DO_LANCE[e["tipo"]]} for e in eventos
                       if e["tipo"] in ICONE_DO_LANCE and minuto - janela_icone < e["minuto"] <= minuto]}


def partida(reg, G=None, chances=None):
    """Um registro de eng.historico_meus no formato do cartao e do detalhe.

    Mandante sempre primeiro (lado 0); `eu` diz de que lado o meu clube esta.
    `chances` (r["chances"] do motor, so em memoria): vira o campo `chances` para a 2D; sem elas o campo nao vai.
    """
    G = G or SESSAO.exigir()
    eu = reg["eu"]
    gm, gs = (reg["gc"], reg["gf"]) if eu == 0 else (reg["gf"], reg["gc"])
    resultado = "V" if gm > gs else ("E" if gm == gs else "D")
    times = [reg["casa_nome"], reg["fora_nome"]]
    st = reg.get("stats") or {}
    notas = [[], []]
    for lado, _pid, nome, vaga, nota in reg["notas"]:
        notas[lado].append({"vaga": vaga, "nome": nome, "nota": nota})
    melhor = None
    if reg.get("melhor"):
        m = reg["melhor"]
        melhor = {"nome": m["nome"], "vaga": m["vaga"], "nota": m["nota"], "time": times[m["lado"]]}
    decisao = None
    if reg.get("agregado"):
        a, ga, gb, b = reg["agregado"]
        decisao = "Agregado: %s %d x %d %s" % (a, ga, gb, b)
    if reg.get("penaltis"):
        decisao = (decisao + " · " if decisao else "") + "nos penaltis avanca o %s" % reg["penaltis"]
    extra = {"chances": chances_json(chances)} if chances is not None else {}
    return dict(_competicao_do_registro(G, reg), **extra, **{
        "chave": "%d-%s-%d-%d" % (reg["semana_abs"], reg["comp"], reg["casa"], reg["fora"]),
        "comp": reg["comp_nome"], "rodada": reg["rodada"],
        "resultado": resultado,
        "estado": {"V": "ok", "E": "atencao", "D": "critico"}[resultado],
        "eu": eu, "times": times, "placar": [reg["gc"], reg["gf"]],
        "gols": [{"minuto": m, "lado": l, "autor": autor, "assist": ass}
                 for m, l, autor, ass in reg["gols"]],
        "cartoes": [{"minuto": m, "lado": l, "tipo": t, "nome": n} for m, l, t, n in reg["cartoes"]],
        "instrucoes": [{"minuto": m, "lado": l, "tatica": t, "motivo": mot}
                       for m, l, t, mot in reg.get("instrucoes", [])],
        "posse": st.get("posse", [50, 50]), "chutes": st.get("chutes", [0, 0]),
        "no_gol": st.get("no_gol", [0, 0]),
        "melhor": melhor,
        "detalhes": {
            "notas": notas,
            "subs": [{"minuto": m, "lado": l, "entra": e, "sai": sai} for m, l, e, sai in reg["subs"]],
            "lesoes": [{"minuto": m, "lado": l, "nome": n} for m, l, n in reg["lesoes"]],
            "estatisticas": [{"rotulo": rot, "valores": st[k]} for k, rot in ESTATISTICAS if k in st],
            "publico": ("publico %s, renda %s" % (milhar(reg["pub"]), eng.din(reg["renda"]))
                        if reg.get("pub") else None),
            "decisao": decisao,
        },
    })


def _nome_do_jogo(G, comp, casa, perna=None):
    """'Libertadores · Oitavas de final, ida', 'Paulistao · Primeira fase, rodada 3'."""
    nome = eng.nome_competicao(G, comp, G["clubes"][casa])
    if comp == "estadual":
        est = eng.meu_estadual(G)
        return "%s · %s" % (nome, eng.etapa_estadual(est)) if est else nome
    cp = G["copas"].get(comp)
    if cp:
        fase = eng.fase_da_copa(cp)
        return "%s · %s%s" % (nome, fase, ", " + perna if perna else "")
    return nome


def intervalo(G, casa, fora, foto, comp="liga", perna=None):
    """O jogo parado no intervalo: placar, lances do primeiro tempo e o que o
    tecnico pode mexer (mentalidade e trocas, com quem esta no banco)."""
    jogs = G["jogadores"]
    lado = foto["lado"]
    nome = lambda pid: jogs[pid]["nome"] if pid in jogs else "?"
    lances = []
    amarelos = set()
    for minuto, l, tipo, pid, extra in sorted(foto["eventos"], key=lambda e: e[0]):
        if tipo == "gol":
            lances.append({"minuto": minuto, "lado": l, "tipo": "gol", "texto": nome(pid) if pid else "gol contra",
                           "extra": ("assist. %s" % nome(extra)) if extra else ""})
        elif tipo == "amarelo":
            amarelos.add(pid)
            lances.append({"minuto": minuto, "lado": l, "tipo": "amarelo", "texto": nome(pid), "extra": ""})
        elif tipo == "vermelho":
            lances.append({"minuto": minuto, "lado": l, "tipo": "vermelho", "texto": nome(pid), "extra": "expulso"})
        elif tipo == "lesao":
            lances.append({"minuto": minuto, "lado": l, "tipo": "lesao", "texto": nome(pid), "extra": "se machucou"})
        elif tipo == "substituicao":
            lances.append({"minuto": minuto, "lado": l, "tipo": "substituicao",
                           "texto": "entra %s" % nome(pid), "extra": "sai %s" % nome(extra)})
    st = foto["stats"]
    titulares = []
    for pid in foto["esc"]:
        j = jogs[pid]
        vaga = foto["vagas"].get(pid, j["pos"])
        titulares.append({"id": pid, "nome": j["nome"], "pos": j["pos"], "vaga": vaga, "ovr": j["ovr"],
                          "cond": int(j["cond"]), "nota": round(foto["notas"].get(pid, 6.0), 1),
                          "amarelo": pid in amarelos, "lesionado": bool(j.get("lesao"))})
    banco = [{"id": pid, "nome": jogs[pid]["nome"], "pos": jogs[pid]["pos"], "ovr": jogs[pid]["ovr"],
              "cond": int(jogs[pid]["cond"])} for pid in foto["banco"]]
    return {
        "comp": _nome_do_jogo(G, comp, casa, perna),
        "times": [eng.nome_clube(G, casa), eng.nome_clube(G, fora)], "eu": lado,
        "placar": foto["placar"], "lances": lances,
        "posse": st.get("posse", [50, 50]), "chutes": st.get("chutes", [0, 0]),
        "no_gol": st.get("no_gol", [0, 0]),
        "chances": chances_json(foto.get("chances")),
        "titulares": titulares, "banco": banco,
        "trocas_restantes": max(0, eng.MAX_SUBS - int(foto["usadas"])),
        "tatica": foto["tatica"], "taticas": list(eng.ESCADA_TATICA),
    }


def _noticias(G, quantas=6):
    """Os lances da rodada primeiro, a noticia do clube depois.

    O motor so publica noticia em evento forte e muita semana passa sem
    nenhuma: sem os gols e as baixas, o bloco vivia vazio.
    """
    c = G["clubes"][G["clube"]]
    jogs = G["jogadores"]
    itens = []
    for r in eng.resultados_da_semana(G):
        em_casa = r["casa"] == c["id"]
        for minuto, lado, tipo, pid, ass in r.get("eventos", []):
            j = jogs.get(pid)
            if not j:
                continue
            meu = (lado == 0) == em_casa
            marca = "%d min" % minuto
            if tipo == "gol" and meu:
                extra = ""
                if ass and ass in jogs:
                    extra = " (assist. %s)" % _corta(jogs[ass]["nome"], 16)
                itens.append({"texto": "Gol de %s%s" % (j["nome"], extra),
                              "estado": "ok", "quando": marca,
                              "competicao_chave": _competicao_do_jogo(
                                  G, r["comp"], r["casa"])["competicao_chave"]})
            elif j["clube"] == c["id"] and tipo == "lesao":
                itens.append({"texto": "Lesao: %s, %s fora" % (j["nome"], eng.plural(j["lesao"], "semana")),
                              "estado": "critico", "quando": marca,
                              "competicao_chave": _competicao_do_jogo(
                                  G, r["comp"], r["casa"])["competicao_chave"]})
            elif j["clube"] == c["id"] and tipo == "vermelho":
                itens.append({"texto": "Cartao vermelho: %s" % j["nome"],
                              "estado": "critico", "quando": marca,
                              "competicao_chave": _competicao_do_jogo(
                                  G, r["comp"], r["casa"])["competicao_chave"]})
    for n, gravada in reversed(eng.noticias_com_comp(G, quantas)):
        limpo = LIMPA_COR.sub("", n).strip().replace("\n", " ")
        itens.append({"texto": _corta(limpo, 150), "estado": "neutro",
                      "quando": "semana %d" % G["semana"], "_gravada": gravada})
    return _com_competicao(G, itens[:quantas])


# ------------------------------------------------------- jogos da semana (Central)
def vagas_grupo_copa(cp):
    """Quantos de cada grupo seguem: 8 na fase de liga (Champions), 2 na
    Libertadores, 1 na Sul-Americana."""
    if cp.get("formato") == "suico":
        return 8
    return 2 if cp["nome"] == "Libertadores" else 1


def _em_jogo(G, liga, cid, adv, vagas, rotulo):
    """O que o jogo muda na tabela: a posicao do meu clube hoje e depois de
    vitoria, empate e derrota, sobre uma copia das duas linhas (a tabela do G
    nao se mexe). O resultado e o menor placar de cada tipo (1x0, 0x0, 0x1),
    contado pela mesma `registrar` e ordenado pela mesma `classificacao` do
    motor. `adv` fora desta tabela (estadual com grupos cruza grupos) so mexe
    na minha linha."""
    tab = liga["tabela"]
    atual = eng.classificacao(G, liga).index(cid) + 1
    pts = {"atual": tab[str(cid)]["p"]}
    pos = {}
    for nome, (gm, gs) in (("vitoria", (1, 0)), ("empate", (0, 0)), ("derrota", (0, 1))):
        t = dict(tab)
        linhas = {str(cid): dict(tab[str(cid)])}
        no_grupo = str(adv) in tab
        linhas[str(adv)] = dict(tab[str(adv)]) if no_grupo else {
            "p": 0, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0}
        eng.registrar({"tabela": linhas}, cid, adv, gm, gs)
        t[str(cid)] = linhas[str(cid)]
        if no_grupo:
            t[str(adv)] = linhas[str(adv)]
        pos[nome] = eng.classificacao(G, {"times": liga["times"], "tabela": t}).index(cid) + 1
        pts[nome] = linhas[str(cid)]["p"]
    return {"vitoria": pos["vitoria"], "empate": pos["empate"], "derrota": pos["derrota"],
            "atual": atual, "pontos": pts, "vagas": vagas, "vagas_rotulo": rotulo}


def _linhas_do_grupo(G, g, vagas):
    meu = G["clube"]
    linhas = []
    for i, cid in enumerate(eng.classificacao(G, g), 1):
        t = g["tabela"][str(cid)]
        linhas.append({"pos": i, "clube": _corta(G["clubes"][cid]["nome"], 18), "p": t["p"],
                       "j": t["j"], "sg": t["gp"] - t["gc"], "eu": cid == meu,
                       "zona": "alta" if i <= vagas else ""})
    return {"nome": g.get("nome"), "vagas": vagas, "linhas": linhas}


def _pronto(G, comp, casa, fora):
    """Placar [gols da casa, gols do fora] de um jogo meu ja jogado no intervalo
    interativo e ainda nao gravado na semana (PARTIDA_PRONTA, so memoria)."""
    r = eng.PARTIDA_PRONTA.get((casa, fora, comp, eng.semana_absoluta(G)))
    return [r["gc"], r["gf"]] if r else None


def _agregado(G, comp, a, b, ida, volta):
    """[meus gols, gols dele] somados nas pernas ja jogadas do confronto a x b
    (a recebe a ida). `ida` e `volta` sao os placares ja gravados no G ([gols
    de a, gols de b]) ou None; o que so existe em PARTIDA_PRONTA entra tambem."""
    ida = ida or _pronto(G, comp, a, b)
    volta = volta or _pronto(G, comp, b, a)
    sou_a = a == G["clube"]
    eu = ele = 0
    for gols, de_a in ((ida, True), (volta, False)):
        if not gols:
            continue
        ga, gb = (gols[0], gols[1]) if de_a else (gols[1], gols[0])
        eu += ga if sou_a else gb
        ele += gb if sou_a else ga
    return [eu, ele]


def _jogo_da_semana(G, jg):
    """Um jogo meu desta semana (um item de eng.meus_jogos_ao_vivo)."""
    meu = G["clube"]
    comp, casa, fora = jg["comp"], jg["casa"], jg["fora"]
    adv = fora if casa == meu else casa
    item = {"competicao": eng.nome_competicao(G, comp, G["clubes"][meu]),
            "fase": None, "fase_n": None, "fase_total": None,
            "mando": "neutro" if jg["neutro"] else ("casa" if casa == meu else "fora"),
            "adversario_id": adv, "adversario": eng.nome_clube(G, adv),
            "perna": None, "agregado": None, "espera": None, "premio_fase": None,
            "proxima_fase": None, "final": False, "em_jogo": None, "grupo": None}
    if comp == "liga":
        c = G["clubes"][meu]
        liga = G["ligas"][c["divisao"]]
        item.update(competicao(G, comp))
        item["fase"] = "Rodada %d de %d" % (liga["rodada"] + 1, len(liga["rodadas"]))
        item["em_jogo"] = _em_jogo(G, liga, meu, adv, vagas_topo(c["divisao"])[0],
                                   rotulo_zona("alta", c["divisao"]))
        return item
    if comp == "estadual":
        return _jogo_estadual(G, item, meu, adv)
    cp = G["copas"][comp]
    item.update(competicao(G, comp))
    if eng.em_grupos(cp):
        g = eng.grupo_de(cp, meu)
        item["fase"] = "%s, rodada %d de %d" % (
            eng.FASE_LIGA if cp.get("formato") == "suico" else g["nome"],
            g["rodada"] + 1, len(g["rodadas"]))
        item["grupo"] = _linhas_do_grupo(G, g, vagas_grupo_copa(cp))
        return item
    item.update(_mata_da_copa(G, comp, cp, jg))
    return item


def _mata_da_copa(G, comp, cp, jg):
    """Perna, agregado, quem espera, premio e a fase que vem de um jogo de copa."""
    vivos, espera = len(cp["vivos"]), cp.get("espera") or []
    decisao = vivos == 2 and not espera
    k = cp["fase"]
    fases = cp.get("fases") or []
    proxima = None
    if k + 1 < len(cp["semanas"]) and not decisao:
        n = vivos // 2 + len(espera)
        proxima = {"nome": fases[k + 1] if k + 1 < len(fases) else eng.nome_fase(n),
                   "semana": cp["semanas"][k + 1]}
    perna = jg["perna"] or "unica"
    a, b = (jg["casa"], jg["fora"]) if perna != "volta" else (jg["fora"], jg["casa"])
    premio = eng.PREMIO_COPA.get(comp, 0) if vivos == 2 else eng.premio_fase_copa(comp, vivos)
    return {"fase": eng.fase_da_copa(cp), "fase_n": k + 1, "fase_total": len(cp["semanas"]),
            "perna": perna,
            "agregado": None if perna == "unica" else _agregado(G, comp, a, b, None, None),
            "espera": [eng.nome_clube(G, x) for x in espera],
            "premio_fase": premio or None, "proxima_fase": proxima, "final": decisao}


def _jogo_estadual(G, item, meu, adv):
    est = eng.meu_estadual(G)
    item["competicao"] = est["nome"]
    item.update(competicao(G, "estadual", est=est))
    if est["rodada"] < len(est["rodadas"]):
        # primeira fase: pontos ou grupos; o grupo e onde a briga acontece
        item["fase"] = eng.etapa_estadual(est)
        g = eng.grupo_do_clube(est, meu)
        liga = est if g is None else eng.subtabela(est, est["grupos"][g])
        vagas = eng.vagas_por_grupo(est)
        item["em_jogo"] = _em_jogo(G, liga, meu, adv, vagas, rotulo_zona("alta", None, True))
        if g is not None:
            item["grupo"] = dict(_linhas_do_grupo(G, liga, vagas), nome="Grupo " + "ABCDEFGH"[g])
        return item
    k = est["mata_fase"]
    f = est["mata"][k]
    perna = ("volta" if est.get("perna") else "ida") if f["ida_volta"] else "unica"
    j = next((j for j in f["jogos"] if meu in (j["a"], j["b"])), None)
    proxima = None
    if k + 1 < len(est["mata"]):
        proxima = {"nome": est["mata"][k + 1]["nome"], "semana": eng.semana_da_fase(est, k + 1)}
    item.update(fase=f["nome"], fase_n=k + 1, fase_total=len(est["mata"]), perna=perna,
                proxima_fase=proxima, final=k + 1 == len(est["mata"]))
    if j and perna != "unica":
        item["agregado"] = _agregado(G, "estadual", j["a"], j["b"], j.get("ida"), None)
    return item


def _jogo_da_copinha(G):
    """A Copinha nao entra em jogos_da_semana (o sub-20 joga sozinho nas rodadas
    1 a 5 do estadual); o desenho do Carioca mostra ela como jogo da semana."""
    cp = eng.copinha(G)
    meu = G["clube"]
    if not cp or G.get("fase") != "estadual" or cp["campeao"] or meu not in cp["vivos"]:
        return None
    if cp["fase"] >= len(eng.COPINHA_RODADAS) \
            or eng.COPINHA_RODADAS[cp["fase"]] > int(G.get("semana_est", 1)):
        return None
    par = next((p for p in cp.get("sorteio") or [] if meu in p), None)
    if not par:
        return None
    adv = par[1] if par[0] == meu else par[0]
    item = {"competicao": eng.COPINHA_NOME, "fase": eng.nome_fase(len(cp["vivos"])),
            "fase_n": cp["fase"] + 1, "fase_total": len(eng.COPINHA_RODADAS),
            "mando": "neutro", "adversario_id": adv, "adversario": eng.nome_clube(G, adv),
            "perna": "unica", "agregado": None, "espera": None, "premio_fase": None,
            "proxima_fase": None, "final": len(cp["vivos"]) == 2, "em_jogo": None, "grupo": None}
    item.update(competicao(G, "copinha"))
    return item


FORMA_DO_RIVAL = 5


def _resultados_do_clube(G, cid):
    """Os jogos do clube `cid` na temporada, em qualquer competicao, do mais antigo ao mais novo:
    [(ordem, casa, fora, gols_casa, gols_fora)]. So leitura do G, nas estruturas que o motor ja
    guarda: ligas (inclusive as de fora), estaduais (rodadas e mata-mata), grupos e fases das copas
    (Libertadores, Sul-Americana, copas nacionais...). A Copinha fica de fora (e sub-20). `ordem` e a
    semana do jogo; o estadual vem antes da liga (ordem negativa) e ida e volta caem juntas."""
    achados = []
    for liga in G["ligas"].values():
        if cid in liga["times"]:
            for i, rodada in enumerate(liga.get("resultados") or []):
                achados += [(i + 1, c, f, gc, gf) for c, f, gc, gf in rodada if cid in (c, f)]
    for est in eng.estaduais(G).values():
        if cid not in est["times"]:
            continue
        for i, rodada in enumerate(est.get("resultados") or []):
            achados += [(i - 200, c, f, gc, gf) for c, f, gc, gf in rodada if cid in (c, f)]
        for k, fase in enumerate(est.get("mata") or []):
            for j in fase["jogos"]:
                if cid in (j["a"], j["b"]) and j.get("ida"):
                    achados.append((k - 100, j["a"], j["b"], j["ida"][0], j["ida"][1]))
                    if j.get("volta"):
                        achados.append((k - 100, j["b"], j["a"], j["volta"][1], j["volta"][0]))
    for cp in G["copas"].values():
        semanas = cp.get("semanas_grupos") or []
        for g in cp.get("grupos") or []:
            if cid not in g["times"]:
                continue
            for i, rodada in enumerate(g.get("resultados") or []):
                achados += [(semanas[i] if i < len(semanas) else i, c, f, gc, gf)
                            for c, f, gc, gf in rodada if cid in (c, f)]
        for reg in cp.get("historico") or []:
            for j in reg["jogos"]:
                if cid not in (j["a"], j["b"]):
                    continue
                achados.append((reg["semana"], j["a"], j["b"], j["ida"][0], j["ida"][1]))
                if j.get("volta"):
                    # a volta e guardada do ponto de vista de `a`: gols dele primeiro
                    achados.append((reg["semana"], j["b"], j["a"], j["volta"][1], j["volta"][0]))
    return sorted(achados, key=lambda x: x[0])


def forma_do_clube(G, cid, quantos=FORMA_DO_RIVAL):
    """Os ultimos `quantos` resultados de um clube qualquer, mais antigo primeiro, no formato de
    `resultados.forma` do Painel: [{"letra": V|E|D, "descricao": "fora 2 x 1 Santos (fora)"}].
    Vazio quando o clube ainda nao jogou na temporada (o save recem-virado, o clube de fora que
    ainda nao entrou em campo)."""
    out = []
    for _ordem, casa, fora, gc, gf in _resultados_do_clube(G, cid)[-quantos:]:
        em_casa = casa == cid
        gm, gs = (gc, gf) if em_casa else (gf, gc)
        adv = fora if em_casa else casa
        out.append({"letra": "V" if gm > gs else ("E" if gm == gs else "D"),
                    "descricao": "%s %d x %d %s (%s)" % ("casa" if em_casa else "fora", gm, gs,
                                                         eng.nome_clube(G, adv),
                                                         "em casa" if em_casa else "fora")})
    return out


def _estadio_do_jogo(G, item):
    """O estadio do mandante do jogo: nome e capacidade; em campo neutro, so `neutro: true`."""
    meu = G["clube"]
    mandante = {"casa": meu, "fora": item.get("adversario_id")}.get(item["mando"])
    c = G["clubes"].get(mandante) if mandante is not None else None
    if not c:
        return {"nome": None, "capacidade": None, "neutro": True}
    return {"nome": c["estadio"], "capacidade": int(c["capacidade"]), "neutro": False}


def _com_dados_do_jogo(G, jogos):
    """Acrescenta a cada jogo da semana o que o hero da Central quer saber do confronto:
    `forma_adversario` (ultimos 5 do rival em qualquer competicao), `classico` (derbi no
    motor: eng.eh_classico), `estadio` (do mandante) e `poupar` (a semana tem liga/estadual em
    pontos corridos E copa/mata-mata: a dica de poupar o time no campeonato)."""
    meu = G["clube"]
    poupar = (any(j["competicao_formato"] == "pontos" for j in jogos)
              and any(j["competicao_formato"] != "pontos" for j in jogos))
    formas = {}
    for j in jogos:
        adv = j["adversario_id"]
        if adv not in formas:
            formas[adv] = forma_do_clube(G, adv) if adv is not None else []
        j["forma_adversario"] = formas[adv]
        j["classico"] = adv is not None and eng.eh_classico(G, meu, adv)
        j["estadio"] = _estadio_do_jogo(G, j)
        j["poupar"] = poupar
    return jogos


def jogos_semana(G):
    """Os jogos do meu clube nesta semana, na ordem em que a semana joga (pode
    ser mais de um: ida e volta da copa mais a liga). Vazio na pre-temporada,
    na semana livre e com a temporada encerrada.

    Cada item traz a competicao (nome, chave, formato), o mando, o adversario e,
    conforme o caso: `em_jogo` (liga e primeira fase do estadual), `perna`,
    `agregado`, `espera`, `premio_fase` e `proxima_fase` (mata-mata) ou `grupo`
    (a tabela do meu grupo), e todos levam `forma_adversario`, `classico`, `estadio` e
    `poupar` (_com_dados_do_jogo). A fonte e a mesma da fila do intervalo
    (meus_jogos_ao_vivo), entao mando e campo batem com o que a semana joga."""
    if G.get("fase") not in ("liga", "estadual") or eng.temporada_encerrada(G):
        return []
    fila = eng.meus_jogos_ao_vivo(G)
    jogos = [_jogo_da_semana(G, jg) for jg in fila]
    # o que a fila deixa de fora, mas a semana joga (Intercontinental: o
    # confronto so existe na hora do jogo)
    vistas = {jg["comp"] for jg in fila}
    for comp, casa, _fora in eng.jogos_da_semana(G, G["clube"]):
        if comp in vistas or casa is not None or comp not in G["copas"]:
            continue
        cp = G["copas"][comp]
        item = {"competicao": cp["nome"], "fase": eng.fase_da_copa(cp), "fase_n": cp["fase"] + 1,
                "fase_total": len(cp["semanas"]), "mando": "neutro", "adversario_id": None,
                "adversario": None, "perna": "unica", "agregado": None, "espera": None,
                "premio_fase": eng.PREMIO_COPA.get(comp) or None, "proxima_fase": None,
                "final": len(cp["vivos"]) == 2, "em_jogo": None, "grupo": None}
        item.update(competicao(G, comp))
        jogos.append(item)
    copinha = _jogo_da_copinha(G)
    if copinha:
        jogos.append(copinha)
    return _com_dados_do_jogo(G, jogos)


def _cansados(xi):
    """Titulares do XI com fisico abaixo de 70, o mais cansado primeiro."""
    return [{"id": j["id"], "nome": j["nome"], "curto": j["curto"], "iniciais": j["iniciais"],
             "pos": j["pos"], "vaga": j["vaga"], "cond": j["cond"]}
            for j in sorted(xi, key=lambda x: x["cond"]) if j["cond"] < LIMITE_CANSADO]



def painel():
    G = SESSAO.exigir()
    d = SESSAO.diagnostico(recarregar=True)
    xi, vazias = _xi(G, d)
    return {
        "cabecalho": cabecalho(G),
        "prontidao": _prontidao(G, d),
        "proximo": _proximo(G, d),
        "escalacao": {"formacao": d["formacao"], "tatica": d["tatica"], "auto": d["auto"],
                      "estado": d["estado"], "jogadores": xi, "vagas_abertas": vazias},
        "objetivo": _objetivo(G),
        "tabela": _tabela(G),
        "destaques": _destaques(G),
        "resultados": _resultados(G),
        "noticias": _noticias(G),
        "jogos_semana": jogos_semana(G),
        "cansados": _cansados(xi),
        "contratos": _contratos_acabando(G),
        "aposentadoria": _aposentadoria_meu(G),
        "propostas_jogadores": _propostas_jogadores(G),
        "propostas_emprego": _propostas_emprego(G),
        "patrocinio_vago": ([eng.NOME_ESPACO[e] for e in eng.espacos_vagos(G, G["clubes"][G["clube"]])]
                            or None),
        "selecao": _selecao(G),
        "mundo": _mundo(G, 6),
    }


def _selecao(G):
    """Data FIFA desta semana com gente minha convocada: faixa no Painel."""
    cv = eng.convocacao_atual(G)
    if not cv:
        return None
    c = G["clubes"][G["clube"]]
    meus = [G["jogadores"][p] for p in c["elenco"]
            if p in G["jogadores"] and G["jogadores"][p].get("convocado")]
    if not meus:
        return None
    return {"titulo": "Data FIFA: %s %s" % (
                eng.plural(len(meus), "convocado"), "desfalca o time" if len(meus) == 1
                else "desfalcam o time"),
            "detalhe": "%s. Fora de todos os jogos desta semana; voltam na proxima, com moral em alta."
                       % ", ".join("%s (%s)" % (j["nome"], eng.SELECOES.get(j["convocado"], j["convocado"]))
                                   for j in meus),
            "nomes": [j["nome"] for j in meus]}


def _convocacoes(j):
    """Historico de selecao do jogador, o mais novo primeiro."""
    hist = j.get("convocacoes") or []
    if not hist and not j.get("convocado"):
        return None
    por_selecao = {}
    for h in hist:
        nome = eng.SELECOES.get(h["selecao"], h["selecao"])
        por_selecao[nome] = por_selecao.get(nome, 0) + 1
    return {"total": len(hist),
            "agora": eng.SELECOES.get(j["convocado"], j["convocado"]) if j.get("convocado") else None,
            "resumo": ", ".join("%s: %s" % (k, eng.plural(v, "convocacao", "convocacoes"))
                                for k, v in por_selecao.items()),
            "lista": ["%s · %d, semana %d" % (eng.SELECOES.get(h["selecao"], h["selecao"]),
                                              h["temporada"], h["semana"])
                      for h in reversed(hist[-8:])]}


def _propostas_emprego(G):
    """Clubes querendo o treinador: faixa no Painel com aceitar/recusar."""
    agora = eng.semana_absoluta(G)
    return [{"id": o["id"], "clube": o["clube"], "divisao": o["divisao"],
             "liga": eng.nome_da_liga(G, o["divisao"]), "reputacao": o["reputacao"],
             "semanas": max(0, o["vence"] - agora)}
            for o in eng.propostas_emprego(G)]


ROTULO_FEED = {"resultado": "Resultado", "tabela": "Classificacao", "copa": "Copa",
               "titulo": "Titulo", "mercado": "Mercado", "lesao": "Lesao",
               "abertura": "Brasileirao", "tecnico": "Treinador",
               "premio": "Premio", "caos": "Plantao", "selecao": "Selecao",
               "aposentadoria": "Despedida"}


def _mundo(G, quantas):
    """O feed do resto do futebol, do mais novo para o mais velho."""
    return _com_competicao(G, [
        {"texto": f["texto"], "tipo": f["tipo"], "rotulo": ROTULO_FEED.get(f["tipo"], ""),
         "quando": ("semana %d" % f["s"]) if f["t"] == G["temporada"]
                   else "%d, semana %d" % (f["t"], f["s"]),
         "_gravada": [f.get("comp"), f.get("sub")]}
        for f in reversed(G.get("feed", [])[-quantas:])])


def _propostas_jogadores(G):
    """Aviso do Painel: propostas da semana pelos meus jogadores. Antes elas so
    apareciam para quem abria a Vitrine do Mercado."""
    ofertas = eng.propostas_recebidas(G)
    if not ofertas:
        return None
    return {"total": len(ofertas),
            "itens": [{"jogador": _corta(j["nome"], 22), "pos": j["pos"], "clube": cl["nome"],
                       "valor": eng.din(v)} for j, cl, v in ofertas[:3]],
            "texto": ("1 proposta nesta semana" if len(ofertas) == 1
                      else "%d propostas nesta semana" % len(ofertas))
                     + ": valem so ate avancar a semana."}


def _pararam_meus(G):
    """Depois da virada, na pre-temporada e no estadual: quem do meu clube pendurou as
    chuteiras (a noticia sozinha some do bloco da Central quando chegam as novas)."""
    if G.get("fase") not in ("entretemporada", "estadual"):
        return None
    meus = [r for r in (G.get("aposentados") or [])
            if r.get("meu") and r["t"] == G["temporada"] - 1]
    if not meus:
        return None
    meus.sort(key=lambda r: -r["pico"])
    return {"tipo": "pararam", "ids": [],
            "jogadores": [{"id": r["id"], "nome": _corta(r["nome"], 22), "pos": r["pos"],
                           "idade": r["idade"], "ovr": r["ovr"], "onde": ""} for r in meus[:6]],
            "extras": max(0, len(meus) - 6), "estado": "atencao",
            "texto": ("1 jogador seu pendurou as chuteiras na virada do ano." if len(meus) == 1
                      else "%d jogadores seus penduraram as chuteiras na virada do ano." % len(meus))}


def _aposentadoria_meu(G):
    """Faixa da Central: os jogadores MEUS (do elenco, emprestados a mim e os que cedi por
    emprestimo) que ja avisaram que pendurem as chuteiras ao fim desta temporada. Fica na
    Central a temporada inteira, ate a virada: o aviso nao pode depender de abrir uma aba."""
    meus = [j for j in G["jogadores"].values()
            if j.get("pendura_anunciada") and j.get("pendura") == G["temporada"]
            and eng.e_meu_jogador(G, j)]
    if not meus:
        return _pararam_meus(G)
    meus.sort(key=lambda j: -j["ovr"])
    c_meu = G["clube"]
    return {"tipo": "aviso", "ids": [j["id"] for j in meus],
            "jogadores": [{"id": j["id"], "nome": _corta(j["nome"], 22), "pos": j["pos"],
                           "idade": j["idade"], "ovr": j["ovr"],
                           "onde": ("emprestado a " + eng.nome_clube(G, j["clube"])
                                    if j.get("dono") == c_meu and j.get("clube") in G["clubes"] else "")}
                          for j in meus[:6]],
            "extras": max(0, len(meus) - 6),
            "estado": "atencao",
            "texto": ("1 jogador seu vai pendurar as chuteiras ao fim da temporada." if len(meus) == 1
                      else "%d jogadores seus vao pendurar as chuteiras ao fim da temporada." % len(meus))}


def _contratos_acabando(G):
    """Aviso do Painel: quem esta no ultimo ano (ou ja venceu) e sai de graca
    se ninguem renovar. Os ids vao para a fila de renovacao, um apos o outro."""
    c = G["clubes"][G["clube"]]
    js = [G["jogadores"][p] for p in c["elenco"]
          if not G["jogadores"][p].get("dono") and G["jogadores"][p]["contrato"] <= 1]
    if not js:
        return None
    js.sort(key=lambda j: (j["contrato"], -j["ovr"]))
    vencidos = sum(1 for j in js if j["contrato"] <= 0)
    return {"ids": [j["id"] for j in js],
            "jogadores": [{"id": j["id"], "nome": _corta(j["nome"], 22), "pos": j["pos"],
                           "ovr": j["ovr"], "vencido": j["contrato"] <= 0} for j in js[:5]],
            "extras": max(0, len(js) - 5),
            "estado": "critico" if vencidos else "atencao",
            "texto": (("1 contrato vencido: sai quando o ano comecar." if vencidos == 1 else
                       "%d contratos vencidos: saem quando o ano comecar." % vencidos) if vencidos
                      else ("1 jogador no ultimo ano de contrato: sai de graca no fim da temporada."
                            if len(js) == 1 else
                            "%d jogadores no ultimo ano de contrato: saem de graca no fim da "
                            "temporada." % len(js)))}


# ============================================================================
# DAQUI PARA BAIXO: as telas migradas depois do Painel.
#
# Todas seguem a mesma forma - devolvem o que a tela desenha e mais nada. O
# que for regra (quem pode subir da base, quanto custa a multa) continua sendo
# pergunta para o motor, nunca conta refeita aqui.
# ============================================================================

def _limpo(txt):
    return LIMPA_COR.sub("", txt or "").strip()


def _tag_ovr(ovr):
    """A mesma escada de cor do tkinter: so o extremo merece destaque."""
    if ovr >= 80:
        return "top"
    if ovr >= 70:
        return "ok"
    if ovr < 55:
        return "fraco"
    return ""


# --------------------------------------------------------------------- elenco
def _situacao_jogo(j):
    """O que tira ou ameaca tirar o jogador do proximo jogo."""
    if j["lesao"] > 0:
        return "lesionado, %s" % eng.plural(j["lesao"], "semana")
    if j.get("convocado"):
        return "na selecao (%s)" % eng.SELECOES.get(j["convocado"], j["convocado"])
    if j["suspensao"] > 0:
        comps = [NOME_COMP_CURTO.get(k, k) for k in eng.COMPETICOES if j.get("susp", {}).get(k, 0) > 0]
        return "suspenso (%s)" % ", ".join(comps)
    pend = [NOME_COMP_CURTO.get(k, k) for k, v in (j.get("amar") or {}).items() if v == 2]
    if pend:
        return "pendurado (%s)" % ", ".join(pend)
    return ""


def _situacao_mercado(j):
    """Contrato e vitrine: o que o mercado ve dele."""
    if j["contrato"] <= 0 and not j.get("dono"):
        return "sem contrato"
    if j.get("dono"):
        return "emprestado a nos"
    if j["listado"]:
        return "a venda por %s" % eng.din(j["listado"])
    return ""


NOME_COMP_CURTO = {"liga": "liga", "copa": "Copa do Brasil", "lib": "Libertadores",
                   "sul": "Sul-Americana", "estadual": "estadual", "ext": "liga"}


def _linha_elenco(G, j):
    sit = _limpo(eng.situacao(G, j))
    if not sit and j["listado"]:
        sit = "a venda por %s" % eng.din(j["listado"])
    ultimo_ano = j["contrato"] <= 1 and not j.get("dono")
    estado = "critico" if (j["lesao"] or j["suspensao"] or j.get("convocado")) else ""
    return {
        "id": j["id"], "pos": j["pos"], "nome": j["nome"], "idade": j["idade"],
        "ovr": j["ovr"], "cond": j["cond"],
        # a leitura do olheiro (a mesma da ficha): o potencial nao e mostrado cru
        "teto": eng.scout(G, j),
        "salario": eng.din(j["salario"]), "salario_num": int(j["salario"]),
        "valor": eng.din(j["valor"]), "valor_num": int(j["valor"]),
        "contrato": j["contrato"], "ultimo_ano": ultimo_ano,
        "situacao": sit, "listado": bool(j["listado"]),
        "jogo": _situacao_jogo(j), "mercado": _situacao_mercado(j),
        "pendura": bool(j.get("pendura_anunciada") and j.get("pendura") == G["temporada"]),
        "emprestado_aqui": bool(j.get("dono")),
        "estado": estado, "tag": _tag_ovr(j["ovr"]),
        "capitao": bool(j["clube"] is not None and G["clubes"][j["clube"]].get("capitao") == j["id"]),
    }


def elenco():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    eng.capitao_de(G, c)
    jogs = G["jogadores"]
    ordem = sorted(c["elenco"], key=lambda p: (eng.POS.index(jogs[p]["pos"]), -jogs[p]["ovr"]))
    na_vitrine = sum(1 for p in c["elenco"] if jogs[p]["listado"])
    acabando = sum(1 for p in c["elenco"]
                   if jogs[p]["contrato"] <= 1 and not jogs[p].get("dono"))

    # quem eu cedi sai do elenco e sumiria da tela sem esta segunda lista
    cedidos = []
    for j in eng.cedidos(G, c):
        cedidos.append({
            "id": j["id"], "nome": j["nome"], "pos": j["pos"], "ovr": j["ovr"],
            "clube": G["clubes"][j["clube"]]["nome"],
            "emp_pct": j["emp_pct"],
            "custo": eng.din(j["salario"] * (100 - j["emp_pct"]) // 100),
            "opcao": eng.din(j["emp_opcao"]) if j.get("emp_opcao") else None,
            "tag": _tag_ovr(j["ovr"]),
        })

    return {
        "cabecalho": cabecalho(G),
        "titulo": "Elenco",
        "subtitulo": "Duplo clique (ou Enter) na linha abre a ficha completa do jogador.",
        "mercado_aberto": eng.mercado_aberto(G),
        "metricas": [
            {"valor": len(c["elenco"]), "nome": "jogadores"},
            {"valor": "%.1f" % eng.media_elenco(G, c), "nome": "media de overall"},
            {"valor": eng.din(sum(G["jogadores"][p]["valor"] for p in c["elenco"]
                                  if not G["jogadores"][p].get("dono"))), "nome": "valor do elenco"},
            {"valor": na_vitrine, "nome": "na vitrine",
             "estado": "atencao" if na_vitrine else None},
            {"valor": acabando, "nome": "ultimo ano",
             "estado": "critico" if acabando else None},
        ],
        "jogadores": [_linha_elenco(G, jogs[p]) for p in ordem],
        "cedidos": cedidos,
    }


# ----------------------------------------------------------------------- base
def base():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    garotos = eng.elenco_base(G, c)
    foco = eng.foco_treino(G, c)
    prontos = sum(1 for j in garotos if eng.pronto_para_subir(G, c, j))

    linhas = []
    for j in garotos:
        if j["idade"] > eng.IDADE_BASE_MAX:
            sit, estado = "aos %d sobe ou sai" % (eng.IDADE_BASE_MAX + 1), "critico"
        elif eng.pronto_para_subir(G, c, j):
            sit, estado = "pronto para subir", "ok"
        elif j["idade"] >= eng.IDADE_BASE_MAX:
            sit, estado = "ultimo ano na base", "atencao"
        else:
            sit, estado = "ainda cru", ""
        linhas.append({
            "id": j["id"], "pos": j["pos"], "nome": j["nome"], "idade": j["idade"],
            "ovr": j["ovr"], "teto": eng.scout(G, j), "em_foco": j["id"] in foco,
            "situacao": sit, "estado": estado, "tag": _tag_ovr(j["ovr"]),
            "obs": int(j.get("obs", 0)),
        })

    return {
        "cabecalho": cabecalho(G),
        "titulo": "Base",
        "subtitulo": ("Formar em casa e o jeito mais barato de melhorar o time. "
                      "Aos %d anos o garoto sobe ou e liberado." % (eng.IDADE_BASE_MAX + 1)),
        "metricas": [
            {"valor": c["base"], "nome": "nivel da academia"},
            {"valor": "%d/%d" % (len(garotos), eng.vagas_base(c)), "nome": "vagas"},
            {"valor": prontos, "nome": "prontos p/ subir", "estado": "ok" if prontos else None},
            {"valor": eng.din(eng.custo_base(G, c)), "nome": "bolsa por semana"},
        ],
        "garotos": linhas,
        "elenco_profissional": len(c["elenco"]),
        "teto_profissional": eng.limite_elenco(c),
        "peneira": _peneira(G, c),
        "candidatos": [{"cid": k["cid"], "nome": k["nome"], "pos": k["pos"], "idade": k["idade"],
                        "ovr": k["ovr"], "faixa": eng.faixa_candidato(G, c, k), "regiao": k["regiao"],
                        "semanas": max(0, k["vence"] - eng.semana_absoluta(G))}
                       for k in eng.candidatos_base(G, c)],
        "vagas_livres": max(0, eng.vagas_base(c) - len(garotos)),
        "revelados": _revelados(G, c),
    }


def _peneira(G, c):
    pen = eng.peneira(c)
    regioes = [{"id": k, "nome": r["nome"], "custo": eng.din(r["custo"]),
                "vies": ", ".join(r["vies"]),
                "talento": ("alto" if r["talento"] >= 1.0 else
                            "bom" if r["talento"] >= 0.9 else "medio")}
               for k, r in eng.REGIOES_PENEIRA.items()]
    atual = None
    if pen:
        r = eng.REGIOES_PENEIRA[pen["regiao"]]
        faltam = eng.PENEIRA_A_CADA - pen.get("semanas", 0) % eng.PENEIRA_A_CADA
        atual = {"regiao": pen["regiao"], "nome": r["nome"], "foco": pen.get("foco"),
                 "custo": eng.din(r["custo"]), "proxima": faltam}
    return {"atual": atual, "regioes": regioes, "posicoes": list(eng.POS),
            "a_cada": eng.PENEIRA_A_CADA, "vale": eng.CANDIDATO_VALE}


def _revelados(G, c):
    """Quem a academia formou: como subiu e como esta hoje."""
    fora = []
    for r in reversed(c.get("revelados", [])):
        j = G["jogadores"].get(r["id"])
        if j and j.get("clube") in G["clubes"]:
            onde = G["clubes"][j["clube"]]["nome"]
        elif j:
            onde = "sem clube"
        else:
            onde = "parou de jogar"
        fora.append({"nome": r["nome"], "pos": r["pos"], "temporada": r["temporada"],
                     "ovr_subida": r["ovr"], "ovr_hoje": j["ovr"] if j else None, "onde": onde,
                     "em_casa": bool(j and j.get("clube") == c["id"])})
    return fora


# --------------------------------------------------------------------- tabela
BRASIL, ESTADUAIS, AMERICA_SUL, EUROPA, OUTRAS, MUNDIAL = (
    "Brasil", "Estaduais", "America do Sul", "Europa", "Outras ligas", "Mundial")


def regiao_liga(codigo):
    """Em que grupo do seletor a liga aparece."""
    if codigo in eng.DIVISOES_BR:
        return BRASIL
    if codigo in eng.CODIGOS_SUL:
        return AMERICA_SUL
    if codigo in eng.ORDEM_LIGAS_EXT:
        return EUROPA
    return OUTRAS


def regiao_copa(chave, cp):
    if chave in ("copa", "supercopa"):
        return BRASIL
    if chave in ("lib", "sul", "recopa"):
        return AMERICA_SUL
    if chave in ("ucl", "uel", "supercopa_uefa"):
        return EUROPA
    if chave in ("intercontinental", "mundial"):
        return MUNDIAL
    return regiao_liga(cp.get("pais", ""))


def _torneios(G):
    """Os quatro pontos fixos e os estaduais do ano, no mesmo seletor."""
    out = [{"id": "liga:" + d, "nome": "Serie " + d, "grupo": BRASIL,
            **competicao(G, "liga", div=d)} for d in "ABCD"]
    for chave, est in sorted(eng.estaduais(G).items(),
                             key=lambda kv: (-len(kv[1]["times"]), kv[1]["nome"])):
        out.append({"id": "est:" + str(chave), "nome": est["nome"], "grupo": ESTADUAIS,
                    **competicao(G, "estadual", est=est)})
    ext = [{"id": "liga:" + k, "nome": l["nome"], "grupo": regiao_liga(k),
            **competicao(G, "liga", div=k)} for k, l in eng.ligas_ext(G).items()]
    ordem = (AMERICA_SUL, EUROPA, OUTRAS)
    out += sorted(ext, key=lambda t: ordem.index(t["grupo"]))
    return out


def _liga_por_id(G, alvo):
    if alvo and alvo.startswith("est:"):
        return eng.estaduais(G).get(alvo[4:])
    if alvo and alvo.startswith("ext:") and alvo[4:] in G["ligas"]:
        return G["ligas"][alvo[4:]]
    div = (alvo or "")[5:] if alvo and alvo.startswith("liga:") else None
    if div not in G["ligas"]:
        div = G["clubes"][G["clube"]]["divisao"]
    return G["ligas"][div]


# --------------------------------------------------------------- estatisticas
TOP_ESTAT = 10


def estatisticas(alvo=None):
    """O guia do campeonato: artilharia, assistencias, participacoes, nota
    media (so quem jogou metade das rodadas, como os premios), cartoes e os
    ataques e defesas. Os numeros de jogador sao do ano inteiro (liga,
    estadual e copas), de quem esta hoje nos clubes da liga."""
    G = SESSAO.exigir()
    liga = _liga_por_id(G, alvo if alvo and alvo.startswith("liga:") else None)
    div = next((d for d, l in G["ligas"].items() if l is liga), G["clubes"][G["clube"]]["divisao"])
    rodadas = max((int(t.get("j", 0)) for t in liga["tabela"].values()), default=0)
    minimo = max(1, (rodadas + 1) // 2)
    jogadores = []
    for cid in liga["times"]:
        cl = G["clubes"][cid]
        for pid in cl["elenco"]:
            j = G["jogadores"].get(pid)
            if j and not eng.da_base(j) and int(j.get("j", 0)) > 0:
                jogadores.append((j, cl))

    def ranking(chave, valor, filtro=lambda j: True, fmt=str):
        lista = sorted((x for x in jogadores if filtro(x[0]) and valor(x[0]) > 0),
                       key=lambda x: (-valor(x[0]), int(x[0]["j"]), x[0]["nome"]))[:TOP_ESTAT]
        return {"id": chave, "itens": [{"id": j["id"], "nome": j["nome"], "pos": j["pos"], "clube": cl["nome"],
                                        "meu": cl["id"] == G["clube"], "jogos": int(j["j"]),
                                        "valor": fmt(valor(j)), "num": valor(j)} for j, cl in lista]}

    rankings = [
        dict(ranking("gols", lambda j: int(j["g"])), titulo="Artilharia"),
        dict(ranking("assist", lambda j: int(j["a"])), titulo="Assistencias"),
        dict(ranking("participa", lambda j: int(j["g"]) + int(j["a"])), titulo="Participacao em gols"),
        dict(ranking("nota", lambda j: eng.media_nota(j) or 0.0,
                     filtro=lambda j: int(j.get("nota_j", 0)) >= minimo, fmt=lambda v: "%.2f" % v),
             titulo="Nota media", sub="minimo de %s" % eng.plural(minimo, "jogo")),
        dict(ranking("amarelos", lambda j: int(j["ca"])), titulo="Cartoes amarelos"),
        dict(ranking("vermelhos", lambda j: int(j["cv"])), titulo="Cartoes vermelhos"),
    ]
    times = [(G["clubes"][int(k)], t) for k, t in liga["tabela"].items() if int(k) in G["clubes"]]

    def ranking_time(chave, titulo, valor, crescente=False):
        lista = sorted(times, key=lambda x: (valor(x[1]) if crescente else -valor(x[1]), x[0]["nome"]))[:TOP_ESTAT]
        return {"id": chave, "titulo": titulo, "itens": [
            {"id": cl["id"], "nome": cl["nome"], "pos": "", "clube": cl["nome"], "meu": cl["id"] == G["clube"],
             "jogos": int(t.get("j", 0)), "valor": str(valor(t)), "num": valor(t)} for cl, t in lista]}

    if rodadas:
        rankings.append(ranking_time("ataque", "Melhor ataque", lambda t: int(t.get("gp", 0))))
        rankings.append(ranking_time("defesa", "Melhor defesa", lambda t: int(t.get("gc", 0)), crescente=True))
    return {
        "cabecalho": cabecalho(G), "titulo": "Estatisticas",
        "subtitulo": "%s · %s · numeros do ano em todas as competicoes" % (
            eng.nome_da_liga(G, div), eng.plural(rodadas, "rodada")),
        "alvo": "liga:" + div,
        "torneios": [t for t in _torneios(G) if t["id"].startswith("liga:")],
        "rankings": rankings,
    }


def _chave_do_meu_estadual(G):
    """estaduais() e um dicionario; meu_estadual() devolve o valor, sem a chave.
    Quem seleciona o torneio na tela precisa da chave, entao ela vem daqui."""
    meu = G.get("clube")
    for chave, est in eng.estaduais(G).items():
        if meu in est["times"]:
            return chave
    return None


def tabela(alvo=None):
    G = SESSAO.exigir()
    meu = G["clube"]
    if alvo is None:
        chave = _chave_do_meu_estadual(G) if G["fase"] == "estadual" else None
        alvo = ("est:" + str(chave) if chave
                else "liga:" + G["clubes"][meu]["divisao"])
    liga = _liga_por_id(G, alvo)
    if liga is None:
        return {"cabecalho": cabecalho(G), "titulo": "Classificacao", "torneios": _torneios(G),
                "alvo": alvo, "legenda": None, "linhas": [], "vazio": "Torneio nao encontrado.",
                "competicao_chave": "outra", "competicao_formato": FORMATO_PONTOS}

    e_estadual = "campeao" in liga
    if e_estadual:
        legenda = ("%s - campeao: %s" % (liga["nome"], G["clubes"][liga["campeao"]]["nome"])
                   if liga["campeao"] else
                   "%s - %s" % (liga["nome"], eng.etapa_estadual(liga)))
    else:
        legenda = "rodada %d de %d" % (liga["rodada"], len(liga["rodadas"]))

    # estadual com grupos: uma tabela por grupo, a posicao contada dentro dele
    blocos = [(None, liga)]
    if e_estadual and liga.get("grupos"):
        blocos = [("Grupo " + "ABCDEFGH"[g], eng.subtabela(liga, ids))
                  for g, ids in enumerate(liga["grupos"])]
    vagas = eng.vagas_por_grupo(liga) if e_estadual else 0

    linhas, grupos = [], []
    if liga["rodada"] > 0 or not e_estadual:
        for nome_grupo, bloco in blocos:
            ordem = eng.classificacao(G, bloco)
            do_grupo = []
            for i, cid in enumerate(ordem, 1):
                t = liga["tabela"][str(cid)]
                if e_estadual:
                    # verde: vai ao mata-mata (ou, em save antigo, e o lider)
                    zona = "alta" if i <= vagas else ""
                else:
                    # liga de fora nao tem rebaixamento no jogo: so o verde de cima
                    rebaixa = eng.tem_rebaixamento(liga.get("div"))
                    zona = "alta" if i <= vagas_topo(liga.get("div"))[0] else (
                        "baixa" if rebaixa and i > len(ordem) - 4 else "")
                do_grupo.append({"pos": i, "clube": G["clubes"][cid]["nome"], "p": t["p"],
                                 "j": t["j"], "v": t["v"], "e": t["e"], "d": t["d"],
                                 "gp": t["gp"], "gc": t["gc"], "sg": t["gp"] - t["gc"],
                                 "eu": cid == meu, "zona": zona, "grupo": nome_grupo,
                                 "zona_texto": rotulo_zona(zona, liga.get("div"), e_estadual)})
            linhas.extend(do_grupo)
            if nome_grupo:
                grupos.append({"nome": nome_grupo, "linhas": do_grupo})

    return {
        **competicao_do_alvo(G, alvo),
        "cabecalho": cabecalho(G),
        "titulo": "Classificacao",
        "subtitulo": "as quatro series e os %d estaduais do ano" % len(eng.estaduais(G)),
        "torneios": _torneios(G),
        "alvo": alvo,
        "legenda": legenda,
        "vazio": None if linhas else "Este torneio ainda nao comecou.",
        "linhas": linhas,
        "grupos": grupos or None,
    }


# ---------------------------------------------------------------------- copas
def copas():
    G = SESSAO.exigir()
    itens = []
    for chave, cp in G["copas"].items():
        if cp["campeao"]:
            itens.append({**competicao(G, chave), "id": chave, "nome": cp["nome"], "encerrada": True,
                          "campeao": G["clubes"][cp["campeao"]]["nome"],
                          "fase": None, "clubes": 0, "proxima": None,
                          "vivo": cp["campeao"] == G["clube"]})
            continue
        n = len(cp["vivos"]) + len(cp.get("espera", []))
        itens.append({
            **competicao(G, chave),
            "id": chave, "nome": cp["nome"], "encerrada": False, "campeao": None,
            "fase": eng.fase_da_copa(cp), "clubes": n,
            "proxima": eng.proxima_semana_copa(cp),
            "vivo": eng.vivo_na_copa(cp, G["clube"]),
        })
    return {"cabecalho": cabecalho(G), "titulo": "Copas", "copas": itens}


# ------------------------------------------------------------------- financas
# o que cada linha do extrato quer dizer, em uma frase
DICA_EXTRATO = {
    "tv": "fixo toda semana: depende da serie e da reputacao do clube",
    "patrocinio": "contratos master e de uniforme, por semana (veja Patrocinio)",
    "patrocinio_bonus": "pago na virada a quem bateu a meta do contrato",
    "bilheteria": "jogos em casa: publico vezes ingresso (veja Estadio)",
    "socios": "mensalidade do socio-torcedor, por semana: numero de socios vezes a mensalidade (voce escolhe o preco na tela de Financas)",
    "premio_liga": "paga na virada do ano, pela posicao final",
    "premio_estadual": "so o campeao recebe",
    "premio_copa": "passar de fase, vice e campeao das copas",
    "operacao_jogo": "parte da renda de cada jogo em casa: seguranca, staff e arbitragem",
    "premio_grupo": "cada vitoria na fase de grupos do continental",
    "premio_copinha": "campeao e vice da Copinha (sub-20), no comeco do ano",
    "vendas": "passes vendidos",
    "emprestimos": "taxas de emprestimo pagas e recebidas",
    "folha": "salarios do elenco e bolsa da base",
    "estrutura": "CT, base, medico, manutencao do estadio e operacao do clube",
    "bicho": "premio prometido ao elenco, pago a cada vitoria (veja Bicho)",
    "treino": "treino individual dos jogadores marcados",
    "peneira": "peneira regional da base",
    "compras": "passes comprados",
    "rescisoes": "multas de quem foi dispensado",
    "obras": "ampliacao do estadio",
    "infra": "niveis de CT, base e medico",
}


def _credito(G):
    """Credito do clube: o que esta em aberto, ou o limite e as simulacoes."""
    cr = eng.credito(G)
    juros = "%d%% ao mes" % round(eng.CREDITO_JUROS * 100)
    if cr:
        return {"ativo": {"valor": eng.din(cr["valor"]), "saldo": eng.din(cr["saldo"]),
                          "parcela": eng.din(cr["parcela"]), "restantes": int(cr["restantes"]),
                          "meses": int(cr["meses"]), "atrasos": int(cr.get("atrasos", 0)),
                          "quitar": eng.din(cr["saldo"])},
                "limite": None, "limite_num": 0, "juros": juros, "prazos": []}
    limite = eng.limite_credito(G)
    return {"ativo": None, "limite": eng.din(limite), "limite_num": int(limite), "juros": juros,
            "minimo_num": eng.CREDITO_MINIMO,
            "prazos": [{"meses": m, "parcela_do_limite": eng.din(eng.parcela_credito(limite, m))}
                       for m in eng.CREDITO_PRAZOS]}


def _extrato(G, c):
    """O ano do clube em categorias; a soma fecha com o caixa (test_extrato)."""
    st = eng.stats_ano(G)
    ex = st.get("extrato", {})
    entradas, saidas = [], []
    for chave, rotulo in eng.EXTRATO:
        v = int(ex.get(chave, 0))
        if not v and chave not in ("tv", "patrocinio", "bilheteria", "folha", "estrutura"):
            continue
        linha = {"nome": rotulo, "valor": eng.din(v), "dica": DICA_EXTRATO.get(chave, ""),
                 "estado": "ok" if v > 0 else ("critico" if v < 0 else "")}
        (entradas if v > 0 or chave in ("tv", "patrocinio", "bilheteria") else saidas).append(linha)
    resultado = int(c["dinheiro"]) - int(st["caixa_ini"])
    # save de versao anterior: o ano comecou antes do extrato existir, e o que
    # andou antes fica numa linha propria em vez de a conta nao fechar
    antes = resultado - sum(int(v) for v in ex.values())
    if antes:
        (entradas if antes > 0 else saidas).append({
            "nome": "Antes do extrato", "valor": eng.din(antes),
            "dica": "movimentos deste ano feitos numa versao anterior do jogo, sem categoria",
            "estado": "ok" if antes > 0 else "critico"})
    return {"temporada": int(G["temporada"]), "entradas": entradas, "saidas": saidas,
            "caixa_ini": eng.din(st["caixa_ini"]), "caixa": eng.din(c["dinheiro"]),
            "resultado": eng.din(resultado), "estado": "ok" if resultado >= 0 else "critico"}


def _linha_patrocinio(G, oferta):
    return {"empresa": oferta["empresa"], "perfil": oferta["perfil"],
            "semanal": eng.din(oferta["semanal"]),
            "temporadas": eng.plural(oferta["temporadas"], "temporada"),
            "meta": eng.TEXTO_META.get(oferta["meta"], oferta["meta"]),
            "bonus": eng.din(oferta["bonus"]) if oferta.get("bonus") else None,
            # o que o contrato rende num ano sem bonus (50 semanas com jogo e sem)
            "ano": eng.din(oferta["semanal"] * 50)}


def patrocinio(G, c):
    """Contratos em vigor e, nos espacos vagos, as tres propostas do ano."""
    contratos = c.get("patrocinios") or {}
    vigentes, vagos = [], []
    for espaco in eng.espacos_do_clube(c):
        k = contratos.get(espaco)
        if k:
            vigentes.append(dict(_linha_patrocinio(G, k), espaco=espaco, nome=eng.NOME_ESPACO[espaco]))
        else:
            vagos.append({"espaco": espaco, "nome": eng.NOME_ESPACO[espaco],
                          "ofertas": [dict(_linha_patrocinio(G, o), indice=i)
                                      for i, o in enumerate(eng.ofertas_patrocinio(G, c, espaco))]})
    return {"contratos": vigentes, "vagos": vagos,
            "explica": ("Contrato longo protege de um ano ruim; o fixo alto rende mais agora. "
                        "A meta paga o bonus na virada. Sem escolha, a proposta equilibrada "
                        "assina quando a bola rolar.")}


def _premiacao_em_jogo(G, c):
    """Quanto o clube ainda pode ganhar: a liga pela posicao de hoje e as copas vivas."""
    itens = []
    liga = G["ligas"].get(c["divisao"])
    if liga and liga["rodada"] > 0:
        pos = eng.posicao_na_liga(G, c["id"])
        itens.append({"nome": "%s, terminando em %do" % (eng.nome_da_liga(G, c["divisao"]), pos),
                      "valor": eng.din(eng.premio_liga(c["divisao"], pos)),
                      "dica": "campeao leva %s; cada posicao abaixo paga menos"
                              % eng.din(eng.premio_liga(c["divisao"], 1))})
    elif liga:
        itens.append({"nome": "%s, campeao" % eng.nome_da_liga(G, c["divisao"]),
                      "valor": eng.din(eng.premio_liga(c["divisao"], 1)),
                      "dica": "a liga ainda nao comecou; paga pela posicao final"})
    for chave, cp in G["copas"].items():
        if cp.get("campeao") is None and c["id"] in cp.get("vivos", []) and eng.PREMIO_COPA.get(chave):
            vivos = len(cp.get("vivos", []))
            fase = eng.premio_fase_copa(chave, vivos) if vivos > 2 else 0
            itens.append({"nome": "%s, se for campeao" % cp["nome"],
                          "valor": eng.din(eng.PREMIO_COPA[chave]),
                          "dica": ("passar desta fase paga %s; o vice leva %s"
                                   % (eng.din(fase), eng.din(eng.PREMIO_COPA[chave] * eng.FRACAO_VICE)))
                                  if fase else "o vice leva %s" % eng.din(eng.PREMIO_COPA[chave] * eng.FRACAO_VICE)})
    est = eng.meu_estadual(G)
    if est and G.get("fase") == "estadual" and not est.get("campeao"):
        itens.append({"nome": "%s, se for campeao" % est["nome"],
                      "valor": eng.din(eng.premio_estadual(est) + c["reputacao"] * 22_000),
                      "dica": "so o campeao recebe"})
    return itens


def financas():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    rec = eng.receita_semanal(G, c)
    folha = eng.folha_semanal(G, c)
    est = eng.custo_estrutura(c)
    # bilheteria entra pela media (dois jogos em casa por mes): sem ela o saldo
    # da semana ficava vermelho para quase todo clube grande
    bilh = eng.bilheteria_mensal_estimada(c) // 4
    saldo = rec + bilh - folha - est

    maiores = []
    for j in sorted([G["jogadores"][p] for p in c["elenco"]], key=lambda x: -x["salario"])[:6]:
        maiores.append({"id": j["id"], "nome": j["nome"], "pos": j["pos"],
                        "salario": eng.din(j["salario"]), "valor": eng.din(j["valor"]),
                        "obs": ("emprestado, pagamos %d%%" % j["emp_pct"]) if j.get("dono") else ""})
    jogs = [G["jogadores"][p] for p in c["elenco"]]
    proprios = [j for j in jogs if not j.get("dono")]

    return {
        "cabecalho": cabecalho(G),
        "titulo": "Financas",
        "credito": _credito(G),
        "extrato": _extrato(G, c),
        "linhas": [
            {"nome": "Cotas de TV", "valor": eng.din(eng.tv_semanal(c)), "estado": ""},
            {"nome": "Patrocinio", "valor": eng.din(rec - eng.tv_semanal(c)), "estado": ""},
            {"nome": "Bilheteria (media por semana)", "valor": eng.din(bilh), "estado": ""},
            {"nome": "Folha salarial", "valor": eng.din(-folha), "estado": "critico"},
            {"nome": "Estrutura e operacao", "valor": eng.din(-est), "estado": "critico"},
            {"nome": "Saldo medio da semana", "valor": eng.din(saldo),
             "estado": "ok" if saldo >= 0 else "critico", "destaque": True},
        ],
        "premiacao": _premiacao_em_jogo(G, c),
        "patrocinio": patrocinio(G, c),
        "bicho": _bicho(G, c),
        "mensal": _verba_mensal(G, c),
        "elenco": {"valor": eng.din(sum(j["valor"] for j in proprios)),
                   "folha_mes": eng.din(folha * 4), "jogadores": len(jogs),
                   "emprestados": len(jogs) - len(proprios)},
        "maiores": maiores,
        "socios": eng.socios_painel(G, c),
    }


def _bicho(G, c):
    """O bicho prometido ao elenco e o quanto cada nivel custa por vitoria hoje."""
    return {"nivel": eng.bicho_nivel(G),
            "niveis": [{"id": nivel, "rotulo": rotulo,
                        "custo": eng.din(eng.custo_bicho(G, c, nivel)),
                        "moral": moral}
                       for nivel, rotulo, _, moral in eng.BICHO]}


def _verba_mensal(G, c):
    """O mes do clube e, dele, o que sobra de verba para contratar."""
    orc = eng.orcamento_mensal(G, c)
    reserva = eng.reserva_custos(G, c)
    verba = eng.verba_contratacao(G, c)
    return {
        "linhas": [
            {"nome": "TV e patrocinio", "valor": eng.din(orc["tv"]), "estado": ""},
            {"nome": "Bilheteria (estimada, 2 jogos em casa)", "valor": eng.din(orc["bilheteria"]),
             "estado": ""},
            {"nome": "Socios", "valor": eng.din(orc["socios"]), "estado": ""},
            {"nome": "Folha salarial", "valor": eng.din(-orc["folha"]), "estado": "critico"},
            {"nome": "Estrutura e operacao", "valor": eng.din(-orc["estrutura"]), "estado": "critico"},
            {"nome": "Saldo do mes", "valor": eng.din(orc["saldo"]),
             "estado": "ok" if orc["saldo"] >= 0 else "critico", "destaque": True},
        ],
        "caixa": eng.din(c["dinheiro"]),
        "reserva": eng.din(reserva),
        "meses": eng.RESERVA_MESES,
        "verba": eng.din(verba),
        "estado": "ok" if verba > 0 else "critico",
        "explica": ("Do caixa, %s ficam guardados para %d meses de folha e custos - sem contar "
                    "receita nenhuma. O resto, %s, e a verba para contratar: gastando so ela, "
                    "a folha esta sempre paga. Salario de reforco entra na reserva antes do passe."
                    % (eng.din(reserva), eng.RESERVA_MESES, eng.din(verba))),
        "queima": (None if orc["saldo"] >= 0 else
                   "O caixa ja esta negativo e o mes fecha no vermelho em %s: venda alguem ou "
                   "corte folha." % eng.din(-orc["saldo"]) if c["dinheiro"] <= 0 else
                   "O mes fecha no vermelho em %s: sem vender ou cortar folha, o caixa dura "
                   "cerca de %d meses." % (eng.din(-orc["saldo"]),
                                           c["dinheiro"] // max(1, -orc["saldo"]))),
    }


# -------------------------------------------------------------- infraestrutura
ITENS_INFRA = [
    ("ct", "Centro de treinamento", "evolucao dos jogadores"),
    ("base", "Categorias de base", "qualidade das crias no fim do ano"),
    ("medico", "Departamento medico", "menos lesao e recuperacao mais rapida"),
]


def custo_infra(nivel):
    """A conta do proximo nivel. Uma funcao so, porque a tela mostra o preco e
    a rota cobra por ele - se divergissem, o usuario pagaria outro valor."""
    return int((nivel + 1) ** 2 * 900_000)


def infra():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    itens = []
    for chave, nome, desc in ITENS_INFRA:
        nivel = c[chave]
        custo = custo_infra(nivel) if nivel < 10 else None
        itens.append({"id": chave, "nome": nome, "descricao": desc, "nivel": nivel,
                      "maximo": 10, "custo": eng.din(custo) if custo else None,
                      "custo_num": custo,
                      "pode_pagar": bool(custo and custo <= c["dinheiro"])})
    return {"cabecalho": cabecalho(G), "titulo": "Infraestrutura",
            "subtitulo": "caixa %s" % eng.din(c["dinheiro"]), "itens": itens}


# ------------------------------------------------------------------- noticias
def noticias():
    G = SESSAO.exigir()
    itens = []
    for n, gravada in reversed(eng.noticias_com_comp(G, 25)):
        itens.append({"texto": _limpo(n).replace("\n", " "), "_gravada": gravada})
    return {"cabecalho": cabecalho(G), "titulo": "Noticias",
            "subtitulo": "o seu clube e o resto do futebol",
            "itens": _com_competicao(G, itens), "mundo": _mundo(G, 80),
            "aposentadoria": aposentadoria(G)}


# ---------------------------------------------------------------- aposentadoria
def _linha_aposentado(r):
    """Um aposentado para a tela: os campos soltos (a tela monta a frase) e o texto
    pronto do motor, o mesmo da noticia."""
    return {"nome": r["nome"], "pos": r["pos"], "idade": r["idade"], "clube": r["clube"],
            "temporada": r["t"], "ovr": r["ovr"], "pico": r["pico"],
            "jogos": r["jogos"], "gols": r["gols"], "premios": list(r["premios"]),
            "meu": bool(r.get("meu")), "texto": eng.texto_aposentadoria(r)}


def aposentadoria(G):
    """Quem pendura as chuteiras: os anunciados para o fim desta temporada e a lista
    dos aposentados da ultima virada (meu clube primeiro, depois o maior auge)."""
    anunciados = [j for j in G["jogadores"].values()
                  if j.get("pendura_anunciada") and j.get("pendura") == G["temporada"]]
    anunciados.sort(key=lambda j: (not eng.e_meu_jogador(G, j), -j.get("pico", j["ovr"])))
    registros = G.get("aposentados") or []
    ultima = max((r["t"] for r in registros), default=None)
    lista = sorted((r for r in registros if r["t"] == ultima),
                   key=lambda r: (not r.get("meu"), not r.get("br"), -r["pico"]))
    return {
        "anunciados": [{"id": j["id"], "nome": j["nome"], "pos": j["pos"], "idade": j["idade"],
                        "ovr": j["ovr"], "clube": eng.clube_do_aposentado(G, j),
                        "meu": eng.e_meu_jogador(G, j)} for j in anunciados],
        "temporada": ultima,
        "aposentados": [_linha_aposentado(r) for r in lista],
    }


def _sem_acento(texto):
    import unicodedata
    base = unicodedata.normalize("NFD", str(texto))
    return "".join(ch for ch in base if not unicodedata.combining(ch)).lower()


def buscar_aposentados(q, limite=8):
    """A busca por nome: quem ja se aposentou aparece como aposentado em vez de
    sumir. Mais recentes primeiro; sem acento e sem caixa."""
    G = SESSAO.exigir()
    chave = _sem_acento(q).strip()
    if len(chave) < 2:
        return []
    achados = [r for r in reversed(G.get("aposentados") or [])
               if chave in _sem_acento(r["nome"]) or chave in _sem_acento(r["clube"])]
    return [_linha_aposentado(r) for r in achados[:limite]]


# ----------------------------------------------------------------- calendario
# A temporada do meu clube semana a semana. Nada aqui e regra nova: a tabela
# da liga ja existe inteira, as copas guardam as semanas de cada fase, o
# estadual sabe as rodadas e o mata-mata, e a janela e as datas FIFA sao
# constantes do motor. Esta funcao so junta tudo numa linha do tempo.
#
# Regra: so jogos do clube ATUAL (G["clube"]), nada alem disso. Trocou de clube
# no meio do ano, todas as semanas - passadas e futuras - passam a ser as do
# clube novo. Por isso nada aqui le o placar_hist, que e do tecnico.

def _resultado(gm, gs):
    return "v" if gm > gs else ("e" if gm == gs else "d")


def _jogo_cal(G, comp, nome, detalhe, adv=None, mando=None, placar=None, formato=None, est=None):
    # o formato do jogo, nao o de hoje: grupo jogado de uma copa que ja esta no mata-mata
    return {"comp": comp, "competicao": nome, "detalhe": detalhe,
            **competicao(G, comp, est=est, formato=formato),
            # o nome curto: a competicao ja esta na linha, o sufixo de liga so poluia
            "adversario_id": adv, "adversario": G["clubes"][adv]["nome"] if adv is not None else None,
            "mando": mando, "placar": list(placar) if placar else None,
            "resultado": _resultado(*placar) if placar else None}


def _janela_da_semana(w):
    """Etiqueta de janela para a semana w da liga. A semana 1 nao 'abre': a
    janela vem aberta da pre-temporada e do estadual."""
    if w not in eng.JANELAS:
        return None
    if w + 1 not in eng.JANELAS:
        return "fecha"
    if w > 1 and w - 1 not in eng.JANELAS:
        return "abre"
    return "aberta"


def _semanas_do_estadual(G, est, meu):
    """{semana_est: [jogo]} do meu estadual: primeira fase pela tabela, mata-mata
    pelos confrontos (ou 'se classificar' enquanto a fase nao tem jogos)."""
    out = {}
    nome = est["nome"]
    nome1 = est.get("nome1") or "Primeira fase"
    resultados = est.get("resultados") or []
    for i, rodada in enumerate(est["rodadas"]):
        par = next((p for p in rodada if meu in p), None)
        if not par:
            continue
        casa, fora = par
        placar = None
        if i < len(resultados):
            r = next((r for r in resultados[i] if meu in r[:2]), None)
            if r:
                placar = (r[2], r[3]) if r[0] == meu else (r[3], r[2])
        out[i + 1] = [_jogo_cal(G, "estadual", nome, "%s, rodada %d" % (nome1, i + 1),
                                fora if casa == meu else casa,
                                "casa" if casa == meu else "fora", placar,
                                FORMATO_GRUPOS if est.get("grupos") else FORMATO_PONTOS, est)]
    mata = est.get("mata") or []
    # vivo no mata-mata: primeira fase em andamento, ou estou na ultima fase
    # com jogos e nao perdi
    com_jogos = [f for f in mata if f["jogos"]]
    if not com_jogos:
        vivo = not eng.estadual_terminado(est)
    else:
        meu_jogo = next((j for j in com_jogos[-1]["jogos"] if meu in (j["a"], j["b"])), None)
        vivo = bool(meu_jogo) and meu_jogo.get("venc") in (None, meu)
    for k, f in enumerate(mata):
        semana = eng.semana_da_fase(est, k)
        pernas = (("ida", "volta") if f["ida_volta"] else ("unico",))
        j = next((j for j in f["jogos"] if meu in (j["a"], j["b"])), None)
        for n, perna in enumerate(pernas):
            if j:
                adv = j["b"] if j["a"] == meu else j["a"]
                # ida (e jogo unico) na casa de a; volta na casa de b
                em_casa = (j["a"] == meu) if perna != "volta" else (j["b"] == meu)
                gols = j.get("volta") if perna == "volta" else j.get("ida")
                placar = None
                if gols:
                    placar = tuple(gols) if j["a"] == meu else (gols[1], gols[0])
                detalhe = f["nome"] if perna == "unico" else "%s, %s" % (f["nome"], perna)
                out.setdefault(semana + n, []).append(_jogo_cal(
                    G, "estadual", nome, detalhe, adv, "casa" if em_casa else "fora", placar,
                    FORMATO_MATA, est))
            elif not f["jogos"] and vivo:
                detalhe = f["nome"] if perna == "unico" else "%s, %s" % (f["nome"], perna)
                out.setdefault(semana + n, []).append(_jogo_cal(
                    G, "estadual", nome, detalhe + " (se classificar)", formato=FORMATO_MATA, est=est))
    return out


def _copas_futuras(G, meu):
    """{('liga'|'estadual', semana): [jogo]} das copas em que ainda estou vivo,
    da fase atual em diante. Adversario so quando ja saiu (grupo ou sorteio)."""
    out = {}
    for chave, cp in G["copas"].items():
        if not eng.vivo_na_copa(cp, meu):
            continue
        nome = cp["nome"]
        se = cp.get("semanas_est") or []
        if se and cp["fase"] < len(se):
            # Supercopa e Recopa: numa rodada do estadual (ou, se o estadual
            # acabou antes, na semana de liga que vem)
            onde = ("estadual", se[cp["fase"]]) if G["fase"] != "liga" else ("liga", G["semana"])
            par = next((p for p in eng.sorteio_da_copa(G, chave) if meu in p), None)
            adv = (par[1] if par[0] == meu else par[0]) if par else None
            out.setdefault(onde, []).append(_jogo_cal(G, chave, nome, eng.fase_da_copa(cp), adv,
                                                       "neutro" if adv is not None else None))
            continue
        if eng.em_grupos(cp):
            g = eng.grupo_de(cp, meu)
            nome_g = eng.FASE_LIGA if cp.get("formato") == "suico" else (g["nome"] if g else eng.FASE_GRUPOS)
            for r in range(cp["rodada_grupo"], len(cp["semanas_grupos"])):
                par = None
                if g and r < len(g["rodadas"]):
                    par = next((p for p in g["rodadas"][r] if meu in p), None)
                adv = mando = None
                if par:
                    adv = par[1] if par[0] == meu else par[0]
                    mando = "neutro" if cp.get("neutro") else ("casa" if par[0] == meu else "fora")
                out.setdefault(("liga", cp["semanas_grupos"][r]), []).append(_jogo_cal(
                    G, chave, nome, "%s, rodada %d" % (nome_g, r + 1), adv, mando,
                    formato=FORMATO_GRUPOS))
            for k in range(cp["fase"], len(cp["semanas"])):
                fases = cp.get("fases")
                fase = fases[k] if fases and k < len(fases) else "Mata-mata"
                out.setdefault(("liga", cp["semanas"][k]), []).append(_jogo_cal(
                    G, chave, nome, fase + " (se classificar)", formato=FORMATO_MATA))
            continue
        for k in range(cp["fase"], len(cp["semanas"])):
            fases = cp.get("fases")
            if fases and k < len(fases):
                fase = fases[k]
            else:
                fase = eng.nome_fase(max(2, len(cp["vivos"]) >> (k - cp["fase"])))
            adv = mando = None
            if k == cp["fase"]:
                if meu not in cp["vivos"]:
                    continue        # de folga, esperando o playoff acabar
                par = next((p for p in eng.sorteio_da_copa(G, chave) if meu in p), None)
                if par:
                    adv = par[1] if par[0] == meu else par[0]
                    # a mesma regra que a semana joga (final em ida e volta nao e neutra)
                    _final, unico, neutro = eng.formato_da_fase(cp)
                    if not unico:
                        mando = "ida_volta"
                    elif neutro:
                        mando = "neutro"
                    else:
                        mando = "casa" if par[0] == meu else "fora"
            out.setdefault(("liga", cp["semanas"][k]), []).append(_jogo_cal(G, chave, nome, fase, adv, mando))
    return out


def _copas_jogadas(G, meu, ano):
    """{('liga'|'estadual', semana): [jogo]} das copas que o clube ja jogou no ano.

    Sai das proprias copas (refeitas a cada temporada): resultados de cada
    rodada de grupo e o historico de cada fase do mata-mata. Nao do placar_hist,
    que e do tecnico - depois de trocar de clube, ele traz jogos do time antigo."""
    out = {}
    for chave, cp in G["copas"].items():
        nome = cp["nome"]
        g = eng.grupo_de(cp, meu)
        if g:
            nome_g = eng.FASE_LIGA if cp.get("formato") == "suico" else g["nome"]
            for r, placares in enumerate(g.get("resultados") or []):
                jogo = next((p for p in placares if meu in p[:2]), None)
                if not jogo or r >= len(cp.get("semanas_grupos") or []):
                    continue
                casa, fora, gc, gf = jogo
                mando = "neutro" if cp.get("neutro") else ("casa" if casa == meu else "fora")
                out.setdefault(("liga", cp["semanas_grupos"][r]), []).append(_jogo_cal(
                    G, chave, nome, "%s, rodada %d" % (nome_g, r + 1), fora if casa == meu else casa,
                    mando, (gc, gf) if casa == meu else (gf, gc), FORMATO_GRUPOS))
        for h in cp.get("historico") or []:
            if h.get("temporada", ano) != ano:
                continue
            j = next((j for j in h.get("jogos") or [] if meu in (j["a"], j["b"])), None)
            if not j:
                continue
            sem = int(h.get("semana") or 0)
            if sem:
                onde = ("liga", sem)
            elif cp.get("semanas_est"):
                onde = ("estadual", cp["semanas_est"][0])
            else:
                continue
            sou_a = j["a"] == meu
            adv = j["b"] if sou_a else j["a"]
            pernas = [("ida", j.get("ida"), sou_a), ("volta", j.get("volta"), not sou_a)]
            for perna, gols, em_casa in pernas:
                if not gols:
                    continue
                if j.get("volta") is None:
                    detalhe = h["fase"]
                    mando = "neutro" if cp.get("neutro") or h["fase"] == "FINAL" else (
                        "casa" if em_casa else "fora")
                else:
                    detalhe = "%s, %s" % (h["fase"], perna)
                    mando = "casa" if em_casa else "fora"
                out.setdefault(onde, []).append(_jogo_cal(
                    G, chave, nome, detalhe, adv, mando,
                    tuple(gols) if sou_a else (gols[1], gols[0]), FORMATO_MATA))
    return out


def calendario():
    G = SESSAO.exigir()
    meu = G["clube"]
    c = G["clubes"][meu]
    fase = G["fase"]
    ano = int(G.get("temporada", 0))
    futuras = _copas_futuras(G, meu)

    jogadas = _copas_jogadas(G, meu, ano)

    blocos = []
    est = eng.meu_estadual(G)
    total_est = eng.rodadas_estaduais(G)
    if est and total_est:
        do_est = _semanas_do_estadual(G, est, meu)
        atual_est = int(G.get("semana_est") or 0) if fase == "estadual" else None
        linhas = []
        for w in range(1, total_est + 1):
            passada = fase == "liga" or (atual_est is not None and w < atual_est)
            jogos = list(do_est.get(w, []))
            jogos += jogadas.get(("estadual", w), []) if passada else futuras.get(("estadual", w), [])
            linhas.append({"numero": w, "rotulo": "Semana E%d" % w, "atual": w == atual_est,
                           "passada": passada, "janela": "aberta", "fifa": False,
                           "jogos": jogos})
        blocos.append({"id": "estadual", "titulo": est["nome"],
                       "subtitulo": "pre-temporada, mercado aberto o tempo todo",
                       "semanas": linhas})

    liga = G["ligas"].get(c["divisao"])
    nome_liga = eng.nome_competicao(G, "liga")
    atual_liga = G["semana"] if fase == "liga" else None
    linhas = []
    for w in range(1, eng.SEMANAS_LIGA + 1):
        passada = atual_liga is not None and w < atual_liga
        jogos = []
        if liga and w - 1 < len(liga["rodadas"]):
            par = next((p for p in liga["rodadas"][w - 1] if meu in p), None)
            if par:
                casa, fora = par
                placar = None
                res = liga.get("resultados") or []
                if passada and w - 1 < len(res):
                    r = next((r for r in res[w - 1] if meu in r[:2]), None)
                    if r:
                        placar = (r[2], r[3]) if r[0] == meu else (r[3], r[2])
                jogos.append(_jogo_cal(G, "liga", nome_liga, "rodada %d" % w,
                                       fora if casa == meu else casa,
                                       "casa" if casa == meu else "fora", placar))
        jogos += jogadas.get(("liga", w), []) if passada else futuras.get(("liga", w), [])
        linhas.append({"numero": w, "rotulo": "Semana %d" % w, "atual": w == atual_liga,
                       "passada": passada, "janela": _janela_da_semana(w),
                       "fifa": w in eng.DATAS_FIFA, "jogos": jogos})
    blocos.append({"id": "liga", "titulo": nome_liga,
                   "subtitulo": "%d semanas" % eng.SEMANAS_LIGA,
                   "semanas": linhas})

    # resumo: onde estou, a janela e o proximo jogo
    if eng.temporada_encerrada(G):
        agora = "Temporada %d encerrada" % ano
    elif fase == "entretemporada":
        agora = "Pre-temporada %d" % ano
    elif fase == "estadual":
        agora = "%s, semana E%d" % (est["nome"] if est else "Estadual", G.get("semana_est", 1))
    else:
        agora = "%s, semana %d" % (nome_liga, G["semana"])

    aberta = eng.mercado_aberto(G)
    # fim da primeira janela, lido do motor (sem numero fixo): semanas seguidas desde a 1
    fim = 1
    while fim + 1 in eng.JANELAS:
        fim += 1
    if fase in ("entretemporada", "estadual"):
        janela = "Aberta na pre-temporada e ate a semana %d da liga" % fim
    elif aberta:
        fim = G["semana"]
        while fim + 1 in eng.JANELAS:
            fim += 1
        faltam = fim - G["semana"]
        janela = "Aberta ate a semana %d (%s)" % (
            fim, "ultima semana" if faltam == 0 else "fecha em %d semana%s" % (faltam, "s" if faltam > 1 else ""))
    else:
        prox = next((w for w in sorted(eng.JANELAS) if w > G["semana"]), None)
        if prox and not eng.temporada_encerrada(G):
            falta = prox - G["semana"]
            janela = "Fechada · abre na semana %d (em %d semana%s)" % (prox, falta, "s" if falta > 1 else "")
        else:
            janela = "Fechada ate a pre-temporada"

    proximo = None
    for b in blocos:
        for s in b["semanas"]:
            if s["passada"]:
                continue
            j = next((j for j in s["jogos"] if j["placar"] is None), None)
            if j:
                adv = j["adversario"] or "adversario a definir"
                mando = {"casa": " (casa)", "fora": " (fora)", "neutro": " (campo neutro)"}.get(j["mando"], "")
                proximo = "%s · %s · %s%s" % (s["rotulo"], j["competicao"], adv, mando)
                break
        if proximo:
            break

    return {"cabecalho": cabecalho(G), "titulo": "Calendario",
            "subtitulo": "a temporada %d do %s, semana a semana" % (ano, c["nome"]),
            "resumo": {"agora": agora, "janela": janela, "janela_aberta": aberta,
                       "proximo": proximo},
            "blocos": blocos}


# -------------------------------------------------------------------- escudo
# pares de cores para quem nao tem escudo cadastrado (clube de fora, clube
# pequeno): sorteio estavel pelo nome, sempre o mesmo escudo para o mesmo clube
PALETA_ESCUDO = (("#0B3D91", "#FFFFFF"), ("#B00020", "#FFFFFF"), ("#1B5E20", "#FFFFFF"),
                 ("#111111", "#E8B649"), ("#4A148C", "#FFFFFF"), ("#E65100", "#111111"),
                 ("#006064", "#FFFFFF"), ("#FFFFFF", "#0B3D91"), ("#FFD100", "#0B3D91"),
                 ("#7A1F3D", "#6CACE4"), ("#FFFFFF", "#B00020"), ("#263238", "#FFD100"))
PADROES_ESCUDO = ("liso", "vertical", "horizontal", "diagonal", "metade")


def _hash_nome(nome):
    h = 0
    for ch in nome:
        h = (h * 131 + ord(ch)) % 1000003
    return h


def _sigla(nome):
    partes = [p for p in re.split(r"[\s\-]+", nome) if p and p.lower() not in ("de", "da", "do", "dos", "das")]
    if len(partes) >= 3:
        return "".join(p[0] for p in partes[:3]).upper()
    if len(partes) == 2:
        return (partes[0][0] + partes[1][:2]).upper()
    return partes[0][:3].upper() if partes else "?"


def escudo_de(nome):
    """O escudo de um clube pelo nome: cores do dados_clubes.ESCUDOS ou da
    paleta, forma e padrao estaveis. So dado; o React desenha."""
    h = _hash_nome(nome or "")
    cad = dados_clubes.ESCUDOS.get(nome)
    if cad:
        cor1, cor2, padrao, sigla = cad
    else:
        cor1, cor2 = PALETA_ESCUDO[h % len(PALETA_ESCUDO)]
        padrao = PADROES_ESCUDO[(h // 7) % len(PADROES_ESCUDO)]
        sigla = _sigla(nome or "")
    return {"nome": nome, "sigla": sigla, "cor1": cor1, "cor2": cor2, "padrao": padrao,
            "forma": (h // 13) % 3}


def escudos():
    """Todos os escudos do mundo aberto (ou dos clubes brasileiros, sem mundo)."""
    # na escolha do clube o mundo novo ainda nao e o da sessao
    G = getattr(SESSAO, "_pendente_novo", None) or SESSAO.G
    if G is not None:
        nomes = [c["nome"] for c in G["clubes"].values()]
    else:
        nomes = [d[0] for d in eng.CLUBES_A + eng.CLUBES_B + eng.CLUBES_C + eng.CLUBES_D]
    return [escudo_de(n) for n in sorted(set(nomes))]


# --------------------------------------------------------------------- clube
# ordem da sala de trofeus: mundo, continente, pais, e o resto (estadual,
# regional) por ultimo
ORDEM_TROFEU = ["Mundial de Clubes", "Copa Intercontinental", "Libertadores", "Supercopa Libertadores",
                "Recopa Sul-Americana", "Sul-Americana", "Copa Conmebol", "Copa Mercosul",
                "Brasileirao Serie A", "Copa do Brasil", "Supercopa do Brasil", "Copa dos Campeoes",
                "Brasileirao Serie B", "Brasileirao Serie C", "Brasileirao Serie D", "Copa do Nordeste",
                "Copa Verde"]


def _nome_trofeu(nome):
    """Um nome por taca: "Paulista" da historia real e "Campeonato Paulista"
    do jogo sao a mesma."""
    if nome in eng.UF_NOME.values():
        return "Campeonato " + nome
    return nome


def _titulos_no_jogo(G, c):
    """{taca: [anos]} do que o clube ganhou na carreira. titulos_hist tem o ano;
    save de antes dele so tem a contagem, e o ano sai da sala de trofeus do
    treinador quando o titulo foi dele."""
    jogo = {}
    for h in c.get("titulos_hist") or []:
        jogo.setdefault(_nome_trofeu(h["nome"]), []).append(int(h["temporada"]))
    for p in eng.carreira(G):
        if p.get("clube_id") != c["id"]:
            continue
        for t in p.get("titulos", []):
            anos = jogo.setdefault(_nome_trofeu(t["nome"]), [])
            if int(t["temporada"]) not in anos:
                anos.append(int(t["temporada"]))
    return jogo


def _sala_do_clube(G, c, hist):
    """Titulos reais (ate 2026) e do jogo numa lista so por competicao: os
    anos juntos, em ordem, sem separar o que foi ganho na carreira."""
    sala = {}

    def pegar(nome):
        nome = _nome_trofeu(nome)
        return sala.setdefault(nome, {"nome": nome, "anos": [], "antes": 0, "sem_ano": 0, "no_jogo": False})

    for nome, anos in hist.get("titulos", []):
        pegar(nome)["anos"] += list(anos)
    est = hist.get("estadual")
    if est:
        pegar(est[0])["antes"] += est[1]            # o estadual real so tem a soma
    jogo = _titulos_no_jogo(G, c)
    contagem = {}
    for nome, n in (c.get("titulos") or {}).items():
        contagem[_nome_trofeu(nome)] = contagem.get(_nome_trofeu(nome), 0) + n
    for nome in set(jogo) | set(contagem):
        t = pegar(nome)
        anos = jogo.get(nome, [])
        t["anos"] += anos
        t["sem_ano"] += max(0, contagem.get(nome, 0) - len(anos))
        t["no_jogo"] = bool(anos or contagem.get(nome))

    def total(t):
        return len(t["anos"]) + t["antes"] + t["sem_ano"]

    def chave(t):
        return (ORDEM_TROFEU.index(t["nome"]) if t["nome"] in ORDEM_TROFEU else len(ORDEM_TROFEU), -total(t))
    out = []
    for t in sorted(sala.values(), key=chave):
        partes = ["%d até 2026" % t["antes"]] if t["antes"] else []
        partes += [str(a) for a in sorted(t["anos"])]
        anos = ", ".join(partes)
        if t["sem_ano"]:
            anos = "%s e mais %d" % (anos, t["sem_ano"]) if anos else eng.plural(t["sem_ano"], "titulo")
        out.append({"nome": t["nome"], "qtd": total(t), "anos": anos, "no_jogo": t["no_jogo"]})
    return out


def clube(cid=None):
    """A tela do clube: quem ele e, como esta agora e o que ja ganhou."""
    G = SESSAO.exigir()
    cid = int(cid) if cid is not None else G["clube"]
    if cid not in G["clubes"]:
        raise KeyError("clube %s nao existe" % cid)
    c = G["clubes"][cid]
    hist = dados_clubes.HISTORIA.get(c["nome"], {})
    elenco = [G["jogadores"][p] for p in c["elenco"] if p in G["jogadores"]]
    pros = [j for j in elenco if not eng.da_base(j)] or elenco
    top = sorted(pros, key=lambda j: -j["ovr"])
    onze = top[:11]
    artilheiro = max(elenco, key=lambda j: (j["g"], -j["j"]), default=None)
    liga = G["ligas"].get(c["divisao"])
    jogou = liga and (liga["tabela"].get(str(cid)) or {}).get("j", 0) > 0
    pos = eng.posicao_na_liga(G, cid) if jogou else 0   # na pre-temporada a tabela esta zerada
    sala = _sala_do_clube(G, c, hist)
    no_jogo = sorted(({"nome": nome, "temporada": ano} for nome, anos in _titulos_no_jogo(G, c).items()
                      for ano in anos), key=lambda h: (-h["temporada"], h["nome"]))
    info = []
    if hist.get("fundacao"):
        info.append({"nome": "Fundacao", "valor": "%d (%d anos)" % (hist["fundacao"], G["temporada"] - hist["fundacao"])})
    info.append({"nome": "Cidade", "valor": "%s, %s" % (hist["cidade"], c["uf"]) if hist.get("cidade") else c["uf"]})
    if hist.get("apelido"):
        info.append({"nome": "Apelido", "valor": hist["apelido"]})
    info += [
        {"nome": "Estadio", "valor": "%s, %s lugares" % (c["estadio"], "{:,}".format(c["capacidade"]).replace(",", "."))},
        {"nome": "Socios", "valor": "{:,}".format(int(c.get("socios", 0))).replace(",", ".") +
         (", %s por mes (mensalidade de %s)"
          % (eng.din(eng.socios_mensal(c)), eng.din(eng.mensalidade_de(c)))
          if eng.socios_mensal(c) else "")},
        {"nome": "Reputacao", "valor": "%d de 99" % c["reputacao"]},
    ]
    brasileiros = sorted((x for x in G["clubes"].values() if x["divisao"] in eng.DIVISOES_BR),
                         key=lambda x: (x["divisao"], x["nome"]))
    return {
        "cabecalho": cabecalho(G), "titulo": c["nome"],
        "subtitulo": "%s%s" % (eng.nome_da_liga(G, c["divisao"]),
                               " · %do de %d" % (pos, len(liga["times"])) if pos and liga else ""),
        "id": cid, "meu": cid == G["clube"],
        "info": info,
        "metricas": [
            {"nome": "titulos", "valor": str(sum(t["qtd"] for t in sala)), "estado": "ok" if sala else None},
            {"nome": "no jogo", "valor": str(len(no_jogo)), "estado": "ok" if no_jogo else None},
            {"nome": "overall do time", "valor": "%.0f" % (sum(j["ovr"] for j in onze) / len(onze)) if onze else "-"},
            {"nome": "valor do elenco", "valor": eng.din(sum(j["valor"] for j in elenco))},
            {"nome": "caixa", "valor": eng.din(c["dinheiro"]), "estado": "ok" if c["dinheiro"] >= 0 else "critico"},
        ],
        "destaques": [{"id": j["id"], "nome": j["nome"], "pos": j["pos"], "ovr": j["ovr"], "idade": j["idade"]}
                      for j in top[:5]],
        "artilheiro": ({"nome": artilheiro["nome"], "gols": artilheiro["g"], "jogos": artilheiro["j"]}
                       if artilheiro and artilheiro["g"] else None),
        "sala": sala,
        "no_jogo": no_jogo,
        "tem_historia": bool(hist.get("titulos") or hist.get("estadual")),
        "clubes": [{"id": x["id"], "nome": x["nome"], "divisao": x["divisao"]} for x in brasileiros],
    }


# ------------------------------------------------------------------ carreira
SAIDAS = {"demitido": "demitido", "pediu demissao": "pediu demissao",
          "encerrou a carreira": "encerrou a carreira"}


def carreira():
    """A sala de trofeus: o treinador, as tacas somadas e cada passagem."""
    G = SESSAO.exigir()
    passagens = eng.carreira(G)
    rep = eng.rep_tecnico(G)
    trofeus = {}
    # o clube so aparece ao lado do ano quando a carreira passou por mais de um
    varios = len({p["clube_id"] for p in passagens}) > 1
    for p in passagens:
        por_clube = {}
        for t in p["titulos"]:
            item = trofeus.setdefault(t["nome"], {"nome": t["nome"], "qtd": 0, "anos": []})
            item["qtd"] += 1
            por_clube.setdefault(t["nome"], []).append(str(t["temporada"]))
        # "2027, 2028 (Santos)": os anos de uma passagem juntos, o clube uma vez
        for nome, anos in por_clube.items():
            txt = ", ".join(anos)
            trofeus[nome]["anos"].append("%s (%s)" % (txt, p["clube"]) if varios else txt)
    ordem = list(eng.PESO_TITULO)
    trofeus = sorted(trofeus.values(),
                     key=lambda t: (ordem.index(t["nome"]) if t["nome"] in ordem else 99, -t["qtd"]))
    tot = {k: sum(p[k] for p in passagens) for k in ("j", "v", "e", "d", "gp", "gc")}
    anos = sorted({a for p in passagens
                   for a in range(p["de"], (p["ate"] if p["ate"] is not None else G["temporada"]) + 1)})
    op = eng.opcoes_carreira(G)
    linhas = []
    for p in reversed(passagens):
        aprov = round(100.0 * (3 * p["v"] + p["e"]) / (3 * p["j"])) if p["j"] else None
        linhas.append({
            "clube": p["clube"], "divisao": p["divisao"],
            "liga": eng.nome_da_liga(G, p["divisao"]),
            "periodo": "%d - %s" % (p["de"], p["ate"] if p["ate"] is not None else "hoje"),
            "atual": p["ate"] is None,
            "saida": p["saida"],
            "j": p["j"], "v": p["v"], "e": p["e"], "d": p["d"], "gp": p["gp"], "gc": p["gc"],
            "aproveitamento": aprov,
            "titulos": ["%s %d" % (t["nome"], t["temporada"]) for t in p["titulos"]],
            "marcos": ["%d: %s" % (m["temporada"], m["texto"]) for m in reversed(p["marcos"])],
            "parcial": bool(p.get("parcial")),
        })
    return {
        "cabecalho": cabecalho(G), "titulo": "Carreira",
        "subtitulo": "sala de trofeus e historico do treinador",
        "tecnico": {"nome": G.get("tecnico") or "Tecnico", "reputacao": rep,
                    "rotulo": _rotulo_rep(rep), "proxima": _proxima_faixa(rep)},
        "totais": {"clubes": len({p["clube_id"] for p in passagens}), "temporadas": len(anos),
                   "titulos": sum(t["qtd"] for t in trofeus), **tot},
        "trofeus": trofeus,
        "passagens": linhas,
        "opcoes": {"dificuldade": eng.DIFICULDADES[op["dificuldade"]]["nome"],
                   "sem_demissao": op["sem_demissao"], "investidor": op["investidor"]},
        "propostas": _propostas_emprego(G),
        "pode_pedir_demissao": not SESSAO.pendencia,
    }


FAIXAS_REP = (40, 55, 70, 85)


def _proxima_faixa(rep):
    """A proxima faixa de reputacao e quanto falta, ou None no topo."""
    for limite in FAIXAS_REP:
        if rep < limite:
            return {"rotulo": _rotulo_rep(limite), "falta": limite - rep, "em": limite}
    return None


def _rotulo_rep(rep):
    if rep >= 85:
        return "lenda do futebol brasileiro"
    if rep >= 70:
        return "nome de Serie A, disputado pelos grandes"
    if rep >= 55:
        return "respeitado, com mercado na Serie A"
    if rep >= 40:
        return "em ascensao, conhecido na Serie B"
    return "desconhecido fora do proprio clube"


# --------------------------------------------------------------------- ficha
def ficha(pid):
    """A ficha do jogador, em campos e nao em texto.

    O motor tem ficha_completa(), mas ela imprime um bloco de terminal com
    barras de caractere. Aqui os mesmos julgamentos vem soltos, para a tela
    desenhar barra de verdade.
    """
    G = SESSAO.exigir()
    j = G["jogadores"].get(int(pid))
    if j is None:
        raise KeyError("jogador %s nao existe" % pid)

    papel = {"GOL": "embaixo das traves", "ZAG": "na zaga", "LAT": "na lateral",
             "VOL": "na primeira linha de meio", "MEI": "na criacao",
             "ATA": "no ataque"}[j["pos"]]
    if j["ovr"] >= 78:
        nivel = "peca de Serie A, daquelas que decidem jogo"
    elif j["ovr"] >= 70:
        nivel = "titular tranquilo em qualquer time de Serie A ou B"
    elif j["ovr"] >= 62:
        nivel = "titular de Serie B, rodagem boa"
    elif j["ovr"] >= 52:
        nivel = "nivel de Serie C, quebra galho mais acima"
    else:
        nivel = "ainda cru, coisa de Serie D ou base"
    if j["idade"] <= 21 and j["pot"] - j["ovr"] >= 8:
        fase = "garoto com espaco pra crescer bastante"
    elif j["idade"] <= 28:
        fase = "esta no auge ou chegando nele"
    elif j["idade"] <= 32:
        fase = "veterano, tende a cair de rendimento em breve"
    else:
        fase = "fim de carreira, o overall cai todo ano"

    notas = [nivel, fase]
    revisao = eng.leitura_teto(j)
    if revisao:
        notas.append(_limpo(revisao))
    if eng.da_base(j):
        notas.append("Categoria de base: nao joga e nao entra no mercado ate subir.")
    if eng.em_foco(G, j):
        notas.append("Em treino individual: evolui 50% mais rapido.")
    if j.get("pendura_anunciada") and j.get("pendura") == G["temporada"]:
        notas.append("Anunciou que vai pendurar as chuteiras ao fim da temporada.")

    clube = G["clubes"].get(j["clube"])
    capitao = bool(clube and eng.capitao_de(G, clube) == j["id"])
    observado = eng.observado(G, j["id"])
    if observado:
        meses = int(G["observados"][str(j["id"])].get("meses", 0))
        notas.append("Na lista do olheiro %s: teto lido em %s." % (
            "desde este mes" if meses == 0 else "ha %s" % eng.plural(meses, "mes", "meses"),
            eng.scout(G, j)))
    return {
        "capitao": capitao,
        "observado": observado,
        "pode_observar": bool(j["clube"] != G["clube"] and not eng.da_base(j)),
        "pode_capitao": bool(clube and clube["id"] == G["clube"] and not capitao and not j.get("dono")
                             and not eng.da_base(j) and j["id"] in clube["elenco"]),
        "id": j["id"], "nome": j["nome"], "pos": j["pos"],
        "posicao_nome": eng.NOME_POS[j["pos"]], "idade": j["idade"],
        "clube": clube["nome"] if clube else "sem clube",
        "ovr": j["ovr"], "papel": papel,
        "olheiro": _limpo(eng.rotulo_scout(G, j)),
        # a carta FUT: selecao (codigo de tres letras), leitura do olheiro e fisico
        "pais": eng.nacionalidade_de(G, j), "teto": eng.scout(G, j), "cond": int(j["cond"]),
        "notas": notas,
        "situacao": _limpo(eng.situacao(G, j)),
        "barras": [
            {"nome": "Condicao", "valor": j["cond"]},
            {"nome": "Forma", "valor": j["forma"]},
            {"nome": "Moral", "valor": j["moral"]},
            {"nome": "Entrosamento", "valor": eng.entrosamento(j)},
        ],
        "temporada": {"j": j["j"], "g": j["g"], "a": j["a"], "ca": j["ca"], "cv": j["cv"]},
        "carreira": {"j": j["car_j"], "g": j["car_g"], "tit": j["car_tit"]},
        # por que a moral esta onde esta: as ultimas causas, da mais nova
        "moral_causas": [{"texto": "%+d: %s" % (d, causa), "estado": "ok" if d > 0 else "critico",
                          "quando": _quando(G, sem)}
                         for sem, d, causa in reversed(j.get("moral_hist", []))],
        "premios": ["%s %d" % (p["nome"], p["temporada"]) for p in reversed(j.get("premios", []))],
        "convocacoes": _convocacoes(j),
        "contrato": {"anos": j["contrato"], "salario": eng.din(j["salario"]),
                     "valor": eng.din(j["valor"]),
                     "emprestado_aqui": bool(j.get("dono")),
                     "emp_pct": j.get("emp_pct", 100)},
    }


def _quando(G, sem):
    """Semana absoluta em texto relativo: 'nesta semana', 'ha 3 semanas'."""
    atras = eng.semana_absoluta(G) - int(sem)
    if atras <= 0:
        return "nesta semana"
    return "ha %s" % eng.plural(atras, "semana")


# ------------------------------------------------------------------ escalacao
def _linha_banco(G, j):
    apto = eng.disponivel(G, j["id"])
    return {
        "id": j["id"], "pos": j["pos"], "nome": j["nome"], "ovr": j["ovr"],
        "cond": j["cond"], "situacao": _limpo(eng.situacao(G, j)),
        "disponivel": apto, "tag": _tag_ovr(j["ovr"]),
        "capitao": bool(j["clube"] is not None and G["clubes"][j["clube"]].get("capitao") == j["id"]),
    }


# Trocar dois titulares de vagas diferentes precisa do motor: quem decide a
# vaga de cada um e eng.atribuir_vagas, uma atribuicao otima que ignora a
# ordem do XI. Quando o motor ganhar eng.vagas_manuais(c) (e passar o mapa para
# atribuir_vagas), a troca liga sozinha, sem mexer na API nem na tela.
MOTIVO_SEM_VAGA_FIXA = ("Titulares de vagas diferentes ainda nao trocam de lugar: o motor escolhe "
                        "a vaga de cada um sozinho. Na mesma vaga, eles trocam de lado.")


def motor_fixa_vagas():
    return callable(getattr(eng, "vagas_manuais", None))


GRUPOS_FORMACAO = [("4", "Linha de 4"), ("3", "Linha de 3"), ("5", "Linha de 5")]


def _item_formacao(nome, cont):
    return {"id": nome, "rotulo": nome, "contagem": eng.normalizar_contagem(cont),
            "sem_laterais": cont.get("LAT", 0) == 0}


def formacoes_agrupadas():
    """O select agrupado pela linha de defesa, que e como o tecnico pensa."""
    grupos = []
    for prefixo, nome in GRUPOS_FORMACAO:
        itens = [_item_formacao(f, cont) for f, cont in eng.FORMACOES.items()
                 if f.startswith(prefixo)]
        if itens:
            grupos.append({"nome": nome, "itens": itens})
    return grupos


def simular_esquema(G, c, formacao, custom=None, manter=None):
    """Como o time ficaria com outra formacao, sem gravar nada.

    manter = os 11 atuais (modo manual: so as vagas mudam). Sem ele, a maquina
    monta o melhor time para o esquema. O clube e restaurado antes de voltar:
    serve a previa do editor e a sugestao da faixa.
    """
    guardado = (c.get("formacao"), c.get("formacao_custom"))
    try:
        c["formacao"] = formacao
        if custom is not None:
            c["formacao_custom"] = eng.normalizar_contagem(custom)
        form = eng.formacao_de(c)
        esc = list(manter) if manter else eng.montar_escalacao(G, c)
        ataque, defesa = eng.forcas_de(G, c, esc)
        vagas = eng.atribuir_vagas(G, esc, form)
        rotulo = eng.rotulo_formacao(c)
    finally:
        c["formacao"], c["formacao_custom"] = guardado
        if guardado[1] is None:
            c.pop("formacao_custom", None)
    jogs = G["jogadores"]
    improvisados = [(p, v) for p, v in vagas if v != jogs[p]["pos"]]
    graves = [(p, v) for p, v in improvisados if eng.AFINIDADE[jogs[p]["pos"]][v] < 0.60]
    return {"ataque": ataque, "defesa": defesa, "vagas": vagas, "rotulo": rotulo,
            "improvisados": len(improvisados), "graves": len(graves)}


def _saida_estrutural(G, c, d):
    """Quando o elenco nao tem a posicao que a formacao pede: a melhor formacao
    pronta que resolve, com os numeros ja calculados. So aparece se for melhor
    que o time de agora - sugerir pior seria pior do que nao sugerir."""
    if not d.get("estrutural"):
        return None
    vaga = (d["graves"] or d["improvisados"])[0][1]
    atual = d["ataque"] + d["defesa"]
    melhor = None
    for nome in eng.FORMACOES:
        if nome == c.get("formacao"):
            continue
        sim = simular_esquema(G, c, nome)
        soma = sim["ataque"] + sim["defesa"]
        # a saida tem que tirar o improviso, nao so trocar de lugar
        if (sim["improvisados"] < len(d["improvisados"]) and sim["graves"] == 0
                and soma > atual and (melhor is None or soma > melhor[0])):
            melhor = (soma, nome, sim)
    alternativa = None
    if melhor:
        _, nome, sim = melhor
        alternativa = {"formacao": nome, "ataque": round(sim["ataque"], 1),
                       "defesa": round(sim["defesa"], 1),
                       "sem_laterais": eng.FORMACOES[nome].get("LAT", 0) == 0}
    return {"vaga": vaga, "plural": eng.PLURAL_POS[vaga], "alternativa": alternativa,
            "mercado": eng.mercado_aberto(G)}


def escalacao():
    """O XI que entra em campo e o banco, com o plano de jogo junto.

    O XI vem do mesmo diagnostico do Painel: se a escalacao dissesse uma coisa
    e o Painel outra, o usuario nao saberia em qual acreditar.
    """
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    d = SESSAO.diagnostico(recarregar=True)
    xi, vazias = _xi(G, d)
    titulares = set(d["escalacao"])
    jogs = G["jogadores"]

    resto = [p for p in c["elenco"] if p not in titulares]
    resto.sort(key=lambda p: (not eng.disponivel(G, p), eng.POS.index(jogs[p]["pos"]),
                              -eng.rendimento(jogs[p])))

    plano = eng.plano_de(c)
    ef = eng.efeitos_plano(c)
    eixos = []
    for eixo, tabela in eng.EIXOS_PLANO:
        eixos.append({"id": eixo, "nome": eixo.capitalize(), "valor": plano[eixo],
                      "opcoes": [{"id": k, "desc": v["desc"]} for k, v in tabela.items()]})

    return {
        "cabecalho": cabecalho(G),
        "titulo": "Escalacao",
        "subtitulo": "Clique em dois jogadores para trocar: titular e reserva, ou dois titulares.",
        # formacao e mentalidade ja aparecem nos proprios controles
        "metricas": [
            {"valor": "%.1f" % d["ataque"], "nome": "ataque"},
            {"valor": "%.1f" % d["defesa"], "nome": "defesa"},
            # media do XI: quem acabou de chegar ainda nao conhece o time
            {"valor": "%d" % round(sum(eng.entrosamento(jogs[p]) for p in d["escalacao"])
                                   / max(1, len(d["escalacao"]))), "nome": "entrosamento"},
        ],
        "prontidao": {"estado": d["estado"], "titulo": d["titulo"], "detalhe": d["detalhe"],
                      "estrutural": _saida_estrutural(G, c, d)},
        "auto": d["auto"],
        "formacao": c["formacao"],
        "formacao_rotulo": eng.rotulo_formacao(c),
        "contagem": eng.normalizar_contagem(eng.formacao_de(c)),
        "formacoes": formacoes_agrupadas(),
        "personalizada": ({"rotulo": "Personalizada (%s)" % eng.nome_da_contagem(c["formacao_custom"]),
                           "contagem": eng.normalizar_contagem(c["formacao_custom"])}
                          if eng.contagem_valida(c.get("formacao_custom") or {})[0] else None),
        "limites": {p: {"min": lo, "max": hi} for p, (lo, hi) in eng.LIMITES_FORMACAO.items()},
        "pode_desfazer": SESSAO.desfazer_esquema is not None,
        "troca_entre_vagas": motor_fixa_vagas(),
        "tatica": c["tatica"],
        "taticas": list(eng.TATICAS),
        "plano": {
            "eixos": eixos,
            "padrao": plano == eng.PLANO_PADRAO,
            "efeitos": [
                {"nome": "posse", "valor": "%+.0f" % (ef["posse"] * 100)},
                {"nome": "volume de chances", "valor": "x%.2f" % ef["volume"]},
                {"nome": "qualidade", "valor": "x%.2f" % ef["qualidade"]},
                {"nome": "entrega", "valor": "x%.2f" % ef["concede"]},
                {"nome": "fadiga", "valor": "%+.0f" % ef["fadiga"]},
            ],
        },
        "condicionais": {
            "minutos": list(eng.MINUTOS_CONDICIONAL),
            "regras": [{"condicao": cond, "rotulo": "Se estiver %s" % cond,
                        "minuto": r["minuto"] if r else None, "tatica": r["tatica"] if r else None}
                       for cond, r in eng.condicionais_de(c).items()],
        },
        "titulares": xi,
        "nova_vaga": SESSAO.nova_vaga,
        "vagas_abertas": vazias,
        "banco": [_linha_banco(G, jogs[p]) for p in resto],
        "capitao": _capitao_escalacao(G, c, d["escalacao"]),
        "intervalo_interativo": eng.intervalo_ligado(G),
    }


def _capitao_escalacao(G, c, xi):
    """Quem usa a bracadeira e quem pode usar: titulares primeiro."""
    atual = eng.capitao_de(G, c)
    aptos = [G["jogadores"][p] for p in c["elenco"]
             if p in G["jogadores"] and not G["jogadores"][p].get("dono")
             and not eng.da_base(G["jogadores"][p])]
    aptos.sort(key=lambda j: (j["id"] not in xi, j["nome"]))
    return {"id": atual,
            "opcoes": [{"id": j["id"], "nome": j["nome"], "pos": j["pos"],
                        "titular": j["id"] in xi} for j in aptos]}


# ---------------------------------------------------------------------- treino
def _efeitos_regime(r):
    """Evolucao, fisico e lesao com o sinal ja julgado: lesao subir e ruim."""
    fora = []
    for nome, valor, bom_se_positivo, sufixo in (
            ("evolucao", round((r["evo"] - 1) * 100), True, "%"),
            ("fisico", r["cond"], True, ""),
            ("lesao", round((r["lesao"] - 1) * 100), False, "%")):
        if valor == 0:
            estado = "neutro"
        elif (valor > 0) == bom_se_positivo:
            estado = "ok"
        else:
            estado = "critico"
        fora.append({"nome": nome, "texto": "%+d%s" % (valor, sufixo), "estado": estado})
    return fora


def custo_por_nome(c):
    return 26_000 + 3_000 * int(c.get("ct", 3))


def treino():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    foco = eng.foco_treino(G, c)
    vagas = eng.vagas_treino(c)
    atual = c.get("treino") or eng.REGIME_PADRAO

    regimes = [{"nome": nome, "desc": r["desc"], "ativo": nome == atual,
                "efeitos": _efeitos_regime(r)}
               for nome, r in eng.REGIMES_TREINO.items()]

    todos = [G["jogadores"][p] for p in c["elenco"]] + eng.elenco_base(G, c)
    todos.sort(key=lambda j: (j["id"] not in foco, -(j["pot"] - j["ovr"]), j["idade"]))
    linhas = []
    for j in todos:
        taxa = eng.taxa_evolucao(G, j)
        margem = j["pot"] - j["ovr"]
        if j["id"] in foco:
            tag = "ok"
        elif taxa < 0:
            tag = "critico"
        elif margem <= 0:
            tag = "fraco"
        else:
            tag = ""
        linhas.append({
            "id": j["id"], "pos": j["pos"], "nome": j["nome"], "base": eng.da_base(j),
            "idade": j["idade"], "ovr": j["ovr"], "margem": margem,
            "evo": "%+.2f" % taxa, "em_foco": j["id"] in foco,
            "emprestado_aqui": bool(j.get("dono")), "tag": tag,
        })

    return {
        "cabecalho": cabecalho(G),
        "titulo": "Treino",
        "subtitulo": "Evoluir quem voce ja tem, sem gastar passe. Todo regime tem preco.",
        "metricas": [
            {"valor": c["ct"], "nome": "nivel do CT"},
            {"valor": "%d/%d" % (len(foco), vagas), "nome": "em treino individual",
             "estado": "atencao" if len(foco) >= vagas else None},
            {"valor": eng.din(eng.custo_treino(c)), "nome": "custo por semana"},
        ],
        "regimes": regimes,
        "custo_por_nome": eng.din(custo_por_nome(c)),
        "vagas": vagas,
        "em_foco": len(foco),
        "jogadores": linhas,
    }


# --------------------------------------------------------------------- estadio
PRECO_MIN, PRECO_MAX = 5, 300
CUSTO_LUGAR = 3500
LUGARES_MIN, LUGARES_MAX = 1000, 40000


def semanas_de_obra(lugares):
    """Mesma conta da janela tkinter e da IA: uma semana a cada 1.500 lugares."""
    return max(2, lugares // 1500)


def milhar(n):
    return f"{int(n):,}".replace(",", ".")


def estadio():
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    obra = None
    if c["obra_semanas"]:
        obra = {"lugares": milhar(c["obra_lugares"]), "semanas": c["obra_semanas"]}
    # modo caos: parte do estadio fechada por um plantao, por algumas semanas
    interdicao = eng.interdicao_de(G, c)
    if interdicao:
        interdicao = {"fechados": milhar(interdicao["fechados"]), "semanas": interdicao["semanas"],
                      "total": milhar(c["capacidade"] + interdicao["fechados"])}
    return {
        "cabecalho": cabecalho(G),
        "titulo": "Estadio",
        "subtitulo": c["estadio"],
        "metricas": [
            {"valor": milhar(c["capacidade"]), "nome": "lugares em uso" if interdicao else "lugares",
             "estado": "critico" if interdicao else None},
            {"valor": "R$ %d" % c["preco"], "nome": "ingresso"},
            {"valor": "+%s" % obra["lugares"] if obra else "nenhuma", "nome": "obra",
             "estado": "atencao" if obra else None},
        ],
        "preco": c["preco"],
        "preco_min": PRECO_MIN,
        "preco_max": PRECO_MAX,
        "obra": obra,
        "interdicao": interdicao,
        "custo_lugar": CUSTO_LUGAR,
        "lugares_min": LUGARES_MIN,
        "lugares_max": LUGARES_MAX,
        "caixa": eng.din(c["dinheiro"]),
        "caixa_num": int(c["dinheiro"]),
        "rendimento": _rendimento_estadio(G, c),
    }


def _rendimento_estadio(G, c):
    """Os jogos em casa do ano: publico, ocupacao e renda, e o que pesa no preco."""
    jogos = eng.stats_ano(G).get("jogos_casa", [])
    ref = eng.preco_referencia(c)
    linhas = []
    if jogos:
        pub = sum(j[0] for j in jogos) / len(jogos)
        ocup = sum(j[0] / max(1, j[2]) for j in jogos) / len(jogos)
        renda = sum(j[1] for j in jogos)
        linhas += [
            {"nome": "Jogos em casa no ano", "valor": str(len(jogos))},
            {"nome": "Publico medio", "valor": "%s (%d%% ocupado)" % (milhar(pub), round(ocup * 100)),
             "estado": "ok" if ocup >= 0.7 else ("atencao" if ocup >= 0.4 else "critico")},
            {"nome": "Renda media por jogo", "valor": eng.din(renda / len(jogos))},
            {"nome": "Bilheteria no ano", "valor": eng.din(renda)},
        ]
    else:
        linhas.append({"nome": "Jogos em casa no ano", "valor": "nenhum ainda"})
    demanda = eng.demanda_torcida(c)
    fator, porque = eng.momento_do_clube(G, c)
    if porque:
        linhas.append({"nome": "Momento do time", "valor": "%+d%% de publico" % round((fator - 1) * 100),
                       "dica": porque + "; boa fase enche o estadio, ma fase esvazia",
                       "estado": "ok" if fator >= 1.03 else ("atencao" if fator <= 0.97 else None)})
    linhas += [
        {"nome": "Torcida num jogo comum", "valor": "%s pessoas" % milhar(demanda),
         "dica": ("com ingresso de referencia; o estadio tem %s lugares%s"
                  % (milhar(c["capacidade"]),
                     " - lugar sobrando so custa manutencao" if c["capacidade"] > demanda * 1.3 else "")),
         "estado": "atencao" if c["capacidade"] > demanda * 1.3 else None},
        {"nome": "Operacao de cada jogo em casa", "valor": "%d%% da renda" % round(eng.CUSTO_JOGO_CASA * 100),
         "dica": "seguranca, staff e arbitragem saem da bilheteria"},
        {"nome": "Ingresso de referencia da sua torcida", "valor": "R$ %d" % round(ref),
         "dica": "acima disso o publico cai rapido; adversario grande e copa enchem mais"},
        {"nome": "Manutencao de cada 1.000 lugares", "valor": eng.din(1000 * eng.manutencao_por_lugar(c)) + " por semana",
         "dica": "ampliar aumenta o custo fixo; estadio cheio tambem pesa a favor em campo"},
    ]
    return linhas


def previa_esquema(cont):
    """O editor de formacao pergunta a cada clique: como fica o time assim?"""
    G = SESSAO.exigir()
    c = G["clubes"][G["clube"]]
    ok, motivo = eng.contagem_valida(cont)
    if not ok:
        return {"valida": False, "motivo": motivo}
    pronta = eng.formacao_pronta(cont)
    d = SESSAO.diagnostico()
    manter = None if eng.escalacao_automatica(G, c) else d["escalacao"]
    sim = simular_esquema(G, c, pronta or eng.FORMACAO_PERSONALIZADA,
                          None if pronta else cont, manter)
    xi, vazias = _xi(G, {"vagas": sim["vagas"]})
    return {
        "valida": True, "motivo": "",
        "rotulo": pronta or "Personalizada (%s)" % eng.nome_da_contagem(cont),
        "ataque": round(sim["ataque"], 1), "defesa": round(sim["defesa"], 1),
        "improvisados": sim["improvisados"], "graves": sim["graves"],
        "mantem_os_11": manter is not None,
        "jogadores": xi, "vagas_abertas": vazias,
    }



# ------------------------------------------------------------ resumo do ano
def _campanhas_do_resumo(r):
    """Os campeonatos do ano no resumo. Resumo gravado antes das campanhas (save
    antigo) so tem a liga e as copas que o clube ganhou."""
    if r.get("campanhas"):
        return r["campanhas"]
    pos = r.get("posicao") or 0
    fora = [{"nome": eng.liga_do_resumo(r), "tipo": "liga",
             "resultado": "Campeao" if pos == 1 else "%do de %d" % (pos, r.get("total") or 0),
             "estado": "titulo" if pos == 1 else "neutro"}]
    fora += [{"nome": t, "tipo": "copa", "resultado": "Campeao", "estado": "titulo"}
             for t in r.get("titulos", []) if t != fora[0]["nome"]]
    return fora


def resumo(r, previa=False):
    """O fim do ano: o que o clube ganhou em destaque, os campeonatos que ele
    jogou com o resultado de cada um, e o essencial de elenco e dinheiro.

    Antes a tela listava o campeao das ~30 copas do mundo e deixava o estadual
    fora dos titulos. previa=True e o resumo antes da virada: acesso,
    diretoria, base e contratos so se decidem quando o ano vira.
    """
    cam, fin = r["campanha"], r["financas"]
    saldo = fin["caixa_fim"] - fin["caixa_ini"]
    campanhas = _campanhas_do_resumo(r)

    # conquistas: titulos (liga, estadual, copas, supercopas) e o acesso
    conquistas = [{"nome": t, "tipo": "titulo"} for t in r.get("titulos", [])]
    mov = r.get("movimento")
    if mov and mov[0] == "acesso":
        conquistas.append({"nome": "Acesso a Serie %s" % mov[2], "tipo": "acesso"})
    elif not mov and previa and any(c["tipo"] == "liga" and (c.get("acesso") or "acesso" in c["resultado"])
                                        for c in campanhas):
        conquistas.append({"nome": "Acesso (confirmado na virada)", "tipo": "acesso"})

    vereditos = []
    if mov and mov[0] != "acesso":
        vereditos.append({"texto": "Rebaixado: da Serie %s para a Serie %s" % (mov[1], mov[2]),
                          "estado": "critico"})
    vereditos.append({"texto": "Objetivo cumprido" if r["objetivo_ok"] else "Objetivo nao cumprido",
                      "estado": "ok" if r["objetivo_ok"] else "atencao"})
    if not previa and r.get("diretoria"):
        vereditos.append({"texto": r["diretoria"],
                          "estado": "ok" if r["diretoria_ok"] else "critico"})

    secoes = []

    def secao(titulo, itens):
        itens = [i for i in itens if i]
        if itens:
            secoes.append({"titulo": titulo, "itens": itens})

    def item(texto, estado="neutro"):
        return {"texto": texto, "estado": estado}

    destaques = []
    if r["artilheiro"]:
        nome, g, jj = r["artilheiro"]
        destaques.append(item("Artilheiro: %s, %s em %s" % (nome, eng.plural(g, "gol"), eng.plural(jj, "jogo")),
                              "ok"))
    if r["garcom"]:
        nome, a, jj = r["garcom"]
        destaques.append(item("Mais assistencias: %s, %d em %s" % (nome, a, eng.plural(jj, "jogo")), "ok"))
    for nome, d, o in (r.get("evolucao") or [])[:3]:
        destaques.append(item("%s cresceu %+d e chegou a %d de overall" % (nome, d, o)))
    if not previa:
        # os MEUS que pararam, no alto: o resumo abre sozinho na virada e ninguem precisa rolar
        # ate o fim para saber que o jogador se aposentou (resumo antigo nao tem a lista)
        secao("Despedidas no seu clube",
              [item(l["texto"], "atencao") for l in map(_linha_aposentado, r.get("aposentados_lista", []))
               if l["meu"]])
    secao("Destaques do elenco", destaques)

    pr = r.get("premios_ano")
    if pr:
        meu = r.get("clube")
        linhas = []
        for chave, rotulo in (("melhor", "Melhor jogador"), ("artilheiro", "Artilheiro"),
                              ("revelacao", "Revelacao")):
            g = pr.get(chave)
            if g:
                numero = eng.plural(g["gols"], "gol") if chave == "artilheiro" else "media %.2f" % g["media"]
                linhas.append(item("%s: %s (%s), %s" % (rotulo, g["nome"], g["clube"], numero),
                                   "ok" if g["clube"] == meu else "neutro"))
        nossos = [g["nome"] for g in pr.get("selecao", []) if g["clube"] == meu]
        if nossos:
            linhas.append(item("Na selecao do campeonato: " + ", ".join(nossos), "ok"))
        secao("Premios da %s" % pr["liga"], linhas)

    # dinheiro em tres linhas: o resultado, o que mais entrou e o que mais saiu
    ex = r.get("extrato") or {}
    dinheiro = [item("Caixa: %s no comeco, %s no fim (%s%s no ano)" % (
        eng.din(fin["caixa_ini"]), eng.din(fin["caixa_fim"]), "+" if saldo >= 0 else "-", eng.din(abs(saldo))),
        "ok" if saldo >= 0 else "critico")]
    rotulos = dict(eng.EXTRATO)
    entradas = sorted(((v, k) for k, v in ex.items() if v > 0), reverse=True)[:3]
    saidas = sorted((v, k) for k, v in ex.items() if v < 0)[:3]
    if entradas:
        dinheiro.append(item("Mais entrou: " + ", ".join("%s %s" % (rotulos.get(k, k), eng.din(v))
                                                        for v, k in entradas), "ok"))
    if saidas:
        dinheiro.append(item("Mais saiu: " + ", ".join("%s %s" % (rotulos.get(k, k), eng.din(-v))
                                                      for v, k in saidas), "critico"))
    if previa:
        dinheiro.append(item("A premiacao da liga entra quando o ano virar."))
    elif ex.get("premio_liga", 0) > 0 and "premio_liga" not in [k for _, k in entradas]:
        dinheiro.append(item("%s: %s" % (rotulos.get("premio_liga", "Premiacao da liga"),
                                         eng.din(ex["premio_liga"])), "ok"))
    secao("Dinheiro no ano", dinheiro)

    negocios = ([item("Vendeu %s ao %s por %s" % (n, cl, eng.din(v)), "ok") for n, cl, v in r["vendas"][:3]]
                + [item("Comprou %s do %s por %s" % (n, cl, eng.din(v))) for n, cl, v in r["compras"][:3]])
    extra = len(r["vendas"]) + len(r["compras"]) - len(negocios)
    if extra > 0:
        negocios.append(item("e mais %s" % eng.plural(extra, "negocio")))
    secao("Mercado", negocios)

    if not previa:
        # so o que pede acao ou muda o elenco de verdade
        mexidas = []
        if r["fim_contrato"]:
            mexidas.append(item("Contrato vencido, saem de graca se voce nao renovar: "
                                + ", ".join(r["fim_contrato"]), "critico"))
        if r["base_subiu"]:
            mexidas.append(item("Subiram da base: " + ", ".join(r["base_subiu"]), "ok"))
        if r["aposentados"]:
            mexidas.append(item("Pararam de jogar: " + ", ".join(r["aposentados"])))
        if r["saindo"]:
            mexidas.append(item("Voltam aos donos (fim de emprestimo): " + ", ".join(r["saindo"])))
        secao("Elenco para o ano que vem", mexidas)
        # o resto do futebol: os conhecidos que pararam (resumo antigo nao tem a lista)
        secao("Aposentados da temporada",
              [item(l["texto"]) for l in map(_linha_aposentado, r.get("aposentados_lista", []))
               if not l["meu"]])

    return {
        "previa": previa,
        "temporada": r["temporada"],
        "titulo": "Temporada %d" % r["temporada"],
        "subtitulo": "%s · %s · %do lugar de %d · meta era top %d" % (
            r["clube"], eng.liga_do_resumo(r), r["posicao"], r["total"], r["alvo"]),
        "conquistas": conquistas,
        "campanhas": [{"nome": c["nome"], "resultado": c["resultado"],
                       "estado": "ok" if c["estado"] == "titulo" else c["estado"],
                       "titulo": c["estado"] == "titulo"} for c in campanhas],
        "vereditos": vereditos,
        "tiles": [
            {"nome": "Posicao", "valor": "%do" % r["posicao"],
             "sub": "de %d na %s" % (r["total"], eng.liga_do_resumo(r)),
             "estado": "ok" if r["objetivo_ok"] else "atencao"},
            {"nome": "Campanha", "valor": "%d pts" % cam["p"],
             "sub": "%dV %dE %dD em %d jogos" % (cam["v"], cam["e"], cam["d"], cam["j"]), "estado": "neutro"},
            {"nome": "Caixa no ano", "valor": ("+" if saldo >= 0 else "") + eng.din(saldo),
             "sub": "%s no fim" % eng.din(fin["caixa_fim"]), "estado": "ok" if saldo >= 0 else "critico"},
        ],
        "secoes": secoes,
        "nota": ("Acesso, diretoria, fim de contratos, base e premiacao se decidem na virada: "
                 "clique em Comecar o ano %d." % (r["temporada"] + 1)) if previa else
                "O mercado ja esta aberto e o estadual so comeca quando voce mandar.",
    }


# ------------------------------------------------------------ ajuda e boas-vindas
def _janelas():
    """As semanas de janela, em faixas: 'semanas 1 a 4 e 19 a 22'."""
    sem = sorted(eng.JANELAS)
    faixas, ini = [], None
    for i, s in enumerate(sem):
        if ini is None:
            ini = s
        if i + 1 == len(sem) or sem[i + 1] != s + 1:
            faixas.append("%d a %d" % (ini, s) if s != ini else str(s))
            ini = None
    return " e ".join(faixas)


def ajuda():
    """O que cada tela faz e o que os termos querem dizer. Os numeros saem do
    motor, para a ajuda nao mentir quando uma regra mudar."""
    nomes = {k: n for k, n, _ in MENU}
    telas = {
        "painel": "O veredito da semana: se o time tem condicao de entrar em campo, a ultima "
                  "partida (com notas e lances) e o proximo adversario.",
        "calendario": "A temporada do seu clube semana a semana: jogos (com placar depois de "
                      "jogados), quando a janela abre e fecha e as datas FIFA.",
        "elenco": "Todos os seus jogadores. Marque varios para vender, renovar ou emprestar de uma vez.",
        "base": "Os garotos da academia. Nao jogam ate subir ao profissional; ao passar da idade, "
                "sobem ou sao liberados.",
        "treino": "Como o elenco evolui. O regime da semana vale para todos; o trabalho "
                  "individual acelera quem voce escolher.",
        "escalacao": "O time que entra em campo, a formacao, a tatica, o plano de jogo e as "
                     "instrucoes para quando estiver perdendo ou vencendo.",
        "tabela": "Classificacao das quatro series e dos estaduais do ano.",
        "copas": "Estaduais, series e copas: Copa do Brasil, Libertadores e Sul-Americana.",
        "mercado": "Comprar, vender, pegar e ceder por emprestimo. Negociar pode sempre; o "
                   "jogador so troca de clube com a janela aberta.",
        "financas": "Caixa, extrato do ano, patrocinio e folha salarial.",
        "estadio": "Preco do ingresso e obras de ampliacao.",
        "infra": "CT, departamento medico e academia de base: o que faz o elenco evoluir e "
                 "se machucar menos.",
        "noticias": "O que aconteceu no clube e no resto do futebol.",
        "estatisticas": "Os numeros do campeonato: artilharia, assistencias, nota media, cartoes, "
                        "melhor ataque e melhor defesa, liga por liga.",
        "clube": "O clube por dentro: cidade, estadio, numeros de agora e a sala de trofeus, "
                 "com a história real até 2026 e o que ele ganhou no jogo.",
        "carreira": "Sua trajetoria de treinador: clubes, titulos, marcos e propostas de emprego.",
    }
    termos = [
        ("OVR", "Overall: o nivel do jogador hoje, de 1 a 99."),
        ("Teto", "Ate onde o olheiro acha que ele pode chegar. E uma previsao, e se corrige "
                 "com o que ele render em campo."),
        ("Condicao", "O fisico. Abaixo de 60 o jogador rende bem menos."),
        ("Forma e moral", "Como ele vem jogando e como esta se sentindo no clube."),
        ("Nota", "Na partida: 6.0 e jogo correto; gol, assistencia e vitoria sobem, derrota desce."),
        ("Janela", "As semanas em que jogador pode entrar e sair: %s, mais a pre-temporada "
                   "e o estadual inteiros." % _janelas()),
        ("Intocavel", "No Mercado: o clube depende dele e o preco pedido sobe 55%."),
        ("Confianca", "O humor da diretoria, de 0 a 100, andando toda semana. Abaixo de %d vem o "
                      "aviso; depois do aviso, abaixo de %d, a demissao."
                      % (eng.CONFIANCA_AVISO, eng.CONFIANCA_DEMISSAO)),
        ("Premios do ano", "Na virada: melhor jogador (media de nota), artilheiro, revelacao "
                           "(ate %d anos) e a selecao de cada serie." % eng.REVELACAO_IDADE),
    ]
    return {
        "telas": [{"nome": nomes[k], "texto": telas[k]} for k, _, _ in MENU if k in telas],
        "termos": [{"nome": n, "texto": t} for n, t in termos],
    }


def boas_vindas(G):
    """A apresentacao da carreira nova, como a janela tkinter mostrava."""
    c = G["clubes"][G["clube"]]
    return {
        "clube": c["nome"],
        "linha": "%s · %s · caixa de %s · elenco de %s" % (
            eng.nome_da_liga(G, c["divisao"]), c["estadio"], eng.din(c["dinheiro"]),
            eng.plural(len(c["elenco"]), "jogador")),
        "objetivo": G["objetivo"],
        "aviso": "A diretoria avalia toda semana: abaixo de %d de confianca vem o aviso, e "
                 "depois dele, abaixo de %d, a demissao." % (eng.CONFIANCA_AVISO, eng.CONFIANCA_DEMISSAO),
        "passos": [
            {"nome": "Olhe o Painel", "texto": "Ele responde uma pergunta so: da para avancar a "
                                               "semana agora? A faixa colorida no alto e o veredito."},
            {"nome": "Confira a Escalacao", "texto": "O time se monta sozinho, mas e ali que ficam a "
                                                     "formacao, a tatica e o plano de jogo."},
            {"nome": "Avance a semana", "texto": "O botao azul no alto, a direita. Na volta aparece "
                                                 "a partida, com placar, lances e notas."},
        ],
        "sem_pressa": "Nada acontece enquanto voce nao avancar. Pode abrir todas as telas e "
                      "mexer no elenco antes de rolar a bola.",
    }


def ondas_caos(G):
    """Ondas ativas no modo caos, para a faixa do boletim Plantao."""
    if not eng.modo_caos(G):
        return []
    agora = eng.semana_absoluta(G)
    divs_todas = set(eng._divs_caos(G))
    saida = []
    for o in (G.get("caos") or {}).get("ondas") or []:
        divs = o.get("divisoes") or []
        if len(divs_todas) > 1 and set(divs) >= divs_todas:
            escopo = "Futebol nacional"
        else:
            escopo = ", ".join(eng.nome_da_liga(G, d) for d in divs)
        saida.append({
            "id": o["id"],
            "titulo": o["titulo"],
            "resumo": o["resumo"],
            "escopo": escopo,
            "restam": max(1, int(o["fim"]) - agora),
        })
    return saida
