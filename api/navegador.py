# -*- coding: utf-8 -*-
"""Modo navegador: as mesmas rotas, sem servidor nenhum.

Na versao do celular (GitHub Pages) o Python roda dentro do navegador, no
Pyodide, num Web Worker. Nao existe HTTP: o front manda (metodo, caminho,
corpo) por mensagem ao worker, e o worker chama `pedido` daqui, que entra no
mesmo `rotas.despachar` que o server.py usa. Nenhuma regra nova: o que muda e
so o transporte e onde o save mora.

O save fica numa pasta do sistema de arquivos virtual do Pyodide montada sobre
o IndexedDB do navegador (IDBFS). `pedido` conta se algum arquivo dessa pasta
mudou; quando mudou, o worker sincroniza com o IndexedDB.

Save comprimido (D1b): `iniciar` liga `eng.COMPRIMIR_SAVE` (zlib nivel 1, ~1,1 MB no IndexedDB em vez de 7,8);
LER aceita os dois formatos. Gravar menos (D1): serializar o save de 8 MB custa ~0,17 s no navegador (~0,7 s num celular
medio), e antes cada clique que mudava algo regravava tudo. Aqui as rotas LEVES (trocar titular,
esquema, treino, preco, mensalidade...) so marcam o save como "sujo" e a gravacao vem depois: o
worker chama `gravar()` 4 s depois da primeira mexida, ao esconder a aba e quando outra rota
precisa do save em dia. As rotas IMPORTANTES (semana, compra, venda, troca de slot...) gravam
antes de responder, como sempre; na duvida a rota e importante. So o navegador adia: o server.py
nao passa por aqui. Perda maxima se a aba morrer: as mexidas leves dos ultimos 4 s.

`medir` e o protocolo do prototipo: uma carreira de teste numa pasta
temporaria, sem tocar no save nem na carreira aberta, e o tempo de cada semana.
Roda igual fora do navegador (o teste da suite usa o Python de sempre).
"""

import gc
import json
import os
import shutil
import tempfile
import time
import zlib

import brasfut as eng

from . import rotas
from .sessao import SESSAO

PASTA = None

# rotas que so mexem em escolhas pequenas (escalacao, treino, preco, mensalidade, o que observar):
# perder as ultimas segundos delas nao custa nada. Na duvida a rota NAO entra aqui.
ROTAS_LEVES = frozenset((
    "/api/escalacao/auto", "/api/escalacao/esquema", "/api/escalacao/desfazer", "/api/escalacao/trocar",
    "/api/escalacao/inverter", "/api/escalacao/plano", "/api/escalacao/condicional",
    "/api/treino/regime", "/api/treino/foco", "/api/treino/limpar",
    "/api/estadio/preco", "/api/financas/mensalidade", "/api/observar", "/api/intervalo/preferencia",
))
# o avanco de semana grava a cada 2 avancos (sessao.AVANCOS_POR_GRAVACAO, E3): o que ficou sem gravar conta como sujo
# (o worker grava 4 s depois, ao esconder a aba ou na proxima rota importante), mas a rota NAO forca o flush aqui
ROTAS_AVANCO = frozenset(("/api/avancar", "/api/partida/segundo-tempo"))
# POSTs que so LEEM (a tela pergunta de novo a cada mexida): nao gravam e nao forcam o flush do sujo
ROTAS_LEITURA = frozenset((
    "/api/estatisticas", "/api/tabela", "/api/competicoes", "/api/clube/ficha", "/api/ficha",
    "/api/escalacao/previa", "/api/mercado", "/api/mercado/mesa", "/api/mercado/renovar-lote/linhas",
    "/api/mercado/vitrine/linhas", "/api/mercado/vitrine/sugerir", "/api/mercado/ceder/ofertas",
))
# rotas que trocam a carreira na memoria sem gravar a que estava aberta: o sujo sai antes
GRAVAR_ANTES = frozenset(("/api/abrir", "/api/novo", "/api/clube", "/api/slot/apagar", "/api/save/importar"))

_estado = {"adiar": False, "sujo": False, "instalado": False}
_salvar_original = None


def _salvar_adiavel(G, caminho=None):
    """eng.salvar com o adiamento: numa rota leve (e so no save do slot aberto) apenas marca o
    sujo; qualquer outra gravacao escreve de verdade e zera o sujo (o G inteiro foi para o disco)."""
    if caminho is None and _estado["adiar"]:
        _estado["sujo"] = True
        return eng.SAVE
    resultado = _salvar_original(G, caminho)
    if caminho is None:
        _estado["sujo"] = False
    return resultado


def sujo():
    """Ha mexida leve ou avanco de semana ainda nao gravado?"""
    return bool((_estado["sujo"] or SESSAO.avancos_sem_gravar > 0) and SESSAO.G is not None)


def _gravar_sujo():
    """Grava o G aberto se ha mexida leve esperando. True se escreveu."""
    if not sujo():
        _estado["sujo"] = False
        return False
    try:
        _salvar_original(SESSAO.G)
    except Exception as e:                      # disco cheio, cota do navegador: a tela avisa
        eng.FALHA_AO_SALVAR = "%s: %s" % (type(e).__name__, e)
        return False
    eng.FALHA_AO_SALVAR = None
    _estado["sujo"] = False
    return True


