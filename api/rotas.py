# -*- coding: utf-8 -*-
"""URL -> funcao. Nenhuma regra de jogo mora aqui.

Toda rota que escreve no mundo pega o cadeado da sessao e salva antes de
responder: a interface web pode ser fechada no meio de qualquer acao, e um
jogo perdido por causa disso seria culpa da arquitetura, nao do usuario.
"""

import base64
import gzip
import json
import os
import re
import traceback
import unicodedata

from . import avanco, competicoes, config, dto, exibicao, mercado, numeros, sessao
from .sessao import SESSAO, SemJogo
import brasfut as eng

ROTAS = {}


def rota(metodo, caminho):
    def registra(func):
        ROTAS[(metodo, caminho)] = func
        return func
    return registra


class ErroDeUso(Exception):
    """Pedido malformado: culpa do cliente, responde 400."""


# ------------------------------------------------------------------- leitura
@rota("GET", "/api/estado")
def estado(_corpo):
    """A primeira pergunta do cliente: da para jogar, e de onde comeco?"""
    base = {"versao": eng.VERSAO, "config": config.ler(), "slots": _slots(), "slot": SESSAO.slot}
    if SESSAO.G is None:
        if SESSAO.tem_save():
            return dict(base, jogo="tem_save", save=_sobre_o_save())
        return dict(base, jogo="sem_save")
    return dict(base, jogo="pronto", cabecalho=dto.cabecalho(SESSAO.exigir()),
                pendencia=SESSAO.pendencia)


def _sobre_o_save():
    """Quem esta no save, para o menu dizer o que 'Continuar' abre. Le o
    arquivo sem adotar o mundo: abrir continua sendo decisao do usuario."""
    for s in SESSAO.slots():
        if not s["vazio"] and s.get("tecnico"):
            return {"tecnico": s["tecnico"], "clube": s.get("clube", ""),
                    "temporada": s.get("temporada"), "semana": s.get("semana")}
    return None


def _slots():
    """Os tres slots, cada um com o escudo do clube para o menu."""
    return [dict(s, escudo=dto.escudo_de(s["clube"])) if s.get("clube") else s for s in SESSAO.slots()]


def _slot(corpo):
    """O slot pedido (1 a 3), ou o atual se o cliente nao disse."""
    n = (corpo or {}).get("slot", SESSAO.slot)
    if n not in sessao.SLOTS:
        raise ErroDeUso("slot invalido")
    return n


@rota("GET", "/api/config")
def ver_config(_corpo):
    return {"config": config.ler(), "dificuldades": _dificuldades()}


@rota("POST", "/api/config")
def gravar_config(corpo):
    return {"config": config.gravar(corpo or {}), "dificuldades": _dificuldades()}


def _dificuldades():
    return [{"id": k, "nome": d["nome"], "desc": d["desc"]} for k, d in eng.DIFICULDADES.items()]


@rota("GET", "/api/painel")
def painel(_corpo):
    with SESSAO.cadeado:
        return {"painel": dto.painel(), "pendencia": SESSAO.pendencia}


# -------------------------------------------------------------------- inicio
@rota("POST", "/api/abrir")
def abrir(corpo):
    """Continua o jogo salvo no slot pedido (padrao: o atual)."""
    with SESSAO.cadeado:
        n = _slot(corpo)
        if not os.path.exists(SESSAO.caminho_slot(n)):
            raise ErroDeUso("esse slot esta vazio")
        SESSAO.usar_slot(n)
        SESSAO.carregar()
        return {"jogo": "pronto", "cabecalho": dto.cabecalho(SESSAO.exigir()),
                "pendencia": SESSAO.pendencia}


# ----------------------------------------------------- save em arquivo (levar entre aparelhos)
LIMITE_SAVE_IMPORTADO = 64 * 1024 * 1024     # bytes, ja decodificado: um save de verdade tem ~10 MB


def _nome_do_arquivo(meta):
    base = unicodedata.normalize("NFKD", (meta or {}).get("clube") or "save").encode("ascii", "ignore").decode()
    base = re.sub(r"[^a-z0-9]+", "-", base.lower()).strip("-") or "save"
    return "brasfut-%s-t%s-s%s.json.gz" % (base, (meta or {}).get("temporada", ""), (meta or {}).get("semana", ""))


@rota("POST", "/api/save/exportar")
def exportar_save(corpo):
    """O save de um slot (padrao: o atual) como arquivo: o JSON do save em gzip, em base64
    (`dados`). O slot aberto e gravado antes, para o arquivo ter o que a tela mostra."""
    with SESSAO.cadeado:
        n = _slot(corpo)
        if SESSAO.G is not None and n == SESSAO.slot and not getattr(SESSAO, "_pendente_novo", None):
            SESSAO.salvar()
        caminho = SESSAO.caminho_slot(n)
        if not os.path.exists(caminho):
            raise ErroDeUso("Esse slot esta vazio: nao ha save para exportar.")
        with open(caminho, "rb") as f:
            try:
                bruto = eng.descomprimir_save(f.read())      # o arquivo exportado e sempre gzip do JSON puro
            except eng.SaveInvalido as e:
                raise ErroDeUso(str(e))
        meta = eng.ler_resumo_save(caminho)
        comprimido = gzip.compress(bruto, 6)
        return {"arquivo": _nome_do_arquivo(meta), "dados": base64.b64encode(comprimido).decode("ascii"),
                "bytes": len(comprimido), "resumo": meta}


def _quem(meta):
    return "%s (%s), temporada %s, semana %s" % (
        meta.get("clube") or "sem clube", "Serie %s" % meta["divisao"] if meta.get("divisao") else "sem divisao",
        meta.get("temporada"), meta.get("semana"))


def _gravar_importado(G, caminho):
    """Grava o save importado sem risco para o slot: escreve ao lado, confere que abre e so entao
    troca o arquivo do slot. Se algo falha, o slot fica como estava."""
    tmp = caminho + ".importado"
    resumo, resumo_tmp = eng.caminho_resumo_save(caminho), eng.caminho_resumo_save(tmp)
    try:
        eng.salvar(G, tmp)
        eng.carregar(tmp)
        os.replace(tmp, caminho)
        if os.path.exists(resumo_tmp):
            os.replace(resumo_tmp, resumo)
    except OSError as e:
        raise ErroDeUso("Nao deu para gravar o save importado: %s." % e)
    except Exception:
        raise ErroDeUso("Esse save esta quebrado e nao deu para abrir.")
    finally:
        for arq in (tmp, tmp + ".tmp", resumo_tmp):
            if os.path.exists(arq):
                os.remove(arq)


@rota("POST", "/api/save/importar")
def importar_save(corpo):
    """Um save de arquivo (o `dados` do exportar, ou o JSON do save puro, em base64) no slot
    pedido (padrao: o atual). Sem `confirmar` so confere e devolve a pergunta; com `confirmar`
    grava no slot (a migracao de save antigo roda ao abrir) e, se e a carreira aberta, a recarrega.
    Arquivo que nao e save do BRASFUT e recusado antes de qualquer gravacao."""
    with SESSAO.cadeado:
        n = _slot(corpo)
        try:
            bruto = base64.b64decode(str((corpo or {}).get("dados") or ""), validate=True)
        except ValueError:
            raise ErroDeUso("Esse arquivo nao e um save do BRASFUT.")
        if not bruto or len(bruto) > LIMITE_SAVE_IMPORTADO:
            raise ErroDeUso("Esse arquivo nao e um save do BRASFUT.")
        try:
            G = eng.save_de_bytes(bruto)
        except eng.SaveInvalido as e:
            raise ErroDeUso(str(e))
        novo = eng.resumo_save(G)
        caminho = SESSAO.caminho_slot(n)
        atual = eng.ler_resumo_save(caminho) if os.path.exists(caminho) else None
        if not (corpo or {}).get("confirmar"):
            texto = "O arquivo traz %s, tecnico %s." % (_quem(novo), novo["tecnico"])
            if atual:
                texto += " O slot %d tem %s e sera substituido: nao da para desfazer." % (n, _quem(atual))
            return {"slot": n, "novo": novo, "atual": atual,
                    "confirmar": {"titulo": ("Substituir a carreira do slot %d?" if atual else "Importar para o slot %d?") % n,
                                  "texto": texto, "perigo": bool(atual)}}
        aberta = SESSAO.G is not None and n == SESSAO.slot
        _gravar_importado(G, caminho)
        resposta = {"slots": _slots(), "slot": n, "importado": novo}
        if aberta:
            try:
                SESSAO.carregar()
            except Exception:
                raise ErroDeUso("Esse save esta quebrado e nao deu para abrir.")
            resposta.update(jogo="pronto", cabecalho=dto.cabecalho(SESSAO.exigir()), pendencia=SESSAO.pendencia)
        return resposta


@rota("POST", "/api/novo")
def novo(corpo):
    """Cria o mundo e devolve os clubes para escolher. Nada e salvo ainda.
    Leva o nome do tecnico e as opcoes da carreira (dificuldade, sem demissao,
    investidor), que valem pelo save inteiro."""
    with SESSAO.cadeado:
        # o slot so passa a valer quando o clube for escolhido: desistir aqui
        # nao pode fazer a carreira aberta gravar por cima de outro slot
        SESSAO.slot_novo = _slot(corpo)
        # o que foi escolhido vira o padrao da proxima carreira nova (o
        # formulario ja vem marcado assim); Configuracoes nao repete as opcoes
        config.gravar(corpo.get("opcoes") or {})
        G = SESSAO.mundo_novo(corpo.get("nome"), corpo.get("opcoes"))
        ordem = list(eng.DIVISOES_BR) + list(eng.ligas_ext(G))
        clubes = [{"id": cid, "nome": c["nome"], "divisao": c["divisao"],
                   "liga": eng.nome_da_liga(G, c["divisao"]), "reputacao": c["reputacao"],
                   "forca": int(round(eng.forca_elenco(G, c)))}
                  for cid, c in G["clubes"].items() if c["divisao"] in G["ligas"]]
        clubes.sort(key=lambda x: (ordem.index(x["divisao"]), -x["reputacao"]))
        return {"jogo": "escolher_clube", "clubes": clubes}


