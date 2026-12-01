"""Mede a ABERTURA do motor no navegador, por partes, e as saidas para abrir mais rapido (D2: so mede).

    cd web && npm run build:pages
    python ferramentas/medir_abertura.py [repeticoes]     # padrao: 2

Serve web/dist-pages, abre o Edge/Chrome headless e roda ferramentas/medir_abertura.js na pagina: sobe o
Pyodide varias vezes (como o Web Worker faz) e mede o import a frio dos .py modulo a modulo, com os .pyc
pre-compilados pelo proprio Pyodide (mesma versao do Python), com um zip so de .pyc e com um snapshot da
memoria. Servidor local: o tempo de download nao aparece, so o TAMANHO (use gzip/brotli no calculo).
Sem freio de CPU: o celular e esse numero vezes 2 a 4 (o freio do CDP nao alcanca o Web Worker).
"""

import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capturas  # noqa: E402
import cdp_min  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(RAIZ, "web", "dist-pages")


def uma_rodada():
    porta, porta_cdp = capturas.porta_livre(), capturas.porta_livre()
    servidor = subprocess.Popen([sys.executable, "-m", "http.server", str(porta), "--bind", "127.0.0.1",
                                 "--directory", PAGES], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    perfil = tempfile.mkdtemp(prefix="brasfut-abertura-")
    navegador = subprocess.Popen(
        [capturas._edge(), "--headless=new", "--disable-gpu", "--remote-debugging-port=%d" % porta_cdp,
         "--remote-allow-origins=*", "--user-data-dir=" + perfil, "about:blank"] + capturas.flags_do_sistema(),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cdp = None
    try:
        raiz = "http://127.0.0.1:%d/" % porta
        cdp = cdp_min.conectar(porta_cdp)
        cdp.call("Page.enable")
        cdp.call("Page.navigate", url=raiz)
        time.sleep(1.5)
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "medir_abertura.js"), encoding="utf-8") as f:
            script = f.read()
        cdp.ev("window.__ab = null; (%s).then((r) => { window.__ab = r }).catch((e) => { window.__ab = JSON.stringify({erro: String(e && e.stack || e)}) })" % script.strip())
        fim = time.time() + 900
        while time.time() < fim:
            r = cdp.ev("window.__ab")
            if r:
                d = json.loads(r)
                if "erro" in d:
                    sys.exit("falha na pagina: %s" % d["erro"])
                return d
            time.sleep(2)
        sys.exit("a medicao nao terminou em 15 min")
    finally:
        if cdp:
            cdp.fechar()
        navegador.terminate()
        servidor.terminate()
        try:
            navegador.wait(timeout=10)
        except subprocess.TimeoutExpired:
            navegador.kill()
        shutil.rmtree(perfil, ignore_errors=True)


def med(valores):
    return statistics.median(valores)


def main():
    if not os.path.isdir(PAGES):
        sys.exit("falta web/dist-pages: rode 'cd web && npm run build:pages'")
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    rodadas = [uma_rodada() for _ in range(n)]
    d0 = rodadas[0]
    kb = lambda b: "%.0f KB" % (b / 1024)
    t = d0["tamanhos"]
    print("Python do Pyodide: %s | %d rodadas (mediana), Pyodide no navegador, sem freio de CPU" % (d0.get("versao_python"), n))
    print("\nTAMANHOS (o que o aparelho baixa na 1a abertura; depois fica no cache do service worker)")
    base = t.get("pyodide_base") or []
    for nome, bruto, comp in base:
        print("  Pyodide %-18s %s (gzip %s)" % (nome, kb(bruto), kb(comp)))
    if base:
        print("  Pyodide, total gzip: %s" % kb(sum(c for _, _, c in base)))
    print("  .py do jogo: %s (gzip %s)" % (kb(t["py_bytes"]), kb(t["py_gzip"])))
    print("  .pyc pre-compilados: %s (gzip %s)" % (kb(t["pyc_bytes"]), kb(t["pyc_gzip"])))
    print("  zip so de .pyc (deflate): %s" % kb(t["zip_pyc_bytes"]))
    if "snapshot_bytes" in t:
        print("  snapshot da memoria com o motor: %s (gzip %s)" % (kb(t["snapshot_bytes"]), kb(t["snapshot_gzip"])))
    print("\nABRIR O MOTOR (ms)                      pyodide   gravar .py   importar   TOTAL")
    for nome, rotulo in (("frio", "hoje: .py a frio (compila)"), ("py_e_pyc", ".py + .pyc unchecked-hash"),
                         ("so_pyc", "so .pyc (sem fonte)"), ("zip_pyc", "zip importavel de .pyc")):
        c = [r["cenarios"][nome] for r in rodadas]
        py_, gr, im = (med([x[k] for x in c]) for k in ("pyodide_ms", "gravar_py_ms", "importar_ms"))
        print("  %-34s %8.0f %12.0f %10.0f %7.0f" % (rotulo, py_, gr, im, py_ + gr + im))
    snap = [r["cenarios"].get("snapshot", {}) for r in rodadas]
    if "erro" in snap[0]:
        print("  snapshot do Pyodide: nao deu (%s)" % snap[0]["erro"])
    else:
        print("  %-34s %8.0f (Pyodide + motor ja importado, a partir do snapshot; fazer o snapshot custa %.0f ms)" % (
            "snapshot da memoria", med([s["pyodide_mais_motor_ms"] for s in snap]), med([s["fazer_ms"] for s in snap])))
        print("  snapshot: o motor restaurado respondeu GET /api/estado -> %s em %.0f ms" % (snap[0].get("primeiro_pedido"), snap[0].get("primeiro_pedido_ms", 0)))
    print("\nIMPORT A FRIO, MODULO A MODULO (ms, mediana): ")
    mods = d0["cenarios"]["frio"]["por_modulo"]
    for m in mods:
        print("  %-18s frio %7.0f | com .pyc %7.0f" % (m, med([r["cenarios"]["frio"]["por_modulo"][m] for r in rodadas]),
                                                       med([r["cenarios"]["py_e_pyc"]["por_modulo"][m] for r in rodadas])))


main()