def gravar():
    """O worker chama no ocioso de 4 s, ao esconder a aba e no Salvar. Devolve JSON {gravou}:
    `gravou` diz se algum arquivo da pasta do save mudou (e o IndexedDB precisa sincronizar)."""
    antes = _retrato()
    with SESSAO.cadeado:
        _gravar_sujo()
    return json.dumps({"gravou": _retrato() != antes, "sujo": sujo()})


def iniciar(pasta):
    """Aponta o save (e o brasfut_config.json, que mora ao lado) para a pasta
    persistente. Chamado uma vez, antes do primeiro pedido."""
    global PASTA
    os.makedirs(pasta, exist_ok=True)
    PASTA = pasta
    eng.SAVE = os.path.join(pasta, "brasfut_save.json")
    # a sessao guarda a base dos slots na primeira leitura: comeca do zero
    SESSAO._save_base = None
    eng.COMPRIMIR_SAVE = True          # o save do navegador vai ao IndexedDB comprimido (D1b)
    global _salvar_original
    if not _estado["instalado"]:
        _salvar_original = eng.salvar
        eng.salvar = _salvar_adiavel
        _estado["instalado"] = True
    _estado["adiar"] = _estado["sujo"] = False
    return eng.SAVE


def _retrato():
    """mtime e tamanho de cada arquivo da pasta do save: o que mudou precisa
    ir para o IndexedDB, o resto nao."""
    if not PASTA or not os.path.isdir(PASTA):
        return {}
    fora = {}
    for nome in os.listdir(PASTA):
        try:
            st = os.stat(os.path.join(PASTA, nome))
        except OSError:
            continue
        fora[nome] = (st.st_mtime, st.st_size)
    return fora


def pedido(metodo, caminho, corpo_json=None):
    """Um pedido da tela. Devolve JSON: {status, corpo, gravou, sujo}. `sujo`: ha mexida leve esperando
    gravacao (o worker agenda `gravar` para 4 s depois)."""
    antes = _retrato()
    corpo = None
    if corpo_json:
        try:
            corpo = json.loads(corpo_json)
        except ValueError:
            return json.dumps({"status": 400, "corpo": {"erro": "json invalido"}, "gravou": False,
                               "sujo": sujo()})
    caminho = (caminho or "").split("?")[0]
    escreve = metodo == "POST"
    leve = escreve and caminho in ROTAS_LEVES
    if escreve and caminho in GRAVAR_ANTES:
        with SESSAO.cadeado:
            _gravar_sujo()
            if sujo():
                # nao deu para gravar o que ficou esperando: trocar a carreira agora perderia essas mexidas
                return json.dumps({"status": 400, "gravou": False, "sujo": True, "corpo": {"erro": (
                    "Nao deu para gravar o jogo antes de continuar (%s). Nada mudou: tente de novo."
                    % (eng.FALHA_AO_SALVAR or "erro ao gravar"))}})
    falha_antes = eng.FALHA_AO_SALVAR
    _estado["adiar"] = leve
    try:
        status, obj = rotas.despachar(metodo, caminho, corpo)
    finally:
        _estado["adiar"] = False
    if leve and sujo():
        # salvar_auto zera o aviso de falha de save como se tivesse gravado; o save segue sujo
        eng.FALHA_AO_SALVAR = falha_antes
    if escreve and not leve and caminho not in ROTAS_LEITURA and caminho not in ROTAS_AVANCO:
        # rota importante: antes de responder o save esta em dia (se ela nao gravou, grava o sujo agora)
        with SESSAO.cadeado:
            _gravar_sujo()
    gravou = _retrato() != antes
    return json.dumps({"status": status, "corpo": obj, "gravou": gravou, "sujo": sujo()}, ensure_ascii=False)


# ---------------------------------------------------------------- medicao
def _resumo(valores):
    if not valores:
        return {"media": 0.0, "pior": 0.0, "melhor": 0.0}
    return {"media": sum(valores) / len(valores), "pior": max(valores), "melhor": min(valores)}


def _chamar(metodo, caminho, corpo=None):
    status, obj = rotas.despachar(metodo, caminho, corpo)
    if status != 200:
        raise RuntimeError("%s %s -> %d: %s" % (metodo, caminho, status, obj))
    return obj