@rota("GET", "/api/estatisticas")
def ver_estatisticas(corpo):
    with SESSAO.cadeado:
        return {"tela": dto.estatisticas(_alvo(corpo))}


@rota("POST", "/api/estatisticas")
def ver_estatisticas_alvo(corpo):
    with SESSAO.cadeado:
        return {"tela": dto.estatisticas(_alvo(corpo))}


@rota("GET", "/api/escudos")
def ver_escudos(_corpo):
    with SESSAO.cadeado:
        return {"escudos": dto.escudos()}


@rota("POST", "/api/capitao")
def definir_capitao(corpo):
    pid = (corpo or {}).get("id")
    if not isinstance(pid, int):
        raise ErroDeUso("falta o id do jogador")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        ok, recado = eng.definir_capitao(G, pid)
        if not ok:
            raise ErroDeUso(recado)
        return {"recado": recado, "ficha": dto.ficha(pid)}


@rota("POST", "/api/observar")
def observar_jogador(corpo):
    """Poe ou tira um jogador da lista do olheiro."""
    pid = (corpo or {}).get("id")
    if not isinstance(pid, int):
        raise ErroDeUso("falta o id do jogador")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        ok, recado = eng.observar(G, pid, bool(corpo.get("observar", True)))
        if not ok:
            raise ErroDeUso(recado)
        eng.salvar_auto(G, forcar=True)
        return {"recado": recado, "ficha": dto.ficha(pid)}


@rota("POST", "/api/intervalo/preferencia")
def preferencia_intervalo(corpo):
    """Parar ou nao no intervalo dos meus jogos (liga, copa e estadual)."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        G["intervalo_interativo"] = _booleano(corpo, "ligado")
        eng.salvar_auto(G, forcar=True)
        return {"ligado": G["intervalo_interativo"], "tela": dto.escalacao(),
                "recado": ("O jogo para no intervalo para voce mexer." if G["intervalo_interativo"]
                           else "O jogo segue direto, sem parar no intervalo.")}


@rota("POST", "/api/slot/apagar")
def apagar_slot(corpo):
    with SESSAO.cadeado:
        try:
            SESSAO.apagar_slot(_slot(corpo))
        except ValueError as e:
            raise ErroDeUso(str(e))
        return {"slots": _slots()}


@rota("POST", "/api/menu")
def voltar_ao_menu(_corpo):
    """Salva e fecha a carreira aberta: o menu volta a mostrar os slots."""
    with SESSAO.cadeado:
        if SESSAO.G is not None and not getattr(SESSAO, "_pendente_novo", None):
            SESSAO.salvar()
        SESSAO.fechar()
        return {"jogo": "tem_save" if SESSAO.tem_save() else "sem_save", "slots": _slots(),
                "slot": SESSAO.slot, "save": _sobre_o_save()}


@rota("POST", "/api/clube")
def escolher_clube(corpo):
    if corpo.get("encerrar"):
        with SESSAO.cadeado:
            # so quem esta escolhendo clube novo (demitido) pode parar de vez: um
            # pedido fora de hora (aba antiga, clique repetido) acabava com a
            # carreira no meio da temporada e gravava no save
            if (SESSAO.pendencia or {}).get("tipo") != "novo_clube":
                SESSAO.exigir()
                raise ErroDeUso("Nao ha carreira para encerrar agora.")
            SESSAO.encerrar_carreira()
            SESSAO.salvar()
            return {"jogo": "pronto", "pendencia": SESSAO.pendencia,
                    "cabecalho": dto.cabecalho(SESSAO.exigir())}
    cid = corpo.get("id")
    if cid is None:
        raise ErroDeUso("falta o id do clube")
    with SESSAO.cadeado:
        try:
            SESSAO.escolher_clube(cid)
        except ValueError as e:
            raise ErroDeUso(str(e))
        SESSAO.salvar()
        return {"jogo": "pronto", "cabecalho": dto.cabecalho(SESSAO.exigir()),
                "pendencia": SESSAO.pendencia}


@rota("GET", "/api/ajuda")
def ver_ajuda(_corpo):
    """A ajuda do jogo e, com carreira em andamento, a apresentacao do clube."""
    with SESSAO.cadeado:
        G = SESSAO.G
        return {"ajuda": dto.ajuda(),
                "boas_vindas": dto.boas_vindas(G) if G and G.get("clube") else None}


@rota("GET", "/api/resumo")
def ver_resumo(_corpo):
    """O resumo do ano: o ultimo que virou, ou a previa se a temporada acabou
    e a virada ainda espera o clique."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        if eng.temporada_encerrada(G):
            return {"resumo": dto.resumo(eng.apurar_temporada(G), previa=True)}
        r = G.get("ultimo_resumo")
        if not r:
            raise ErroDeUso("Nenhuma temporada encerrada ainda.")
        return {"resumo": dto.resumo(r)}


# --------------------------------------------------------------------- acoes
@rota("POST", "/api/avancar")
def avancar(corpo):
    """Joga a semana. O aviso de time quebrado e decidido na tela, nao aqui.

    Quando o diagnostico esta critico a primeira chamada nao avanca: devolve o
    aviso e espera um segundo pedido com confirmar=true. A regra de deixar o
    usuario ver o estrago antes vem da janela tkinter e se perde se a API
    simplesmente obedecer.
    """
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        # demissao ou fim de carreira travam o jogo: sem isto a semana andava
        # por baixo da janela de escolha e ela voltava a cada avanco
        if SESSAO.pendencia:
            raise ErroDeUso("Resolva a pendencia antes de seguir: %s." % SESSAO.pendencia["titulo"].lower())
        if G["fase"] == "entretemporada" and not corpo.get("confirmar"):
            aviso = _avisos_do_estadual(G)
            if aviso:
                return {"confirmar": aviso}
        d = SESSAO.diagnostico(recarregar=True)
        if (d and d["estado"] == "critico" and G["fase"] != "entretemporada"
                and not corpo.get("confirmar")):
            return {"confirmar": {
                "titulo": "Time quebrado",
                "texto": ("%s\n\nAvancar a semana agora entra em campo com esse time.\n"
                          "Ataque %.1f, defesa %.1f - com o problema ja descontado."
                          % (d["titulo"], d["ataque"], d["defesa"])),
                "destino": "escalacao"}}
        # intervalo interativo: todo jogo meu da semana (liga, copa, estadual)
        # para aos 45', um depois do outro; a semana so anda depois do ultimo
        if corpo.get("intervalo") and eng.intervalo_ligado(G) and not SESSAO.intervalo:
            fila = eng.meus_jogos_ao_vivo(G)
            if fila:
                eng.PARTIDA_PRONTA.clear()
                SESSAO.fila_ao_vivo = fila[1:]
                return {"intervalo": _abrir_intervalo(G, fila[0], corpo)}
        return _avancar_agora(G, corpo)


def _abrir_intervalo(G, jogo, corpo):
    """Joga o primeiro tempo de um jogo meu e para no intervalo."""
    casa, fora, comp = jogo["casa"], jogo["fora"], jogo["comp"]
    lado = 0 if casa == G["clube"] else 1
    gen = eng.partida(G, casa, fora, comp, jogo["neutro"], pausar_lado=lado)
    foto = next(gen)
    SESSAO.intervalo = {"gen": gen, "casa": casa, "fora": fora, "comp": comp, "foto": foto,
                        "corpo": dict(corpo)}
    return dto.intervalo(G, casa, fora, foto, comp, jogo.get("perna"))


def _booleano(corpo, chave):
    """true ou false de verdade: bool("false") e True, e a tela ligava o que pediu para desligar."""
    v = corpo.get(chave)
    if not isinstance(v, bool):
        raise ErroDeUso("o campo %s precisa ser true ou false" % chave)
    return v


# jogos do intervalo que a semana nao usou desde que o processo subiu (ver _avancar_agora)
JOGOS_DESCARTADOS = 0

# ate onde "Ir para o jogo" anda sem jogo do meu clube antes de desistir
ATE_O_JOGO_MAX = 20


