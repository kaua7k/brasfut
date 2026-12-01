# -*- coding: utf-8 -*-
"""Competicoes: cada torneio do ano com a profundidade que ele tem.

Pontos corridos (as quatro series e a primeira fase dos estaduais): tabela
inteira, todas as rodadas com placar ou a jogar, e os meus jogos em destaque.
O estadual leva ainda os grupos, quando tem, e o mata-mata ate a final. Mata-mata (Copa do
Brasil, Libertadores, Sul-Americana): as fases ja jogadas com ida, volta e
penaltis, o sorteio da proxima e as que ainda vem, e onde o meu clube esta.

O motor so passou a guardar resultado por rodada e fase depois desta tela
existir. Save antigo mostra a tabela e o que vier dali para a frente - as
rodadas anteriores aparecem como "sem registro", e nao inventadas.
"""

from .sessao import SESSAO
from . import dto
import brasfut as eng


def _nome(G, cid):
    c = G["clubes"].get(cid)
    return c["nome"] if c else "?"


# ================================================================== lista
def _lista(G):
    """Todos os torneios do ano, os do meu clube primeiro."""
    meu = G["clube"]
    c = G["clubes"][meu]
    itens = []
    for chave, cp in G["copas"].items():
        participa = eng.vivo_na_copa(cp, meu) or eng.grupo_de(cp, meu) is not None or any(
            meu in (j["a"], j["b"]) for h in cp.get("historico", []) for j in h["jogos"])
        if cp["campeao"]:
            estado = "campeao: %s" % _nome(G, cp["campeao"])
        else:
            estado = eng.fase_da_copa(cp).lower()
        itens.append({**dto.competicao(G, chave),
                      "id": "copa:" + chave, "nome": cp["nome"], "tipo": "mata-mata",
                      "meu": participa, "estado": estado,
                      "vivo": eng.vivo_na_copa(cp, meu), "grupo": dto.regiao_copa(chave, cp)})
    cp = eng.copinha(G)
    if cp:
        itens.append({**dto.competicao(G, "copinha"),
                      "id": "copinha", "nome": "Copinha (sub-20)", "tipo": "mata-mata",
                      "grupo": dto.BRASIL, "meu": meu in cp["times"],
                      "estado": ("campeao: %s" % _nome(G, cp["campeao"]) if cp["campeao"]
                                 else eng.nome_fase(len(cp["vivos"])).lower()),
                      "vivo": meu in cp["vivos"] and not cp["campeao"]})
    for d in "ABCD":
        liga = G["ligas"][d]
        itens.append({**dto.competicao(G, "liga", div=d),
                      "id": "liga:" + d, "nome": "Serie " + d, "tipo": "pontos", "grupo": dto.BRASIL,
                      "meu": c["divisao"] == d,
                      "estado": "rodada %d de %d" % (liga["rodada"], len(liga["rodadas"])),
                      "vivo": c["divisao"] == d})
    for k, liga in eng.ligas_ext(G).items():
        itens.append({**dto.competicao(G, "liga", div=k),
                      "id": "liga:" + k, "nome": liga["nome"], "tipo": "pontos",
                      "grupo": dto.regiao_liga(k), "meu": c["divisao"] == k,
                      "estado": "rodada %d de %d" % (liga["rodada"], len(liga["rodadas"])),
                      "vivo": c["divisao"] == k})
    for chave, est in sorted(eng.estaduais(G).items(),
                             key=lambda kv: (meu not in kv[1]["times"], kv[1]["nome"])):
        campanha = eng.campanha_estadual(G, est, meu)
        caiu = campanha.startswith("eliminado") or campanha.endswith("mata-mata")
        itens.append({**dto.competicao(G, "estadual", est=est),
                      "id": "est:" + chave, "nome": est["nome"], "tipo": "pontos",
                      "grupo": dto.ESTADUAIS, "meu": meu in est["times"],
                      "estado": ("campeao: %s" % _nome(G, est["campeao"])
                                 if eng.estadual_terminado(est) and est.get("campeao")
                                 else eng.etapa_estadual(est).lower()),
                      "vivo": meu in est["times"] and not eng.estadual_terminado(est)
                              and not caiu})
    ordem = (dto.BRASIL, dto.ESTADUAIS, dto.AMERICA_SUL, dto.EUROPA, dto.MUNDIAL, dto.OUTRAS)
    itens.sort(key=lambda x: (not x["meu"], ordem.index(x["grupo"])))
    for item in itens:
        if item["meu"]:
            item["resumo"] = _resumo(G, item["id"])
    return itens