def medir(semanas=10, divisao="A"):
    """Carreira de teste do zero e `semanas` cliques de Avancar semana, cada um
    pelo mesmo caminho da tela (POST /api/avancar com o Painel de volta).

    A carreira aberta e o save do jogador ficam intactos: a sessao inteira e
    guardada antes e devolvida depois, e o save de teste vai para uma pasta
    temporaria que e apagada no fim. Devolve os tempos em segundos.
    """
    semanas = max(1, min(int(semanas), 38))
    guardada = dict(SESSAO.__dict__)
    estado_antes = dict(_estado)      # a medida nao pode zerar o sujo da carreira aberta
    save_antes = eng.SAVE
    hook_antes = eng.trocar_de_clube
    jogar_antes, salvar_antes = eng.jogar_semana, eng.salvar
    pasta = tempfile.mkdtemp(prefix="brasfut-medicao-")
    relogio = {"motor": 0.0, "gravar": 0.0, "serializar": 0.0}

    def jogar_cronometrado(G):
        t0 = time.perf_counter()
        try:
            return jogar_antes(G)
        finally:
            relogio["motor"] += time.perf_counter() - t0

    def salvar_cronometrado(G, caminho=None):
        t0 = time.perf_counter()
        try:
            return salvar_antes(G, caminho)
        finally:
            relogio["gravar"] += time.perf_counter() - t0

    # o json.dumps do save, a parte cara de eng.salvar, cronometrado a parte (diagnostico da D1)
    dumps_antes = json.dumps

    def dumps_cronometrado(*a, **k):
        t0 = time.perf_counter()
        try:
            return dumps_antes(*a, **k)
        finally:
            relogio["serializar"] += time.perf_counter() - t0

    fora = {"semanas": [], "divisao": divisao}
    try:
        SESSAO.__dict__.clear()
        SESSAO.__init__()
        SESSAO._save_base = os.path.join(pasta, "brasfut_save.json")
        eng.SAVE = SESSAO._save_base
        eng.jogar_semana, eng.salvar = jogar_cronometrado, salvar_cronometrado
        json.dumps = dumps_cronometrado

        t0 = time.perf_counter()
        # sem demissao: a medida e de tempo, uma demissao travaria a corrida
        clubes = _chamar("POST", "/api/novo", {"nome": "Medicao", "opcoes": {"sem_demissao": True}})["clubes"]
        fora["criar_mundo"] = time.perf_counter() - t0

        escolhido = [c for c in clubes if c["divisao"] == divisao] or clubes
        t0 = time.perf_counter()
        _chamar("POST", "/api/clube", {"id": escolhido[0]["id"]})
        fora["escolher_clube"] = time.perf_counter() - t0
        fora["clube"] = escolhido[0]["nome"]
        fora["tamanho_save"] = os.path.getsize(eng.SAVE) if os.path.exists(eng.SAVE) else 0

        for _ in range(semanas):
            G = SESSAO.G
            semana, fase = G["semana"], G["fase"]
            relogio["motor"] = relogio["gravar"] = relogio["serializar"] = 0.0
            t0 = time.perf_counter()
            r = _chamar("POST", "/api/avancar", {})
            if "confirmar" in r:
                r = _chamar("POST", "/api/avancar", {"confirmar": True})
            total = time.perf_counter() - t0
            fora["semanas"].append({"semana": semana, "fase": fase, "total": total,
                                    "motor": relogio["motor"], "gravar": relogio["gravar"],
                                    "serializar": relogio["serializar"]})
            if r.get("encerrada") or SESSAO.pendencia:
                break

        t0 = time.perf_counter()
        eng.carregar(eng.SAVE)
        fora["carregar_save"] = time.perf_counter() - t0
        # diagnostico da D1: zlib no wasm (tempo de comprimir, tamanho, e abrir de volta)
        json.dumps = dumps_antes
        with open(eng.SAVE, "rb") as f:
            bruto = f.read()
        fora["tamanho_save_final"] = len(bruto)          # no disco (IndexedDB) depois das semanas jogadas
        bruto = eng.descomprimir_save(bruto)             # o save do navegador esta comprimido: abaixo e o JSON puro
        fora["tamanho_json"] = len(bruto)
        t0 = time.perf_counter()
        json.loads(bruto)
        fora["abrir_json"] = time.perf_counter() - t0
        fora["zlib"] = {}
        for nivel in (1, 3):
            t0 = time.perf_counter()
            comp = zlib.compress(bruto, nivel)
            t_c = time.perf_counter() - t0
            t0 = time.perf_counter()
            json.loads(zlib.decompress(comp))
            fora["zlib"][str(nivel)] = {"comprimir": t_c, "tamanho": len(comp), "abrir": time.perf_counter() - t0}
    finally:
        eng.jogar_semana, eng.salvar = jogar_antes, salvar_antes
        json.dumps = dumps_antes
        SESSAO.__dict__.clear()
        SESSAO.__dict__.update(guardada)
        _estado.update(estado_antes)
        eng.SAVE = save_antes
        eng.trocar_de_clube = hook_antes
        shutil.rmtree(pasta, ignore_errors=True)
        gc.collect()

    fora["semana"] = _resumo([s["total"] for s in fora["semanas"]])
    fora["motor"] = _resumo([s["motor"] for s in fora["semanas"]])
    fora["gravar"] = _resumo([s["gravar"] for s in fora["semanas"]])
    fora["serializar"] = _resumo([s["serializar"] for s in fora["semanas"]])
    return fora


def medir_json(semanas=10, divisao="A"):
    return json.dumps(medir(semanas, divisao))