@rota("POST", "/api/avancar/ate-o-jogo")
def ate_o_jogo(corpo):
    """Pula as semanas sem jogo do meu clube e para na semana do proximo jogo,
    ANTES de jogar (como no Brasfoot): o jogo e com o botao Jogar. Para antes
    pelos motivos de sempre (janela abriu, lesao, proposta de emprego, fim do
    estadual ou da temporada)."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        if SESSAO.pendencia:
            raise ErroDeUso("Resolva a pendencia antes de seguir: %s." % SESSAO.pendencia["titulo"].lower())
        if G["fase"] not in ("liga", "estadual") or eng.temporada_encerrada(G):
            raise ErroDeUso("Fora da temporada nao ha jogo para ir: use o botao do ano.")
        semanas, motivo, plantao, titulos = 0, "", [], []
        encerrada = False
        while semanas < ATE_O_JOGO_MAX:
            if eng.jogos_da_semana(G, G["clube"]):
                break
            antes = avanco.foto(G)
            if G.get("caos"):
                G["caos"]["plantao"] = []
            fora = SESSAO.avancar()
            semanas += 1
            titulos += dto.titulos_novos(G, antes)
            if eng.modo_caos(G):
                plantao += list((G.get("caos") or {}).get("plantao") or [])
            encerrada = fora["encerrada"]
            motivo = avanco.motivo_de_parar(G, antes, None, encerrada, SESSAO.pendencia)
            if motivo or G["fase"] not in ("liga", "estadual"):
                break
        if semanas:
            eng.salvar_auto(G, forcar=True)
        jogo = dto.jogo_da_semana(G) if G["fase"] in ("liga", "estadual") else None
        if motivo:
            recado = "Parou depois de %s: %s." % (eng.plural(semanas, "semana"), motivo)
            if jogo:
                recado += " O jogo e nesta semana: %s." % jogo["competicao"]
        elif jogo:
            recado = ("%s sem jogo do seu time. " % eng.plural(semanas, "semana") if semanas else "") + (
                "Agora e jogo: %s%s." % (jogo["competicao"],
                                         " contra o %s" % jogo["adversario"] if jogo["adversario"] else ""))
        else:
            recado = "Andou %s sem achar jogo do seu time." % eng.plural(semanas, "semana")
        return {"semanas": semanas, "parou": motivo, "recado": recado, "encerrada": encerrada,
                "painel": dto.painel(), "cabecalho": dto.cabecalho(G),
                "pendencia": SESSAO.pendencia, "plantao": plantao, "titulos": titulos,
                "ondas_caos": dto.ondas_caos(G)}


@rota("POST", "/api/partida/segundo-tempo")
def segundo_tempo(corpo):
    """As decisoes do intervalo: termina o meu jogo e joga o resto da semana."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        if not SESSAO.intervalo:
            raise ErroDeUso("Nao ha jogo parado no intervalo.")
        trocas = []
        for par in corpo.get("trocas") or []:
            try:
                trocas.append([int(par[0]), int(par[1])])
            except (TypeError, ValueError, IndexError):
                raise ErroDeUso("troca invalida")
        r = _terminar_intervalo(G, {"tatica": corpo.get("tatica"), "trocas": trocas})
        # outro jogo meu na semana: o placar final deste e o intervalo do proximo
        if SESSAO.fila_ao_vivo and eng.intervalo_ligado(G):
            proximo = SESSAO.fila_ao_vivo.pop(0)
            return {"partida": dto.partida(eng.registro_partida(G, r), G, r.get("chances")),
                    "intervalo": _abrir_intervalo(G, proximo, SESSAO.ultimo_corpo_intervalo or {})}
        return _avancar_agora(G, SESSAO.ultimo_corpo_intervalo or {})


def _terminar_intervalo(G, decisao):
    """Segundo tempo do jogo parado; o resultado espera a vez dele na semana."""
    it = SESSAO.intervalo
    SESSAO.intervalo = None
    SESSAO.ultimo_corpo_intervalo = it.get("corpo")
    try:
        it["gen"].send(decisao)
        raise RuntimeError("a partida nao terminou depois do intervalo")
    except StopIteration as fim:
        r = fim.value
    # a semana ainda nao rodou: o jogo pronto espera a vez dele (semana_abs + 1)
    eng.PARTIDA_PRONTA[(it["casa"], it["fora"], it.get("comp", "liga"), eng.semana_absoluta(G) + 1)] = r
    return r


def _avancar_agora(G, corpo):
    with SESSAO.cadeado:
        if SESSAO.intervalo:
            # a tela fechou sem decidir: o jogo segue do jeito que estava
            _terminar_intervalo(G, {})
        # o que sobrou da fila e simulado pela semana, sem parar
        SESSAO.fila_ao_vivo = []
        antes = avanco.foto(G)
        virada = eng.temporada_encerrada(G)
        # o boletim e so desta semana: semana sem sorteio (estadual, pre-temporada)
        # devolvia o plantao da anterior e o alerta se repetia (bug de 2026-09-29)
        if G.get("caos"):
            G["caos"]["plantao"] = []
        fora = SESSAO.avancar()
        # jogo pronto que a semana nao usou nao vale para a proxima. Sobrar algum
        # quer dizer que o intervalo previu um jogo que a semana nao jogou (o
        # tecnico viu um placar e a semana simulou outro): nao deve acontecer -
        # test_intervalo_todos joga uma temporada inteira conferindo -, mas se
        # acontecer fica registrado em vez de sumir calado
        if eng.PARTIDA_PRONTA:
            global JOGOS_DESCARTADOS
            JOGOS_DESCARTADOS += len(eng.PARTIDA_PRONTA)
            eng.noticia(G, "Um jogo parado no intervalo nao bateu com o calendario da semana "
                           "e foi simulado de novo.")
        eng.PARTIDA_PRONTA.clear()
        # a cada 2 avancos (E3); a virada do ano, a demissao e a carreira encerrada gravam na hora
        SESSAO.gravar_apos_avanco(G, forcar=bool(virada or SESSAO.pendencia or fora.get("encerrada")))
        # a virada acabou de acontecer: o resumo vem junto, para a tela abrir
        # antes de qualquer outra coisa (inclusive da escolha de clube novo)
        if virada and G.get("ultimo_resumo"):
            fora["resumo"] = dto.resumo(G["ultimo_resumo"])
        # o relato e o motivo de parar servem o avanco em ritmos (jogo, mes,
        # janela, temporada): o navegador roda o laco semana a semana e para
        # quando o servidor disser por que
        fora["semana"], fora["jogou"] = avanco.relato(G, antes)
        # as partidas desta semana, ja no formato do cartao: o fim do Simular
        # mostra o resumo sem pedir nada de novo
        resultados = eng.resultados_da_semana(G) if fora["jogou"] else []
        n = len(resultados)
        regs = eng.historico_do_clube(G)[-n:] if n else []
        # as chances da 2D vivem so nos resultados da semana em memoria (o save as tira): mesma ordem do historico
        fora["partidas"] = [dto.partida(reg, G, resultados[i].get("chances") if i < n else None)
                            for i, reg in enumerate(regs)]
        fora["parar"] = avanco.motivo_de_parar(G, antes, corpo.get("paradas"),
                                              fora["encerrada"], SESSAO.pendencia)
        # a tela fecha o Simular e avisa: nao da para seguir janela adentro
        fora["janela_abriu"] = fora["parar"] == avanco.MOTIVO_JANELA
        fora["opcoes"] = avanco.opcoes(G)
        # no meio do laco o Painel inteiro a cada semana e desperdicio: so no fim
        if not corpo.get("leve"):
            fora["painel"] = dto.painel()
        fora["cabecalho"] = dto.cabecalho(G)
        fora["pendencia"] = SESSAO.pendencia
        # modo caos: os plantoes desta semana e ondas ativas, para a tela abrir o boletim
        fora["plantao"] = list((G.get("caos") or {}).get("plantao") or []) if eng.modo_caos(G) else []
        # titulos do meu clube conquistados nesta semana: o front abre a taca
        fora["titulos"] = dto.titulos_novos(G, antes)
        fora["ondas_caos"] = dto.ondas_caos(G)
        return fora


def _avisos_do_estadual(G):
    """O que o tkinter perguntava antes de abrir o ano: comecar e decisao."""
    c = G["clubes"][G["clube"]]
    avisos = []
    vencidos = [G["jogadores"][p]["nome"] for p in c["elenco"]
                if G["jogadores"][p]["contrato"] <= 0 and not G["jogadores"][p].get("dono")]
    if vencidos:
        avisos.append("Saem de graca agora, por fim de contrato:\n  %s" % ", ".join(vencidos))
    if len(c["elenco"]) < 18:
        avisos.append("Elenco com %d jogadores: pouco para a temporada inteira." % len(c["elenco"]))
    prontos = [j["nome"] for j in eng.elenco_base(G, c) if eng.pronto_para_subir(G, c, j)]
    if prontos:
        avisos.append("%s para subir da base: %s" % ("Pronto" if len(prontos) == 1 else "Prontos",
                                                     ", ".join(prontos)))
    if not avisos:
        return None
    return {"titulo": "Comecar o estadual %d" % G["temporada"],
            "texto": "%s\n\nComecar assim mesmo?" % "\n\n".join(avisos),
            "destino": "elenco"}