# ============================================================ resumo do hub
JANELA_RESUMO = 5      # a minha linha, duas acima e duas abaixo


def _janela_tabela(linhas):
    """A minha linha com 2 acima e 2 abaixo: 5 linhas, a janela encosta na ponta da tabela."""
    i = next((k for k, l in enumerate(linhas) if l["eu"]), 0)
    ini = max(0, min(i - 2, len(linhas) - JANELA_RESUMO))
    return [{k: l[k] for k in ("pos", "clube", "p", "j", "sg", "eu", "zona")}
            for l in linhas[ini:ini + JANELA_RESUMO]]


def _confronto(G, fase, a, b, ida=None, volta=None, em_casa=None, unico=False, espera=None):
    """O meu confronto da fase em curso, do meu ponto de vista (`ida` e `volta` vem do G como
    [gols de a, gols de b]); `adversario` None quando eu espero a fase (so `espera`)."""
    meu = G["clube"]
    adv = None if b is None else (b if a == meu else a)

    def visto(p):
        return None if not p else ([p[0], p[1]] if a == meu else [p[1], p[0]])

    ida_v, volta_v = visto(ida), visto(volta)
    return {"tipo": "confronto", "fase": fase,
            "adversario": _nome(G, adv) if adv is not None else None,
            "jogo_unico": unico, "em_casa": em_casa, "ida": ida_v, "volta": volta_v,
            "agregado": [ida_v[0] + volta_v[0], ida_v[1] + volta_v[1]] if ida_v and volta_v else None,
            "espera": [_nome(G, x) for x in espera or []]}


def _par_sorteado(cp, meu):
    """O meu par no sorteio guardado da fase (so leitura: sorteio_da_copa pode sortear em save
    antigo, e abrir o hub nao pode mexer no mundo). None se o sorteio nao bate com os vivos."""
    pares = cp.get("sorteio") or []
    if sorted(x for p in pares for x in p) != sorted(cp["vivos"]):
        return None
    return next((p for p in pares if meu in p), None)


def _resumo_copa(G, chave, meu):
    cp = G["copas"][chave]
    if cp["campeao"]:
        return None
    if eng.em_grupos(cp):
        g = eng.grupo_de(cp, meu)
        if g is None:
            return None
        vagas = dto.vagas_grupo_copa(cp)
        linhas = []
        for i, cid in enumerate(eng.classificacao(G, g), 1):
            t = g["tabela"][str(cid)]
            linhas.append({"pos": i, "clube": G["clubes"][cid]["nome"], "p": t["p"], "j": t["j"],
                           "sg": t["gp"] - t["gc"], "eu": cid == meu, "zona": "alta" if i <= vagas else ""})
        return {"tipo": "tabela", "linhas": _janela_tabela(linhas)}
    espera = cp.get("espera") or []
    if meu in espera:
        return _confronto(G, eng.fase_da_copa(cp), meu, None, espera=espera)
    par = _par_sorteado(cp, meu)
    if not par or meu not in cp["vivos"]:
        return None
    _final, unico, neutro = eng.formato_da_fase(cp)
    return _confronto(G, eng.fase_da_copa(cp), par[0], par[1], em_casa=None if neutro else par[0] == meu,
                      unico=unico, espera=espera)


def _resumo_copinha(G, meu):
    cp = eng.copinha(G)
    if not cp or cp["campeao"] or meu not in cp["vivos"]:
        return None
    par = _par_sorteado(cp, meu)
    if not par:
        return None
    return _confronto(G, eng.nome_fase(len(cp["vivos"])), par[0], par[1], unico=True)


