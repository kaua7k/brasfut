"""Quanto custa gravar o save, por partes, no Python nativo (D1, etapa 1: so mede, nao muda nada).

    python ferramentas/medir_gravacao.py [semanas]     # padrao: 10 semanas jogadas antes de medir

Cria uma carreira de teste numa pasta temporaria (o save do jogador nao e tocado) e mede, na mesma
carreira, em milissegundos (mediana de varias repeticoes):
  - preparar o dicionario (chaves de clube e jogador viram texto)
  - serializar (json.dumps) e escrever (tmp + os.replace) = o que eng.salvar faz hoje
  - o .resumo ao lado
  - alternativas: zlib nos niveis 1, 3 e 6 (tempo, tamanho e o custo de abrir de volta)
  - abrir o save (json.loads + migrar), cru e compactado
E conta quantas vezes cada rota grava o save (so as de leitura, chamadas de verdade).
So stdlib.
"""

import json
import os
import shutil
import statistics
import sys
import tempfile
import time
import zlib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

import brasfut as eng  # noqa: E402
from api import navegador, rotas  # noqa: E402
from api.sessao import SESSAO  # noqa: E402


def med(f, n=7):
    ts = []
    for _ in range(n):
        t = time.perf_counter()
        f()
        ts.append((time.perf_counter() - t) * 1000)
    return statistics.median(ts)


def main():
    semanas = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    pasta = tempfile.mkdtemp(prefix="brasfut-gravacao-")
    save_antes = eng.SAVE
    try:
        SESSAO.__init__()
        SESSAO._save_base = os.path.join(pasta, "brasfut_save.json")
        eng.SAVE = SESSAO._save_base
        eng.SALVAR_NA_SEMANA = False
        clubes = navegador._chamar("POST", "/api/novo", {"nome": "Gravacao", "opcoes": {"sem_demissao": True}})["clubes"]
        navegador._chamar("POST", "/api/clube", {"id": next(c for c in clubes if c["divisao"] == "A")["id"]})
        for _ in range(semanas):
            r = navegador._chamar("POST", "/api/avancar", {})
            if "confirmar" in r:
                navegador._chamar("POST", "/api/avancar", {"confirmar": True})
        G = SESSAO.G
        d = dict(G)
        d["clubes"] = {str(k): v for k, v in G["clubes"].items()}
        d["jogadores"] = {str(k): v for k, v in G["jogadores"].items()}
        texto = json.dumps(d, separators=(",", ":"))
        bruto = texto.encode("utf-8")
        print("carreira: semana %s, %d clubes, %d jogadores, save de %.2f MB" % (
            G["semana"], len(G["clubes"]), len(G["jogadores"]), len(bruto) / 1048576))

        tmp = os.path.join(pasta, "x.tmp")
        alvo = os.path.join(pasta, "x.json")

        def preparar():
            dd = dict(G)
            dd["clubes"] = {str(k): v for k, v in G["clubes"].items()}
            dd["jogadores"] = {str(k): v for k, v in G["jogadores"].items()}

        def escrever(dados, modo="w"):
            def f():
                with open(tmp, modo, **({"encoding": "utf-8"} if modo == "w" else {})) as fo:
                    fo.write(dados)
                os.replace(tmp, alvo)
            return f

        print("\n-- o que eng.salvar faz hoje (ms, mediana)")
        t_prep = med(preparar)
        t_ser = med(lambda: json.dumps(d, separators=(",", ":")))
        t_esc = med(escrever(texto))
        t_res = med(lambda: json.dump(eng.resumo_save(G), open(os.path.join(pasta, "r"), "w")))
        t_total = med(lambda: eng.salvar(G))
        print("preparar o dicionario        %7.1f" % t_prep)
        print("serializar (json.dumps)      %7.1f" % t_ser)
        print("escrever (tmp + os.replace)  %7.1f" % t_esc)
        print(".resumo                      %7.1f" % t_res)
        print("eng.salvar inteiro           %7.1f" % t_total)

        print("\n-- compactar com zlib (ms) e abrir de volta")
        print("%-14s %9s %9s %9s %11s" % ("", "comprimir", "tamanho", "escrever", "abrir"))
        t_json = med(lambda: json.loads(texto))
        print("%-14s %9s %8.2fMB %9.1f %8.1f ms (json.loads)" % ("sem zlib", "-", len(bruto) / 1048576, t_esc, t_json))
        for nivel in (1, 3, 6):
            comp = zlib.compress(bruto, nivel)
            t_c = med(lambda: zlib.compress(bruto, nivel), 5)
            t_w = med(escrever(comp, "wb"))
            t_a = med(lambda: json.loads(zlib.decompress(comp)), 5)
            print("zlib nivel %d  %9.1f %8.2fMB %9.1f %8.1f ms (decompress + loads)" % (
                nivel, t_c, len(comp) / 1048576, t_w, t_a))

        print("\n-- abrir o save como o motor abre (carregar = loads + migrar), ms")
        eng.salvar(G)
        print("eng.carregar                 %7.1f" % med(lambda: eng.carregar(eng.SAVE), 3))

        print("\n-- gravacoes por rota (so as de leitura, chamadas de verdade)")
        contagem = [0]
        original = eng.salvar

        def contado(G2, caminho=None):
            contagem[0] += 1
            return original(G2, caminho)

        eng.salvar = contado
        try:
            gravam = []
            for (metodo, caminho), f in sorted(rotas.ROTAS.items()):
                if metodo != "GET":
                    continue
                antes = contagem[0]
                try:
                    rotas.despachar("GET", caminho, None)
                except Exception:
                    pass
                if contagem[0] > antes:
                    gravam.append(caminho)
            print("GET que gravam o save: %s" % (gravam or "nenhum"))
        finally:
            eng.salvar = original
    finally:
        eng.SAVE = save_antes
        shutil.rmtree(pasta, ignore_errors=True)


main()