@rota("GET", "/api/avanco/opcoes")
def opcoes_de_avanco(_corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        return {"opcoes": avanco.opcoes(G), "paradas": avanco.PARADAS_PADRAO,
                "cabecalho": dto.cabecalho(G)}


@rota("POST", "/api/escalacao/auto")
def escalacao_auto(corpo):
    ligada = _booleano(corpo, "ligada")
    with SESSAO.cadeado:
        mudou = SESSAO.definir_auto(ligada)
        if mudou:
            SESSAO.esquecer_desfazer()
            if ligada:
                G = SESSAO.exigir()
                _esquecer_vagas_manuais(G["clubes"][G["clube"]])
            eng.salvar_auto(SESSAO.exigir(), forcar=True)
        # a alavanca mora no Painel e na Escalacao: devolve a tela de quem pediu
        if corpo.get("tela") == "escalacao":
            return {"mudou": mudou, "tela": dto.escalacao()}
        return {"mudou": mudou, "painel": dto.painel()}


@rota("POST", "/api/salvar")
def salvar(_corpo):
    with SESSAO.cadeado:
        try:
            SESSAO.salvar()
        except OSError as e:
            # disco cheio, pasta sem permissao, arquivo preso por outro programa
            raise ErroDeUso("Nao deu para gravar o save: %s." % e)
        eng.FALHA_AO_SALVAR = None
        return {"ok": True}


# ---------------------------------------------------------------- outras telas
@rota("GET", "/api/elenco")
def ver_elenco(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.elenco()}


@rota("GET", "/api/base")
def ver_base(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.base()}


def _alvo(corpo):
    """Qual tabela/competicao: texto como "liga:A" ou "ext:ENG", ou nenhum."""
    alvo = (corpo or {}).get("alvo")
    if alvo is not None and not isinstance(alvo, str):
        raise ErroDeUso("alvo invalido")
    return alvo


@rota("GET", "/api/tabela")
def ver_tabela(corpo):
    with SESSAO.cadeado:
        return {"tela": dto.tabela(_alvo(corpo))}


@rota("POST", "/api/tabela")
def ver_tabela_alvo(corpo):
    with SESSAO.cadeado:
        return {"tela": dto.tabela(_alvo(corpo))}


@rota("GET", "/api/copas")
def ver_copas(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.copas()}


@rota("GET", "/api/competicoes")
def ver_competicoes(_corpo):
    with SESSAO.cadeado:
        return {"tela": competicoes.tela()}


@rota("POST", "/api/competicoes")
def ver_competicao(corpo):
    with SESSAO.cadeado:
        return {"tela": competicoes.tela(_alvo(corpo))}


@rota("GET", "/api/financas")
def ver_financas(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.financas()}


@rota("POST", "/api/credito")
def mexer_credito(corpo):
    """Toma ({"acao": "tomar", "valor", "meses"}) ou quita ({"acao": "quitar"})."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        acao = corpo.get("acao")
        if acao == "tomar":
            try:
                (valor, valor_arredondado), (meses, meses_arredondado) = (
                    numeros.arredondar(corpo.get("valor")), numeros.arredondar(corpo.get("meses")))
            except (TypeError, ValueError, OverflowError):
                raise ErroDeUso("valor e meses do credito sao numeros")
            ok, recado = eng.tomar_credito(G, valor, meses)
            if ok:
                arredondados = ([("R$ %s" % dto.milhar(valor))] if valor_arredondado else []) + (
                    ["%d meses" % meses] if meses_arredondado else [])
                recado = _com_aviso(bool(arredondados), "Arredondado para " + " e ".join(arredondados), recado)
        elif acao == "quitar":
            ok, recado = eng.quitar_credito(G)
        else:
            raise ErroDeUso("acao do credito: tomar ou quitar")
        if not ok:
            raise ErroDeUso(recado)
        SESSAO.salvar()
        return {"recado": recado, "tela": dto.financas()}


@rota("GET", "/api/infra")
def ver_infra(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.infra()}


@rota("GET", "/api/clube/ficha")
def ver_clube(corpo):
    cid = (corpo or {}).get("id")
    if cid is not None and not isinstance(cid, int):
        raise ErroDeUso("id invalido")
    with SESSAO.cadeado:
        try:
            return {"tela": dto.clube(cid)}
        except KeyError as e:
            raise ErroDeUso(str(e))


@rota("POST", "/api/clube/ficha")
def ver_clube_post(corpo):
    return ver_clube(corpo)


@rota("GET", "/api/carreira")
def ver_carreira(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.carreira()}


@rota("POST", "/api/carreira/demitir")
def pedir_demissao(_corpo):
    """Sai do clube por vontade propria. Vira pendencia com os clubes que
    querem o treinador; o jogo nao anda ate ele escolher."""
    with SESSAO.cadeado:
        try:
            SESSAO.pedir_demissao()
        except ValueError as e:
            raise ErroDeUso(str(e))
        SESSAO.salvar()
        return {"pendencia": SESSAO.pendencia, "cabecalho": dto.cabecalho(SESSAO.exigir())}


@rota("POST", "/api/carreira/proposta")
def responder_proposta(corpo):
    """Aceita ou recusa um clube que quer o treinador."""
    cid = corpo.get("id")
    if not isinstance(cid, int):
        raise ErroDeUso("falta o id do clube")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        if corpo.get("aceitar"):
            ok, recado = eng.aceitar_proposta_emprego(G, cid)
            if ok:
                SESSAO.invalidar()
                SESSAO.esquecer_desfazer()
                SESSAO.mesas = {}
        else:
            ok, recado = eng.recusar_proposta_emprego(G, cid)
        if not ok:
            raise ErroDeUso(recado)
        SESSAO.salvar()
        return {"recado": recado, "painel": dto.painel()}


@rota("GET", "/api/noticias")
def ver_noticias(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.noticias()}


@rota("POST", "/api/aposentados")
def buscar_aposentados(corpo):
    """Busca de jogador que ja se aposentou (a lista do Mercado so tem quem joga)."""
    with SESSAO.cadeado:
        return {"aposentados": dto.buscar_aposentados(corpo.get("q", ""))}


@rota("GET", "/api/calendario")
def ver_calendario(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.calendario()}


@rota("POST", "/api/ficha")
def ver_ficha(corpo):
    try:
        pid = int(corpo["id"])
    except (KeyError, TypeError, ValueError):
        raise ErroDeUso("falta o id do jogador")
    with SESSAO.cadeado:
        try:
            return {"ficha": dto.ficha(pid)}
        except KeyError as e:
            raise ErroDeUso(str(e))


# ------------------------------------------------------------ acoes do elenco
def _ids(corpo, campo="ids"):
    ids = corpo.get(campo) or []
    if not isinstance(ids, list) or not ids:
        raise ErroDeUso("selecione pelo menos um jogador")
    try:
        return [int(i) for i in ids]
    except (TypeError, ValueError):
        raise ErroDeUso("id de jogador invalido")


def _exigir_posse(G, ids, pertence, recado):
    """Guard de posse: ou todos os marcados sao do meu clube do jeito que a
    acao pede, ou nada acontece. Antes a API confiava no id que chegava e dava
    para rescindir jogador de rival descontando a multa do caixa dele."""
    js = []
    for pid in ids:
        j = G["jogadores"].get(pid)
        if j is None:
            raise ErroDeUso("jogador %d nao existe" % pid)
        js.append(j)
    fora = [j["nome"] for j in js if not pertence(j)]
    if fora:
        raise ErroDeUso(recado % ", ".join(fora))
    return js


def _meus(G, ids):
    """Só o que é meu de verdade. Quem está emprestado aqui tem passe alheio,
    e o motor recusaria a operação de qualquer jeito - melhor dizer antes."""
    js = _exigir_posse(G, ids, lambda j: j["clube"] == G["clube"],
                       "%s nao e do seu elenco.")
    jogs = [j for j in js if not j.get("dono")]
    alheios = [j for j in js if j.get("dono")]
    return jogs, alheios


def _da_minha_base(G, ids):
    base = set(G["clubes"][G["clube"]].get("base_elenco", []))
    return _exigir_posse(G, ids, lambda j: j["id"] in base, "%s nao esta na sua base.")


@rota("POST", "/api/elenco/tirar-vitrine")
def tirar_vitrine(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        proprios, alheios = _meus(G, _ids(corpo))
        if not proprios:
            raise ErroDeUso("%s esta emprestado aqui: o passe nao e seu."
                            % ", ".join(j["nome"] for j in alheios))
        recados = [eng.tirar_da_vitrine(G, j["id"])[1] for j in proprios]
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(r for r in recados if r), "tela": dto.elenco()}


@rota("POST", "/api/elenco/rescindir")
def rescindir(corpo):
    """Dispensar custa multa. A conta vem antes da decisao, nunca depois."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        proprios, alheios = _meus(G, _ids(corpo))
        if not proprios:
            raise ErroDeUso("%s esta emprestado aqui: o passe nao e seu."
                            % ", ".join(j["nome"] for j in alheios))
        if not corpo.get("confirmar"):
            multa = sum(eng.multa_rescisao(G, j) for j in proprios)
            folha = sum(j["salario"] for j in proprios)
            return {"confirmar": {
                "titulo": "Rescindir contrato",
                "texto": ("Dispensar %s\n\ncusta %s de multa e alivia %s por mes."
                          % (", ".join(j["nome"] for j in proprios),
                             eng.din(multa), eng.din(folha))),
                "perigo": True}}
        recados = [eng.rescindir_contrato(G, j["id"])[1] for j in proprios]
        eng.salvar_auto(G, forcar=True)
        SESSAO.invalidar()
        return {"recado": " ".join(r for r in recados if r), "tela": dto.elenco()}


@rota("POST", "/api/elenco/opcao")
def exercer_opcao(corpo):
    """Compra em definitivo quem esta emprestado aqui com opcao combinada."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        ids = _ids(corpo)
        com = []
        for pid in ids:
            j = G["jogadores"].get(pid)
            if j is None:
                raise ErroDeUso("jogador %d nao existe" % pid)
            preco = eng.opcao_disponivel(G, j, G["clube"])
            if preco > 0:
                com.append((j, preco))
        if not com:
            raise ErroDeUso("Nenhum dos marcados tem opcao de compra combinada.")
        if not corpo.get("confirmar"):
            total = sum(p for _, p in com)
            detalhe = "\n".join("  %s por %s" % (j["nome"], eng.din(p)) for j, p in com)
            return {"confirmar": {
                "titulo": "Opcao de compra",
                "texto": ("Comprar em definitivo:\n%s\n\nTotal: %s\nCaixa: %s"
                          % (detalhe, eng.din(total),
                             eng.din(G["clubes"][G["clube"]]["dinheiro"])))}}
        recados = [eng.exercer_opcao(G, j["id"], G["clube"]) for j, _ in com]
        eng.salvar_auto(G, forcar=True)
        SESSAO.invalidar()
        return {"recado": " ".join(str(r) for r in recados if r), "tela": dto.elenco()}


@rota("POST", "/api/elenco/chamar")
def chamar_de_volta(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        if not eng.mercado_aberto(G):
            raise ErroDeUso("Emprestimo so se interrompe com a janela aberta.")
        js = _exigir_posse(G, _ids(corpo), lambda j: j.get("dono") == G["clube"],
                           "%s nao esta emprestado pelo seu clube.")
        if not corpo.get("confirmar"):
            folha = sum(j["salario"] * (j["emp_pct"] / 100.0) for j in js)
            return {"confirmar": {
                "titulo": "Chamar de volta",
                "texto": ("Interromper o emprestimo de %s?\n\n"
                          "A folha deles volta inteira pra voce: %s por mes a mais."
                          % (", ".join(j["nome"] for j in js), eng.din(folha)))}}
        for j in js:
            eng.devolver_emprestimo(G, j["id"])
        eng.salvar_auto(G, forcar=True)
        SESSAO.invalidar()
        return {"recado": "%s de volta ao elenco." % eng.plural(len(js), "jogador", "jogadores"),
                "tela": dto.elenco()}


# -------------------------------------------------------------- acoes da base
@rota("POST", "/api/base/subir")
def subir_da_base(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        js = _da_minha_base(G, _ids(corpo))
        if not corpo.get("confirmar"):
            nomes = "\n".join("  %s, %s, %d anos, overall %d (teto %s)"
                              % (j["nome"], j["pos"], j["idade"], j["ovr"], eng.scout(G, j))
                              for j in js)
            return {"confirmar": {
                "titulo": "Subir ao profissional",
                "texto": ("Subir ao elenco profissional:\n%s\n\n"
                          "Eles passam a receber salario cheio e podem jogar." % nomes)}}
        recados = []
        for j in js:
            feito, recado = eng.promover_da_base(G, j["id"])
            recados.append(recado)
            if not feito:
                break  # elenco cheio: parar e contar, em vez de tentar o resto
        eng.salvar_auto(G, forcar=True)
        SESSAO.invalidar()
        return {"recado": " ".join(r for r in recados if r), "tela": dto.base()}


@rota("POST", "/api/base/liberar")
def liberar_da_base(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        js = _da_minha_base(G, _ids(corpo))
        if not corpo.get("confirmar"):
            return {"confirmar": {
                "titulo": "Liberar da base",
                "texto": ("Liberar de vez:\n\n%s\n\nNao tem multa, e nao tem volta."
                          % ", ".join(j["nome"] for j in js)),
                "perigo": True}}
        recados = [eng.dispensar_da_base(G, j["id"])[1] for j in js]
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(r for r in recados if r), "tela": dto.base()}


@rota("POST", "/api/base/peneira")
def mudar_peneira(corpo):
    """Liga a peneira numa regiao (e posicao, se quiser) ou desliga."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if corpo.get("desligar"):
            ok, recado = eng.desligar_peneira(G, c)
        else:
            ok, recado = eng.ligar_peneira(G, c, corpo.get("regiao"), corpo.get("foco") or None)
        if not ok:
            raise ErroDeUso(recado)
        eng.salvar_auto(G, forcar=True)
        return {"recado": recado, "tela": dto.base()}


@rota("POST", "/api/base/candidato")
def responder_candidato(corpo):
    """Aceita (entra na base, se houver vaga) ou dispensa um garoto da peneira."""
    cid = corpo.get("cid")
    if not isinstance(cid, int):
        raise ErroDeUso("falta o candidato")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        acao = eng.aceitar_candidato if corpo.get("aceitar") else eng.recusar_candidato
        ok, recado = acao(G, c, cid)
        if not ok:
            raise ErroDeUso(recado)
        eng.salvar_auto(G, forcar=True)
        SESSAO.invalidar()
        return {"recado": recado, "tela": dto.base()}


# ------------------------------------------------------ acao da infraestrutura
@rota("POST", "/api/infra/investir")
def investir(corpo):
    """Sobe um nivel. O preco e calculado aqui pelo nivel atual, e nao aceito
    do cliente: senao daria para comprar nivel 10 pelo preco do 1."""
    chave = corpo.get("id")
    if chave not in [k for k, _, _ in dto.ITENS_INFRA]:
        raise ErroDeUso("area invalida")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if c[chave] >= 10:
            raise ErroDeUso("essa area ja esta no nivel maximo")
        custo = dto.custo_infra(c[chave])
        if custo > c["dinheiro"]:
            raise ErroDeUso("Caixa insuficiente: faltam %s."
                            % eng.din(custo - c["dinheiro"]))
        if not corpo.get("confirmar"):
            return {"confirmar": {
                "titulo": "Investir na estrutura",
                "texto": ("Subir %s para o nivel %d custa %s.\n\nCaixa depois: %s."
                          % (chave.upper(), c[chave] + 1, eng.din(custo),
                             eng.din(c["dinheiro"] - custo)))}}
        eng.lancar(G, c, -custo, "infra")
        c[chave] += 1
        eng.salvar_auto(G, forcar=True)
        return {"recado": "%s agora esta no nivel %d." % (chave.upper(), c[chave]),
                "tela": dto.infra()}


# ------------------------------------------------------------------ escalacao
@rota("GET", "/api/escalacao")
def ver_escalacao(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.escalacao()}


def _esquecer_vagas_manuais(c):
    """As vagas que o usuario fixou trocando dois titulares de lugar valem para
    aquele XI naquela formacao. Remontar o time ou mudar a formacao apaga."""
    c.pop("vagas_manuais", None)


def _remontar(G, c):
    """O melhor XI para o esquema atual. Mesmo caminho do botao da janela."""
    c["escalacao"] = eng.auto_escalar(G, c)
    _esquecer_vagas_manuais(c)
    c["esc_stamp"] = ""
    SESSAO.invalidar()
    eng.salvar_auto(G, forcar=True)


def _vagas_por_id(G):
    d = SESSAO.diagnostico(recarregar=True)
    return dict(d["vagas"])


@rota("POST", "/api/escalacao/esquema")
def mudar_esquema(corpo):
    """Formacao (pronta ou personalizada) e mentalidade.

    Mentalidade so mexe nos multiplicadores: o XI fica. Formacao no Manual
    mantem os mesmos 11 e so reorganiza as vagas - o time e do usuario; no
    Automatico a maquina remonta. Nos dois casos da para desfazer.
    """
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]

        if "tatica" in corpo and not ("formacao" in corpo or "contagem" in corpo):
            if corpo["tatica"] not in eng.TATICAS:
                raise ErroDeUso("tatica desconhecida")
            c["tatica"] = corpo["tatica"]
            c["esc_stamp"] = ""
            SESSAO.invalidar()
            eng.salvar_auto(G, forcar=True)
            return {"recado": "Mentalidade: %s. Escalacao mantida." % c["tatica"],
                    "tela": dto.escalacao()}

        custom = None
        if "contagem" in corpo:
            cont = _contagem(corpo)
            ok, motivo = eng.contagem_valida(cont)
            if not ok:
                raise ErroDeUso(motivo)
            formacao = eng.formacao_pronta(cont)
            if formacao is None:
                formacao, custom = eng.FORMACAO_PERSONALIZADA, eng.normalizar_contagem(cont)
        else:
            formacao = corpo.get("formacao")
            if formacao == eng.FORMACAO_PERSONALIZADA:
                if not eng.contagem_valida(c.get("formacao_custom") or {})[0]:
                    raise ErroDeUso("Ainda nao ha formacao personalizada. Use Editar formacao.")
            elif formacao not in eng.FORMACOES:
                raise ErroDeUso("formacao desconhecida")
        if "tatica" in corpo:
            if corpo["tatica"] not in eng.TATICAS:
                raise ErroDeUso("tatica desconhecida")
            c["tatica"] = corpo["tatica"]

        antes = _vagas_por_id(G)
        SESSAO.desfazer_esquema = {
            "formacao": c["formacao"], "formacao_custom": c.get("formacao_custom"),
            "escalacao": list(SESSAO.diagnostico()["escalacao"]),
            "vagas_manuais": c.get("vagas_manuais"),
        }
        c["formacao"] = formacao
        _esquecer_vagas_manuais(c)
        if custom is not None:
            c["formacao_custom"] = custom   # um slot so: o Aplicar sobrescreve
        c["esc_stamp"] = ""
        auto = eng.escalacao_automatica(G, c)
        if auto:
            c["escalacao"] = eng.auto_escalar(G, c)
        else:
            c["escalacao"] = list(SESSAO.desfazer_esquema["escalacao"])
        SESSAO.invalidar()
        depois = _vagas_por_id(G)
        SESSAO.nova_vaga = [p for p, v in depois.items() if p in antes and antes[p] != v]
        eng.salvar_auto(G, forcar=True)

        rotulo = eng.rotulo_formacao(c)
        if auto:
            recado = "Time remontado para %s." % rotulo
        else:
            recado = "Formacao %s aplicada. Mesmos 11, vagas reorganizadas." % rotulo
        return {"recado": recado, "desfazer": True, "tela": dto.escalacao()}