def _resumo_pontos(G, alvo, meu):
    est = eng.estaduais(G).get(alvo[4:]) if alvo.startswith("est:") else None
    if est is not None:
        if meu not in est["times"] or eng.estadual_terminado(est):
            return None
        if est["rodada"] >= len(est["rodadas"]) and eng.tem_mata(est):
            fase = est["mata"][est["mata_fase"]]
            j = next((j for j in fase["jogos"] if meu in (j["a"], j["b"])), None)
            if j is None:
                return None
            # ida e volta do estadual sao semanas diferentes: com a ida jogada (perna 1) o mandante troca
            em_casa = j["b"] == meu if est.get("perna") else j["a"] == meu
            return _confronto(G, fase["nome"], j["a"], j["b"], j.get("ida"), j.get("volta"),
                              em_casa=em_casa, unico=not fase["ida_volta"])
    t = dto.tabela(alvo)
    # estadual com grupos: a tabela e a do meu grupo
    linhas = next((g["linhas"] for g in t.get("grupos") or [] if any(l["eu"] for l in g["linhas"])), None) \
        or t["linhas"]
    return {"tipo": "tabela", "linhas": _janela_tabela(linhas)} if linhas else None


def _resumo(G, alvo):
    """O que o bloco do meu torneio mostra no hub, sem abrir o torneio: a tabela ao meu redor
    (pontos corridos e grupos) ou o meu confronto da fase (mata-mata). So leitura do G; None
    quando nao ha o que mostrar (eliminado, campeao, ainda sem sorteio)."""
    meu = G["clube"]
    if alvo.startswith(("liga:", "est:")):
        return _resumo_pontos(G, alvo, meu)
    if alvo == "copinha":
        return _resumo_copinha(G, meu)
    if alvo.startswith("copa:"):
        return _resumo_copa(G, alvo[5:], meu)
    return None


def _padrao(G):
    meu = G["clube"]
    if G["fase"] in ("estadual", "entretemporada"):
        for chave, est in eng.estaduais(G).items():
            if meu in est["times"]:
                return "est:" + chave
    return "liga:" + G["clubes"][meu]["divisao"]


# ========================================================= pontos corridos
def _pontos(G, liga, alvo, titulo):
    meu = G["clube"]
    resultados = liga.get("resultados") or []
    jogadas = liga["rodada"]
    # quantas rodadas o motor jogou antes de comecar a guardar resultado
    sem_registro = max(0, jogadas - len(resultados))
    rodadas = []
    for i, jogos in enumerate(liga["rodadas"]):
        placares = {}
        if i < jogadas and i >= sem_registro:
            for casa, fora, gc, gf in resultados[i - sem_registro]:
                placares[(casa, fora)] = (gc, gf)
        elif i == jogadas - 1 and liga.get("ultimos"):
            for casa, fora, gc, gf in liga["ultimos"]:
                placares[(casa, fora)] = (gc, gf)
        linha = []
        for casa, fora in jogos:
            p = placares.get((casa, fora))
            linha.append({"casa": _nome(G, casa), "fora": _nome(G, fora),
                          "gc": p[0] if p else None, "gf": p[1] if p else None,
                          "meu": meu in (casa, fora),
                          "resultado": (None if not p or meu not in (casa, fora) else
                                        _resultado(p[0], p[1], casa == meu))})
        rodadas.append({"numero": i + 1, "jogada": i < jogadas,
                        "registrada": i >= sem_registro or i == jogadas - 1 or i >= jogadas,
                        "jogos": linha})

    tabela = dto.tabela(alvo)
    meus = [dict(j, rodada=r["numero"]) for r in rodadas for j in r["jogos"] if j["meu"]]
    return {
        "tipo": "pontos", "titulo": titulo, "id": alvo,
        "legenda": tabela["legenda"], "linhas": tabela["linhas"], "vazio": tabela["vazio"],
        "rodadas": rodadas, "rodada_atual": min(jogadas, len(rodadas) - 1) if rodadas else 0,
        "jogadas": jogadas, "meus_jogos": meus,
        "aviso": ("As %d primeiras rodadas foram jogadas antes de o jogo guardar "
                  "resultado por rodada: aparecem sem placar." % sem_registro) if sem_registro > 1 else None,
    }


def _resultado(gc, gf, em_casa):
    gm, gs = (gc, gf) if em_casa else (gf, gc)
    return "V" if gm > gs else ("E" if gm == gs else "D")


# =============================================================== mata-mata
def _jogo_copa(G, j, meu):
    a, b = j["a"], j["b"]
    agregado = None
    if j.get("volta"):
        agregado = [j["ida"][0] + j["volta"][0], j["ida"][1] + j["volta"][1]]
    return {"a": _nome(G, a), "b": _nome(G, b), "ida": j["ida"], "volta": j.get("volta"),
            "agregado": agregado,
            "penaltis": _nome(G, j["penaltis"]) if j.get("penaltis") else None,
            "vencedor": _nome(G, j["venc"]) if j.get("venc") else None,
            "venceu_a": j["venc"] == a if j.get("venc") else None,
            "meu": meu in (a, b), "passei": j["venc"] == meu if j.get("venc") else None}


def _copa(G, chave, alvo):
    cp = G["copas"][chave]
    meu = G["clube"]
    fases = []
    for h in cp.get("historico", []):
        # semana 0 = jogada durante o estadual (Supercopa, Recopa)
        fases.append({"nome": h["fase"], "semana": h["semana"] or None, "estado": "jogada",
                      "nota": None if h["semana"] else "no estadual",
                      "jogos": [_jogo_copa(G, j, meu) for j in h["jogos"]]})
    jogadas_sem_registro = cp["fase"] - len(fases)
    sorteio = eng.sorteio_da_copa(G, chave)
    nomes = cp.get("fases") or []
    grupos = _grupos_copa(G, cp)
    if eng.em_grupos(cp):
        # o mata-mata ainda nao tem confronto: so as fases, na ordem
        for k, sem in enumerate(cp["semanas"]):
            fases.append({"nome": nomes[k] if k < len(nomes) else "Fase %d" % (k + 1),
                          "semana": sem, "estado": "futura", "jogos": [],
                          "nota": "depois dos grupos" if k == 0 else None})
    elif not cp["campeao"] and cp["fase"] < len(cp["semanas"] or cp.get("semanas_est") or []):
        # Supercopa e Recopa marcam a rodada do estadual, nao a semana da liga
        no_estadual = not cp["semanas"]
        semanas = cp.get("semanas_est") if no_estadual else cp["semanas"]
        quando = ("rodada %d do estadual" % semanas[cp["fase"]]) if no_estadual else None
        if sorteio:
            fases.append({"nome": eng.fase_da_copa(cp),
                          "semana": None if no_estadual else semanas[cp["fase"]],
                          "estado": "sorteada", "nota": quando,
                          "jogos": [{"a": _nome(G, a), "b": _nome(G, b), "ida": None, "volta": None,
                                     "agregado": None, "penaltis": None, "vencedor": None,
                                     "venceu_a": None, "meu": meu in (a, b), "passei": None}
                                    for a, b in sorteio]})
        else:
            # Intercontinental antes da final da Libertadores: ainda sem os lados
            fases.append({"nome": eng.fase_da_copa(cp), "semana": semanas[cp["fase"]],
                          "estado": "futura", "jogos": [],
                          "nota": ("campeao da Libertadores x melhor da MLS"
                                   if cp.get("intercontinental") else "a definir")})
        n = (len(cp["vivos"]) // 2) + len(cp.get("espera", []))
        if cp.get("intercontinental") and not cp["vivos"]:
            n = 2                       # o vencedor do Derby e o campeao europeu
        for k, sem in enumerate(semanas[cp["fase"] + 1:], cp["fase"] + 1):
            if n < 2:
                break
            fases.append({"nome": nomes[k] if k < len(nomes) else eng.nome_fase(n),
                          "semana": sem, "estado": "futura", "jogos": [],
                          "nota": ("contra o campeao da Champions" if cp.get("intercontinental")
                                   else None)})
            n //= 2

    # onde o meu clube esta nesta copa, numa frase
    situacao = None
    meu_grupo = eng.grupo_de(cp, meu)
    if cp["campeao"] == meu:
        situacao = {"estado": "ok", "texto": "Campeao! O titulo e seu."}
    elif eng.em_grupos(cp) and meu_grupo:
        pos = eng.classificacao(G, meu_grupo).index(meu) + 1
        if cp.get("formato") == "suico":
            passam = "do 1o ao 8o direto nas oitavas; do 9o ao 24o no playoff"
        elif chave == "lib":
            passam = "os 2 primeiros vao as oitavas; o 3o cai para a Sul-Americana"
        else:
            passam = "o 1o vai as oitavas e o 2o joga o playoff"
        corte = 8 if cp.get("formato") == "suico" else (2 if chave == "lib" else 1)
        situacao = {"estado": "ok" if pos <= corte else "neutro",
                    "texto": "%s: %do lugar depois de %s. %s." % (
                        meu_grupo["nome"], pos, eng.plural(meu_grupo["rodada"], "rodada"),
                        passam[0].upper() + passam[1:])}
    elif meu in cp.get("espera", []):
        situacao = {"estado": "ok", "texto": "Primeiro do grupo: espera nas oitavas o vencedor do playoff."}
    elif meu in cp["vivos"] and not cp["campeao"]:
        par = next((p for p in sorteio if meu in p), None)
        if par:
            adv = par[1] if par[0] == meu else par[0]
            final = len(cp["vivos"]) == 2
            situacao = {"estado": "ok", "texto": "Vivo. %s contra %s na semana %d%s." % (
                eng.fase_da_copa(cp), _nome(G, adv), cp["semanas"][cp["fase"]],
                " (jogo unico, campo neutro)" if final else
                (", ida em casa" if par[0] == meu else ", ida fora"))}
    else:
        for f in fases:
            for j in f["jogos"]:
                if j["meu"] and j["vencedor"] and not j["passei"]:
                    situacao = {"estado": "critico",
                                "texto": "Eliminado na %s por %s." % (f["nome"].lower(), j["vencedor"])}
        if situacao is None and meu_grupo:
            situacao = {"estado": "critico", "texto": "Eliminado na fase de grupos (%s)." % meu_grupo["nome"]}
        if situacao is None and not any(j["meu"] for f in fases for j in f["jogos"]):
            situacao = {"estado": "neutro", "texto": "Seu clube nao disputa esta copa neste ano."}
    return {
        "tipo": "mata-mata", "titulo": cp["nome"], "id": alvo,
        "campeao": _nome(G, cp["campeao"]) if cp["campeao"] else None,
        "situacao": situacao, "fases": fases, "grupos": grupos,
        "titulo_grupos": eng.FASE_LIGA if cp.get("formato") == "suico" else eng.FASE_GRUPOS,
        "nota_grupos": (
            "Verde: direto nas oitavas. Amarelo: playoff das oitavas. O resto esta fora."
            if cp.get("formato") == "suico" else
            "Verde: segue para o mata-mata. Amarelo: Libertadores, cai para o playoff da "
            "Sul-Americana; Sul-Americana, joga o playoff.") if grupos else None,
        "em_grupos": eng.em_grupos(cp),
        "aviso": ("%s antes de o jogo guardar o chaveamento."
                  % ("1 fase foi jogada" if jogadas_sem_registro == 1
                     else "%d fases foram jogadas" % jogadas_sem_registro))
                 if jogadas_sem_registro > 0 else None,
    }


def _grupos_copa(G, cp):
    """Tabela e jogos de cada grupo da copa continental; o meu grupo primeiro."""
    if not cp.get("grupos"):
        return None
    meu = G["clube"]
    suico = cp.get("formato") == "suico"
    vagas = dto.vagas_grupo_copa(cp)
    fora = []
    for g in cp["grupos"]:
        linhas = []
        for i, cid in enumerate(eng.classificacao(G, g), 1):
            t = g["tabela"][str(cid)]
            linhas.append({"pos": i, "clube": _nome(G, cid), "p": t["p"], "j": t["j"], "v": t["v"],
                           "e": t["e"], "d": t["d"], "gp": t["gp"], "gc": t["gc"],
                           "sg": t["gp"] - t["gc"], "eu": cid == meu, "grupo": g["nome"],
                           "zona": "alta" if i <= vagas else
                                   ("media" if (i <= 24 if suico else i == vagas + 1) else "")})
            linhas[-1]["zona_texto"] = {"alta": "classifica", "media": "playoff"}.get(linhas[-1]["zona"])
        jogos = []
        for k, rodada in enumerate(g["rodadas"]):
            placares = {(a, b): (x, y) for a, b, x, y in (g["resultados"][k] if k < len(g["resultados"]) else [])}
            for a, b in rodada:
                pl = placares.get((a, b))
                jogos.append({"rodada": k + 1, "semana": cp["semanas_grupos"][k],
                              "casa": _nome(G, a), "fora": _nome(G, b),
                              "gc": pl[0] if pl else None, "gf": pl[1] if pl else None,
                              "meu": meu in (a, b),
                              "resultado": _resultado(pl[0], pl[1], a == meu) if pl and meu in (a, b) else None})
        fora.append({"nome": g["nome"], "linhas": linhas, "jogos": jogos,
                     "meu": meu in g["times"]})
    fora.sort(key=lambda x: not x["meu"])
    return fora


# ================================================================ estadual
def _estadual(G, est, alvo):
    """Primeira fase como pontos corridos (grupos, se houver) e, por cima, o
    mata-mata: fases jogadas, a que esta em curso e as que ainda vem."""
    meu = G["clube"]
    detalhe = _pontos(G, est, alvo, est["nome"])
    tabela = dto.tabela(alvo)
    detalhe["grupos"] = tabela.get("grupos")
    detalhe["fase1"] = est.get("nome1") or "Primeira fase"
    detalhe["mata"] = None
    detalhe["situacao"] = None
    if not eng.tem_mata(est):
        return detalhe

    fases = []
    for k, f in enumerate(est["mata"]):
        if k < est["mata_fase"] or eng.estadual_terminado(est):
            estado = "jogada"
        elif f["jogos"]:
            estado = "sorteada"
        else:
            estado = "futura"
        nota = None
        if estado == "sorteada":
            nota = eng.etapa_estadual(est).split(", ", 1)[-1] if k == est["mata_fase"] else None
        elif estado == "futura":
            nota = ("classificados: %d por grupo" % eng.vagas_por_grupo(est)
                    if k == 0 and est.get("grupos") else
                    "os %d primeiros" % eng.vagas_por_grupo(est) if k == 0 else "a definir")
        fases.append({"nome": f["nome"] + (" (ida e volta)" if f["ida_volta"] else " (jogo unico)"),
                      "semana": eng.semana_da_fase(est, k), "estado": estado, "nota": nota,
                      "jogos": [_jogo_copa(G, j, meu) for j in f["jogos"]]})
    detalhe["mata"] = fases

    if meu in est["times"]:
        campanha = eng.campanha_estadual(G, est, meu)
        if campanha == "campeao":
            situacao = {"estado": "ok", "texto": "Campeao! O titulo e seu."}
        elif campanha.startswith("vivo"):
            situacao = {"estado": "ok", "texto": "Vivo no mata-mata: %s." % campanha[6:]}
        elif campanha == "vice-campeao" or campanha.startswith("eliminado")                 or campanha.endswith("mata-mata"):
            situacao = {"estado": "critico", "texto": "Campanha encerrada: %s." % campanha}
        else:
            situacao = {"estado": "neutro",
                        "texto": "%s: voce esta em %s. Passam %d%s ao mata-mata." % (
                            detalhe["fase1"], campanha, eng.vagas_por_grupo(est),
                            " por grupo" if est.get("grupos") else "")}
        detalhe["situacao"] = situacao
    return detalhe


# ================================================================= copinha
def _copinha(G, alvo):
    """A Copinha no formato das copas: fases jogadas (rodada do estadual na
    nota), a sorteada e as que faltam; por cima, a campanha do meu sub-20 e,
    no fim, a artilharia e os destaques."""
    cp = eng.copinha(G)
    meu = G["clube"]
    fases = []
    for h in cp["historico"]:
        rodada = h.get("rodada_est") or 0
        fases.append({"nome": h["fase"], "semana": None, "estado": "jogada",
                      "nota": ("rodada %d do estadual" % rodada) if rodada else "em janeiro",
                      "jogos": [_jogo_copa(G, j, meu) for j in h["jogos"]]})
    if not cp["campeao"]:
        n = len(cp["vivos"])
        for k in range(cp["fase"], len(eng.COPINHA_RODADAS)):
            if n < 2:
                break
            sorteada = k == cp["fase"]
            fases.append({"nome": eng.nome_fase(n), "semana": None,
                          "estado": "sorteada" if sorteada else "futura",
                          "nota": "rodada %d do estadual" % eng.COPINHA_RODADAS[k],
                          "jogos": [{"a": _nome(G, a), "b": _nome(G, b), "ida": None, "volta": None,
                                     "agregado": None, "penaltis": None, "vencedor": None,
                                     "venceu_a": None, "meu": meu in (a, b), "passei": None}
                                    for a, b in cp["sorteio"]] if sorteada else []})
            n //= 2

    campanha = eng.campanha_copinha(G, meu)
    if campanha == "campeao":
        situacao = {"estado": "ok", "texto": "Campeao! O sub-20 levou a Copinha."}
    elif campanha == "nao disputa":
        situacao = {"estado": "neutro", "texto": "Seu clube nao disputa a Copinha neste ano "
                                                 "(entram as 32 melhores academias do pais)."}
    elif campanha.startswith("vivo"):
        situacao = {"estado": "ok", "texto": "Sub-20 vivo: %s. Jogo unico, campo neutro." % campanha[6:]}
    else:
        situacao = {"estado": "critico", "texto": "Campanha do sub-20 encerrada: %s." % campanha}

    destaques = []
    for d in cp.get("destaques", []):
        destaques.append({"texto": "%s: %s, %d anos, %s (%s)" % (
            d["premio"], d["nome"], d["idade"], d["clube"], eng.plural(d["gols"], "gol")),
            "meu": d.get("clube_id") == meu, "estado": "ok"})
    nomes = {d["id"] for d in cp.get("destaques", [])}
    for pid, gols in eng.artilharia_copinha(G, cp)[:5]:
        if pid in nomes:
            continue
        j = G["jogadores"][pid]
        destaques.append({"texto": "%s, %s (%s)" % (
            j["nome"], _nome(G, cp["clube_de"].get(str(pid))), eng.plural(gols, "gol")),
            "meu": cp["clube_de"].get(str(pid)) == meu, "estado": "neutro"})
    return {
        "tipo": "mata-mata", "titulo": eng.COPINHA_NOME, "id": alvo,
        "campeao": _nome(G, cp["campeao"]) if cp["campeao"] else None,
        "situacao": situacao, "fases": fases, "grupos": None, "em_grupos": False,
        "aviso": None,
        "destaques": destaques or None,
        "nota_destaques": ("O time e a base mais os garotos de ate 20 anos fora do XI titular; "
                           "nada da Copinha mexe no profissional. Artilheiro (3 gols ou mais) e "
                           "craque do campeao ganham vitrine: um ponto de overall e o teto revisto. "
                           "Campeao leva %s, vice %s." % (eng.din(eng.COPINHA_PREMIO),
                                                          eng.din(eng.COPINHA_PREMIO_VICE))),
    }


# ==================================================================== tela
def tela(alvo=None):
    G = SESSAO.exigir()
    alvo = alvo or _padrao(G)
    if alvo == "copinha" and eng.copinha(G):
        detalhe = _copinha(G, alvo)
    elif alvo.startswith("copa:") and alvo[5:] in G["copas"]:
        detalhe = _copa(G, alvo[5:], alvo)
    elif alvo.startswith("est:") and alvo[4:] in eng.estaduais(G):
        detalhe = _estadual(G, eng.estaduais(G)[alvo[4:]], alvo)
    elif alvo.startswith("ext:") and alvo[4:] in G["ligas"]:
        alvo = "liga:" + alvo[4:]
        detalhe = _pontos(G, G["ligas"][alvo[5:]], alvo, eng.nome_da_liga(G, alvo[5:]))
    else:
        d = alvo[5:] if alvo.startswith("liga:") and alvo[5:] in G["ligas"] else \
            G["clubes"][G["clube"]]["divisao"]
        alvo = "liga:" + d
        detalhe = _pontos(G, G["ligas"][d], alvo, eng.nome_da_liga(G, d))
    detalhe.update(dto.competicao_do_alvo(G, alvo))
    return {"cabecalho": dto.cabecalho(G), "titulo": "Competicoes",
            "subtitulo": "Temporada %d · tudo o que o seu clube disputa, e o resto do pais"
                         % G["temporada"],
            "lista": _lista(G), "alvo": alvo, "detalhe": detalhe}