def _contagem(corpo):
    cont = corpo.get("contagem") or {}
    if not isinstance(cont, dict):
        raise ErroDeUso("contagem invalida")
    return cont


@rota("POST", "/api/escalacao/previa")
def previa_esquema(corpo):
    with SESSAO.cadeado:
        return {"previa": dto.previa_esquema(_contagem(corpo))}


@rota("POST", "/api/escalacao/desfazer")
def desfazer_esquema(_corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        foto = SESSAO.desfazer_esquema
        if foto is None:
            raise ErroDeUso("Nada para desfazer.")
        c["formacao"] = foto["formacao"]
        if foto["formacao_custom"] is None:
            c.pop("formacao_custom", None)
        else:
            c["formacao_custom"] = foto["formacao_custom"]
        c["escalacao"] = foto["escalacao"]
        if foto.get("vagas_manuais"):
            c["vagas_manuais"] = foto["vagas_manuais"]
        else:
            _esquecer_vagas_manuais(c)
        c["esc_stamp"] = ""
        SESSAO.invalidar()
        SESSAO.esquecer_desfazer()
        eng.salvar_auto(G, forcar=True)
        return {"recado": "Voltou para %s." % eng.rotulo_formacao(c), "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/montar")
def montar_melhor(_corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        SESSAO.esquecer_desfazer()
        _remontar(G, G["clubes"][G["clube"]])
        return {"recado": "Melhor time disponivel montado.", "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/capitao")
def capitao_na_escalacao(corpo):
    """A bracadeira escolhida direto na Escalacao."""
    pid = (corpo or {}).get("id")
    if not isinstance(pid, int):
        raise ErroDeUso("falta o id do jogador")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        ok, recado = eng.definir_capitao(G, pid)
        if not ok:
            raise ErroDeUso(recado)
        return {"recado": recado, "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/trocar")
def trocar_titular(corpo):
    """Um sai, outro entra. Mexer no time e assumir o comando: a alavanca cede.

    A alternativa seria a maquina desfazer a troca na semana seguinte sem
    avisar - exatamente a reclamacao que a alavanca veio resolver.
    """
    try:
        sai, entra = int(corpo.get("titular")), int(corpo.get("reserva"))
    except (TypeError, ValueError):
        raise ErroDeUso("marque um titular e um reserva")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        esc, _ = eng.escalacao_valida(G, c)
        if sai not in esc:
            raise ErroDeUso("esse jogador nao esta entre os titulares")
        if entra not in c["elenco"] or entra in esc:
            raise ErroDeUso("esse jogador nao esta no banco")
        if not eng.disponivel(G, entra):
            raise ErroDeUso("%s nao tem condicao de jogar." % G["jogadores"][entra]["nome"])
        SESSAO.esquecer_desfazer()
        desligou = eng.escalacao_automatica(G, c)
        if desligou:
            eng.definir_escalacao_automatica(G, False)
        nova = esc[:]
        nova[nova.index(sai)] = entra
        c["escalacao"] = nova
        # quem entra herda a vaga fixada de quem saiu
        if c.get("vagas_manuais"):
            c["vagas_manuais"] = [[entra if int(p) == sai else p, v] for p, v in c["vagas_manuais"]]
        c["esc_stamp"] = ""
        SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        recado = "Sai %s, entra %s." % (G["jogadores"][sai]["nome"], G["jogadores"][entra]["nome"])
        if desligou:
            recado += " Voce mexeu no time: a escalacao automatica foi desligada."
        return {"recado": recado, "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/inverter")
def inverter_titulares(corpo):
    """Dois titulares trocam de lugar.

    Na mesma vaga (os dois zagueiros, os dois laterais) a troca e de lado no
    campo: a ordem do XI decide quem fica em cima, e so ela muda. Em vagas
    diferentes quem decide a vaga de cada titular e o motor
    (eng.atribuir_vagas, atribuicao otima): enquanto ele nao aceitar vagas
    fixadas pelo usuario (dto.motor_fixa_vagas), a troca e recusada com o
    motivo, em vez de gravar algo que o jogo desfaria calado.
    """
    try:
        a, b = int(corpo.get("a")), int(corpo.get("b"))
    except (TypeError, ValueError):
        raise ErroDeUso("marque dois titulares")
    if a == b:
        raise ErroDeUso("marque dois titulares diferentes")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        jogs = G["jogadores"]
        esc, _ = eng.escalacao_valida(G, c)
        if a not in esc or b not in esc:
            raise ErroDeUso("os dois precisam estar entre os titulares")
        vagas = _vagas_por_id(G)
        va, vb = vagas.get(a), vagas.get(b)
        mesma = va == vb
        if not mesma and not dto.motor_fixa_vagas():
            raise ErroDeUso(dto.MOTIVO_SEM_VAGA_FIXA)
        SESSAO.esquecer_desfazer()
        desligou = eng.escalacao_automatica(G, c)
        if desligou:
            eng.definir_escalacao_automatica(G, False)
        nova = esc[:]
        i, j = nova.index(a), nova.index(b)
        nova[i], nova[j] = b, a
        c["escalacao"] = nova
        if not mesma:
            # fixa o XI inteiro como esta na tela, com os dois trocados: senao
            # a atribuicao otima reorganizaria os outros nove por conta propria
            fixas = dict(vagas)
            fixas[a], fixas[b] = vb, va
            c["vagas_manuais"] = [[p, v] for p, v in fixas.items()]
        c["esc_stamp"] = ""
        SESSAO.invalidar()
        SESSAO.nova_vaga = [a, b]
        eng.salvar_auto(G, forcar=True)
        if mesma:
            recado = "%s e %s trocaram de lado (%s)." % (jogs[a]["nome"], jogs[b]["nome"], va)
        else:
            recado = "%s vai para %s e %s para %s." % (jogs[a]["nome"], vb, jogs[b]["nome"], va)
        if desligou:
            recado += " Voce mexeu no time: a escalacao automatica foi desligada."
        return {"recado": recado, "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/plano")
def mudar_plano(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if corpo.get("padrao"):
            c["plano"] = dict(eng.PLANO_PADRAO)
            c["esc_stamp"] = ""
            feito, recado = True, "Plano de jogo neutro."
        else:
            feito, recado = eng.definir_plano(G, c, corpo.get("eixo"), corpo.get("valor"))
        if not feito:
            raise ErroDeUso(recado)
        SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        return {"recado": recado, "tela": dto.escalacao()}


@rota("POST", "/api/escalacao/condicional")
def mudar_condicional(corpo):
    """Instrucao pre-jogo: se perdendo/vencendo a partir de 46' ou 71', mentalidade."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        minuto = corpo.get("minuto")
        if minuto is not None and not isinstance(minuto, int):
            raise ErroDeUso("Minuto invalido.")
        feito, recado = eng.definir_condicional(G, c, corpo.get("condicao"), minuto, corpo.get("tatica"))
        if not feito:
            raise ErroDeUso(recado)
        eng.salvar_auto(G, forcar=True)
        return {"recado": recado, "tela": dto.escalacao()}


# ---------------------------------------------------------------------- treino
@rota("GET", "/api/treino")
def ver_treino(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.treino()}


@rota("POST", "/api/treino/regime")
def escolher_regime(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        feito, recado = eng.definir_regime(G, G["clubes"][G["clube"]], corpo.get("nome"))
        if not feito:
            raise ErroDeUso(recado)
        eng.salvar_auto(G, forcar=True)
        return {"recado": recado, "tela": dto.treino()}


@rota("POST", "/api/treino/foco")
def alternar_foco(corpo):
    """Liga ou desliga o treino individual de cada marcado.

    Serve a tela de Treino e a de Base: devolve a tela de quem pediu. Para no
    primeiro que o motor recusar (CT sem vaga) e conta o porque, em vez de
    seguir tentando o resto e esconder o motivo no meio.
    """
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        ids = [j["id"] for j in _exigir_posse(G, _ids(corpo), lambda j: j["clube"] == c["id"],
                                              "%s nao e do seu clube.")]
        recados = []
        recusa = None
        for pid in ids:
            feito, recado = eng.alternar_foco(G, c, pid)
            if not feito:
                recusa = recado
                break
            recados.append(recado)
        if recusa and not recados:
            raise ErroDeUso(recusa)
        eng.salvar_auto(G, forcar=True)
        tela = dto.base() if corpo.get("tela") == "base" else dto.treino()
        return {"recado": " ".join(recados + ([recusa] if recusa else [])), "tela": tela}


@rota("POST", "/api/treino/limpar")
def limpar_foco(_corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        G["clubes"][G["clube"]]["treino_foco"] = []
        eng.salvar_auto(G, forcar=True)
        return {"recado": "Treino individual esvaziado.", "tela": dto.treino()}


# --------------------------------------------------------------------- estadio
@rota("GET", "/api/estadio")
def ver_estadio(_corpo):
    with SESSAO.cadeado:
        return {"tela": dto.estadio()}


def _inteiro(corpo, campo, nome):
    """(valor, arredondou): 50,9 vira 51 (meio para cima) e a rota avisa na resposta."""
    try:
        return numeros.arredondar(corpo.get(campo))
    except (TypeError, ValueError, OverflowError):   # None, "abc", NaN, Infinity, 1e999
        raise ErroDeUso("%s precisa ser um numero" % nome)


def _com_aviso(arredondou, aviso, recado):
    """O aviso de arredondamento vai na frente do recado (a tela ja mostra o recado)."""
    return "%s. %s" % (aviso, recado) if arredondou else recado


@rota("POST", "/api/estadio/preco")
def mudar_preco(corpo):
    preco, arredondou = _inteiro(corpo, "preco", "o preco")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        c["preco"] = int(eng.clamp(preco, dto.PRECO_MIN, dto.PRECO_MAX))
        eng.salvar_auto(G, forcar=True)
        recado = "Ingresso a R$ %d. Caro afasta publico, barato enche o estadio." % c["preco"]
        # so avisa quando o preco arredondado e o que valeu (a faixa do motor pode prende-lo)
        return {"recado": _com_aviso(arredondou and preco == c["preco"], "Arredondado para R$ %d" % preco, recado),
                "tela": dto.estadio()}


@rota("POST", "/api/financas/mensalidade")
def mudar_mensalidade(corpo):
    """O valor e preso na faixa da divisao pelo motor; o recado diz o que valeu."""
    valor, arredondou = _inteiro(corpo, "valor", "a mensalidade")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if not eng.brasileiro(c):
            raise ErroDeUso("Clube de fora do Brasil nao tem socio-torcedor.")
        aplicado, recado = eng.definir_mensalidade(G, c, valor)
        eng.salvar_auto(G, forcar=True)
        return {"recado": _com_aviso(arredondou and aplicado == valor, "Arredondado para R$ %d" % valor, recado),
                "tela": dto.financas()}


@rota("POST", "/api/estadio/obra")
def contratar_obra(corpo):
    """O custo e o prazo sao calculados aqui, nunca aceitos do cliente."""
    lugares, arredondou = _inteiro(corpo, "lugares", "a quantidade de lugares")
    arredondados = lugares
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if c["obra_semanas"]:
            raise ErroDeUso("Ja existe uma obra em andamento.")
        lugares = int(eng.clamp(lugares, dto.LUGARES_MIN, dto.LUGARES_MAX))
        arredondou = arredondou and lugares == arredondados     # a faixa do motor pode te-lo preso
        aviso = "Arredondado para %s lugares" % dto.milhar(lugares)
        custo = lugares * dto.CUSTO_LUGAR
        semanas = dto.semanas_de_obra(lugares)
        if custo > c["dinheiro"]:
            raise ErroDeUso("Caixa insuficiente: a obra custaria %s e faltam %s."
                            % (eng.din(custo), eng.din(custo - c["dinheiro"])))
        if not corpo.get("confirmar"):
            return {"confirmar": {
                "titulo": "Ampliar o estadio",
                "texto": _com_aviso(arredondou, aviso,
                                    "Ampliar em %s lugares custa %s e fica pronto em %d semanas.\n\n"
                                    "Caixa depois: %s." % (dto.milhar(lugares), eng.din(custo), semanas,
                                                            eng.din(c["dinheiro"] - custo)))}}
        eng.lancar(G, c, -custo, "obras")
        c["obra_lugares"] = lugares
        c["obra_semanas"] = semanas
        texto = ("Obra contratada: +%s lugares por %s, pronta em %d semanas."
                 % (dto.milhar(lugares), eng.din(custo), semanas))
        SESSAO.anotar(texto)
        eng.salvar_auto(G, forcar=True)
        return {"recado": _com_aviso(arredondou, aviso, texto), "tela": dto.estadio()}


# --------------------------------------------------------------------- mercado
def _tela_de_volta(corpo, aba="vitrine"):
    """A acao pode ter vindo do Elenco ou do Mercado: devolve a tela de quem pediu."""
    if corpo.get("tela") == "elenco":
        return dto.elenco()
    return mercado.tela(corpo.get("aba") or aba, corpo.get("filtros"))


def _pares(corpo):
    """[{id, clube_id}] -> [(pid, cid)], sem repetir jogador."""
    fora, vistos = [], set()
    for it in corpo.get("itens") or []:
        try:
            pid, cid = int(it["id"]), int(it["clube_id"])
        except (KeyError, TypeError, ValueError):
            raise ErroDeUso("item invalido")
        if pid not in vistos:
            vistos.add(pid)
            fora.append((pid, cid))
    if not fora:
        raise ErroDeUso("marque pelo menos uma proposta")
    return fora


@rota("POST", "/api/mercado")
def ver_mercado(corpo):
    with SESSAO.cadeado:
        return {"tela": mercado.tela(corpo.get("aba") or "compra", corpo.get("filtros"))}


@rota("GET", "/api/mercado")
def ver_mercado_padrao(_corpo):
    with SESSAO.cadeado:
        return {"tela": mercado.tela("compra")}


@rota("POST", "/api/mercado/mesa")
def ler_mesa(corpo):
    with SESSAO.cadeado:
        try:
            return {"mesa": mercado.mesa(corpo.get("tipo"), int(corpo.get("id")),
                                         corpo.get("proposta"))}
        except (KeyError, ValueError, TypeError) as e:
            raise ErroDeUso(str(e).strip("'"))


@rota("POST", "/api/mercado/propor")
def propor(corpo):
    """A proposta vai inteira; quem decide se passa e o motor."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        tipo, pid = corpo.get("tipo"), corpo.get("id")
        try:
            fechou, texto = mercado.propor(tipo, int(pid), corpo.get("proposta") or {})
            leitura = mercado.mesa(tipo, int(pid), corpo.get("proposta"))
        except (KeyError, ValueError, TypeError) as e:
            raise ErroDeUso(str(e).strip("'"))
        if fechou:
            SESSAO.invalidar()
            SESSAO.anotar(texto)
        eng.salvar_auto(G, forcar=True)
        # o aviso aparece em UM lugar: fechou, o front mostra o recado (as falas somem); nao fechou,
        # ele vai nas falas desta resposta (sem gravar no estado da mesa, nada empilha)
        aviso = mercado.aviso_de_arredondamento(corpo.get("proposta"), tipo)
        if aviso and not fechou:
            leitura["falas"] = leitura["falas"] + [aviso]
        fora = {"fechou": fechou, "recado": "%s %s" % (aviso, texto) if aviso and fechou else texto, "mesa": leitura}
        # compra, emprestimo ou livre fechados: o front abre a carta do reforco
        # (renovacao fecha tambem, mas ninguem chegou)
        if fechou and tipo in ("compra", "emprestimo"):
            fora["reforco"] = _reforco(G, tipo, int(pid), corpo.get("proposta"))
        return fora


def _reforco(G, tipo, pid, proposta):
    """Quem chegou, para o momento de contratacao: a carta e como ele chegou.
    `chegada` e um codigo (o front escreve o rotulo, com acento): "novo" (ja esta
    no elenco), "agendado" (acertado, chega na abertura da janela), "emprestimo",
    "emprestimo-agendado" e "precontrato" (chega na virada)."""
    j = G["jogadores"][pid]
    agendado = pid in mercado.acertados(G)
    if (proposta or {}).get("precontrato") and tipo == "compra":
        chegada = "precontrato"
    elif tipo == "emprestimo":
        chegada = "emprestimo-agendado" if agendado else "emprestimo"
    else:
        chegada = "agendado" if agendado else "novo"
    return {"carta": dto.carta_do_jogador(G, j, G["clubes"][G["clube"]]["nome"]), "chegada": chegada}


@rota("POST", "/api/patrocinio/assinar")
def assinar_patrocinio(corpo):
    """Escolhe uma das tres propostas de um espaco vago."""
    espaco = corpo.get("espaco")
    indice = corpo.get("indice")
    if espaco not in eng.ESPACOS_PATROCINIO or not isinstance(indice, int):
        raise ErroDeUso("proposta invalida")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        if espaco not in eng.espacos_vagos(G, c):
            raise ErroDeUso("Esse espaco ja tem contrato.")
        ofertas = eng.ofertas_patrocinio(G, c, espaco)
        if not 0 <= indice < len(ofertas):
            raise ErroDeUso("proposta invalida")
        eng.assinar_patrocinio(G, c, espaco, ofertas[indice])
        eng.salvar_auto(G, forcar=True)
        k = ofertas[indice]
        return {"recado": "%s: %s por %s, %s por semana." % (
                    eng.NOME_ESPACO[espaco], k["empresa"], eng.plural(k["temporadas"], "temporada"),
                    eng.din(k["semanal"])),
                "tela": dto.financas()}


@rota("POST", "/api/patrocinio/assinar-equilibradas")
def assinar_equilibradas(corpo):
    """Atalho: a proposta equilibrada em todos os espacos vagos de uma vez."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        c = G["clubes"][G["clube"]]
        feitos = eng.assinar_equilibradas(G, c)
        if not feitos:
            raise ErroDeUso("Nenhum espaco vago para assinar.")
        eng.salvar_auto(G, forcar=True)
        semanal = sum(int(k["semanal"]) for _, k in feitos)
        return {"recado": "%s assinados na proposta equilibrada: %s por semana a mais." % (
                    eng.plural(len(feitos), "espaco"), eng.din(semanal)),
                "tela": dto.financas()}


@rota("POST", "/api/bicho")
def definir_bicho(corpo):
    """Muda o bicho prometido ao elenco por vitoria."""
    nivel = corpo.get("nivel")
    if nivel not in eng.BICHO_POR_NIVEL:
        raise ErroDeUso("nivel de bicho invalido")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        G["bicho"] = nivel
        eng.salvar_auto(G, forcar=True)
        rotulo = eng.BICHO_POR_NIVEL[nivel][1]
        if nivel == "nenhum":
            recado = "Sem bicho: vitoria vale so a moral do resultado."
        else:
            recado = "%s: %s por vitoria." % (
                rotulo, eng.din(eng.custo_bicho(G, G["clubes"][G["clube"]], nivel)))
        return {"recado": recado, "tela": dto.financas()}


@rota("POST", "/api/mercado/renovar-lote/linhas")
def linhas_renovacao(corpo):
    with SESSAO.cadeado:
        return mercado.linhas_renovacao(_ids(corpo), corpo.get("anos"))


@rota("POST", "/api/mercado/renovar-lote")
def renovar_lote(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        feitos, pulados, anos = mercado.renovar_lote(_ids(corpo), corpo.get("anos"))
        if not feitos:
            raise ErroDeUso("Ninguem para renovar: %s." % ", ".join(pulados) if pulados
                            else "Ninguem para renovar.")
        SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        recado = "%s renovado%s por %s." % (eng.plural(len(feitos), "jogador", "jogadores"),
                                            "" if len(feitos) == 1 else "s", eng.plural(anos, "ano"))
        if pulados:
            recado += " Ficaram de fora: %s." % ", ".join(pulados)
        return {"recado": recado, "feitos": feitos}


@rota("POST", "/api/mercado/vitrine/linhas")
def linhas_vitrine(corpo):
    with SESSAO.cadeado:
        return {"linhas": mercado.linhas_vitrine(_ids(corpo))}


@rota("POST", "/api/mercado/vitrine/sugerir")
def sugerir_precos(corpo):
    with SESSAO.cadeado:
        return {"precos": mercado.sugerir_precos(_ids(corpo), corpo.get("pct"))}


@rota("POST", "/api/mercado/vitrine/por")
def por_a_venda(corpo):
    precos = corpo.get("precos") or []
    if not isinstance(precos, list) or not precos:
        raise ErroDeUso("ninguem para por na vitrine")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        meus = set(G["clubes"][G["clube"]]["elenco"])
        recados = []
        for it in precos:
            try:
                pid, preco = int(it["id"]), int(it["preco"])
            except (KeyError, TypeError, ValueError):
                raise ErroDeUso("preco invalido")
            if pid not in meus:
                raise ErroDeUso("jogador %d nao e do seu elenco" % pid)
            if preco < 1000:
                raise ErroDeUso("o preco minimo de vitrine e R$ 1 mil")
            recados.append(eng.por_a_venda(G, pid, preco)[1])
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": _tela_de_volta(corpo)}


@rota("POST", "/api/mercado/vitrine/tirar")
def tirar_vitrine_mercado(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        meus = set(G["clubes"][G["clube"]]["elenco"])
        recados = [eng.tirar_da_vitrine(G, pid)[1] for pid in _ids(corpo) if pid in meus]
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": _tela_de_volta(corpo)}


@rota("POST", "/api/mercado/ceder/ofertas")
def ofertas_cessao(corpo):
    with SESSAO.cadeado:
        return {"linhas": mercado.ofertas_cessao(_ids(corpo))}


@rota("POST", "/api/mercado/ceder")
def ceder(corpo):
    """A fatia vem da oferta do clube, nunca do cliente: reler aqui garante que
    o percentual cobrado e o que estava na tabela."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        escolhas = []
        for pid, cid in _pares(corpo):
            j = G["jogadores"].get(pid)
            if not j or j["clube"] != G["clube"] or j.get("dono"):
                raise ErroDeUso("jogador %d nao pode ser cedido" % pid)
            pct = dict((cl["id"], pct) for cl, pct in eng.ofertas_emprestimo(G, j)).get(cid)
            if pct is None:
                raise ErroDeUso("o clube nao tem mais interesse em %s" % j["nome"])
            escolhas.append((j, G["clubes"][cid], pct))
        if not corpo.get("confirmar"):
            alivio = sum(j["salario"] * pct // 100 for j, _cl, pct in escolhas)
            linhas = "\n".join("  %s para o %s (eles pagam %d%%)" % (j["nome"], cl["nome"], pct)
                               for j, cl, pct in escolhas)
            return {"confirmar": {
                "titulo": "Ceder por emprestimo",
                "texto": ("%s\n\nA folha alivia %s por mes. Eles voltam no fim da temporada.\n%s"
                          % (linhas, eng.din(alivio), eng.recado_janela(G)))}}
        recados = [eng.ceder_por_emprestimo(G, j["id"], cl["id"], pct)[1]
                   for j, cl, pct in escolhas]
        SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": _tela_de_volta(corpo)}


def _ofertas_marcadas(G, corpo):
    """As propostas marcadas, relidas do motor: o valor vem de la."""
    vivas = {(j["id"], cl["id"]): (j, cl, v) for j, cl, v in eng.propostas_recebidas(G)}
    fora = []
    for par in _pares(corpo):
        if par not in vivas:
            raise ErroDeUso("uma das propostas nao vale mais; a lista foi atualizada")
        fora.append(vivas[par])
    return fora


@rota("POST", "/api/mercado/propostas/aceitar")
def aceitar_propostas(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        marcadas = _ofertas_marcadas(G, corpo)
        if not corpo.get("confirmar"):
            caixa = G["clubes"][G["clube"]]["dinheiro"]
            entra = sum(v for _j, _cl, v in marcadas)
            linhas = "\n".join("  %s para o %s por %s" % (j["nome"], cl["nome"], eng.din(v))
                               for j, cl, v in marcadas)
            return {"confirmar": {
                "titulo": "Vender",
                "texto": ("%s\n\nEntram %s no caixa (%s -> %s).\n%s"
                          % (linhas, eng.din(entra), eng.din(caixa), eng.din(caixa + entra),
                             eng.recado_janela(G))),
                "perigo": True}}
        recados = [eng.aceitar_oferta(G, j["id"], cl["id"], v)[1] for j, cl, v in marcadas]
        SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": mercado.tela("vitrine")}


@rota("POST", "/api/mercado/propostas/recusar")
def recusar_propostas(corpo):
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        recados = [eng.recusar_oferta(G, j["id"])[1] for j, _cl, _v in _ofertas_marcadas(G, corpo)]
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": mercado.tela("vitrine")}


@rota("POST", "/api/mercado/propostas/contra")
def contraproposta(corpo):
    """Pede outro valor por UMA oferta. O comprador responde na hora: fecha,
    sobe, mantem ou desiste - quem decide e o motor."""
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        try:
            pid, cid = int(corpo["id"]), int(corpo["clube_id"])
            valor, arredondou = numeros.arredondar(corpo["valor"])
        except (KeyError, TypeError, ValueError, OverflowError):
            raise ErroDeUso("contraproposta invalida")
        if valor <= 0:
            raise ErroDeUso("diga quanto voce quer pelo jogador")
        desfecho, recado = eng.contraproposta(G, pid, cid, valor)
        if desfecho == "vendido":
            SESSAO.invalidar()
        eng.salvar_auto(G, forcar=True)
        return {"recado": _com_aviso(arredondou, "Arredondado para %s" % eng.din(valor), recado),
                "desfecho": desfecho, "tela": mercado.tela("vitrine")}


@rota("POST", "/api/mercado/agendadas/cancelar")
def cancelar_agendadas(corpo):
    try:
        indices = sorted({int(i) for i in corpo.get("indices") or []}, reverse=True)
    except (TypeError, ValueError):
        raise ErroDeUso("acerto invalido")
    if not indices:
        raise ErroDeUso("marque o acerto que voce quer desfazer")
    with SESSAO.cadeado:
        G = SESSAO.exigir()
        meus = dict(eng.minhas_agendadas(G))
        if any(i not in meus for i in indices):
            raise ErroDeUso("um dos acertos nao existe mais; a lista foi atualizada")
        if not corpo.get("confirmar"):
            nomes = ", ".join(G["jogadores"].get(meus[i]["jogador"], {}).get("nome", "?")
                              for i in indices)
            return {"confirmar": {"titulo": "Cancelar acerto",
                                  "texto": "Desfazer o acerto por %s?\n\nO negocio volta a "
                                           "estaca zero." % nomes, "perigo": True}}
        # do maior para o menor: tirar um da lista nao desloca os que faltam
        recados = [eng.cancelar_agendada(G, i)[1] for i in indices]
        eng.salvar_auto(G, forcar=True)
        return {"recado": " ".join(recados), "tela": _tela_de_volta(corpo)}


# ---------------------------------------------------------------- despachante
def despachar(metodo, caminho, corpo):
    """(status, objeto). Erro do motor nunca derruba o servidor: vira 500 com
    o traceback no console, do mesmo jeito que a janela mostrava a excecao."""
    func = ROTAS.get((metodo, caminho))
    if func is None:
        return 404, {"erro": "rota inexistente", "caminho": caminho}
    if corpo is not None and not isinstance(corpo, dict):
        return 400, {"erro": "o corpo do pedido precisa ser um objeto JSON"}
    try:
        resposta = func(corpo or {})
    except SemJogo as e:
        return 409, {"erro": str(e), "jogo": "sem_save" if not SESSAO.tem_save() else "tem_save"}
    except ErroDeUso as e:
        return 400, {"erro": str(e)}
    except Exception as e:
        traceback.print_exc()
        # a frase e para o jogador; o tecnico vai em "detalhe" e no console
        return 500, {"erro": "Algo deu errado no jogo. Tente de novo; se repetir, o detalhe esta "
                             "na janela preta do servidor.",
                     "detalhe": "%s: %s" % (type(e).__name__, e)}
    # o salvamento automatico falhou: toda resposta leva o motivo ate dar certo
    # de novo, e a tela mantem o aviso (antes a falha era muda)
    if eng.FALHA_AO_SALVAR and isinstance(resposta, dict):
        resposta = dict(resposta, save_falhou=eng.FALHA_AO_SALVAR)
    # nomes com acento so na tela: o motor e o save seguem ASCII (api/exibicao.py)
    if not caminho.startswith(exibicao.SEM_TROCA):
        resposta = exibicao.exibir(resposta)
    return 200, resposta


def json_bytes(obj):
    return json.dumps(obj, ensure_ascii=False).encode("utf-8")
