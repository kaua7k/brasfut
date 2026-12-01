"""Mede o motor NO navegador (Pyodide, Web Worker), sem tocar na tela (D1: so mede).

    cd web && npm run build:pages          # gera web/dist-pages
    python ferramentas/medir_pages.py [semanas]    # padrao: 10 semanas

Serve web/dist-pages numa porta livre, abre o Edge/Chrome headless, sobe o Worker do motor do mesmo
jeito que o app (mensagens `iniciar` e `medir`) e imprime a medicao inteira: o que a tela mostra em
"Medir desempenho" mais o diagnostico da gravacao (serializar x escrever, zlib no wasm).
Sem freio de CPU: e a coluna "navegador no PC"; o celular e esse numero vezes 2 a 4 (o freio do CDP
nao alcanca Web Worker; ver ARQUITETURA-WEB.md, Medicao).
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capturas  # noqa: E402
import cdp_min  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = os.path.join(RAIZ, "web", "dist-pages")


def main():
    semanas = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    if not os.path.isdir(PAGES):
        sys.exit("falta web/dist-pages: rode 'cd web && npm run build:pages'")
    porta, porta_cdp = capturas.porta_livre(), capturas.porta_livre()
    servidor = subprocess.Popen([sys.executable, "-m", "http.server", str(porta), "--bind", "127.0.0.1",
                                 "--directory", PAGES], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    perfil = tempfile.mkdtemp(prefix="brasfut-pages-")
    navegador = subprocess.Popen(
        [capturas._edge(), "--headless=new", "--disable-gpu", "--remote-debugging-port=%d" % porta_cdp,
         "--remote-allow-origins=*", "--user-data-dir=" + perfil, "about:blank"] + capturas.flags_do_sistema(),
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cdp = None
    try:
        raiz = "http://127.0.0.1:%d/" % porta
        for _ in range(60):
            try:
                listagem = urllib.request.urlopen(raiz, timeout=2).read().decode("utf-8", "replace")
                break
            except Exception:
                time.sleep(0.3)
        nomes = [n for n in os.listdir(os.path.join(PAGES, "assets")) if n.startswith("worker-") and n.endswith(".js")]
        worker = "assets/" + nomes[0] if nomes else None
        if not worker:
            sys.exit("worker nao achado em web/dist-pages/assets")
        cdp = cdp_min.conectar(porta_cdp)
        cdp.call("Page.enable")
        cdp.call("Page.navigate", url=raiz)
        time.sleep(1.5)
        cdp.ev("""(() => {
          window.__med = null;
          const w = new Worker('%s%s', {type: 'module'});
          const espera = {};
          w.onmessage = (e) => {
            const m = e.data;
            if (m.tipo === 'medicao') window.__med = m.medicao;
            else if (m.tipo === 'falha') window.__med = {falha: m.erro};
            else if (m.tipo === 'resposta' && m.id === 1) {
              w.postMessage({id: 2, tipo: 'medir', semanas: %d});
            }
          };
          w.postMessage({id: 1, tipo: 'iniciar', base: '%s'});
          return true;
        })()""" % (raiz, worker, semanas, raiz))
        fim = time.time() + 600
        med = None
        while time.time() < fim:
            med = cdp.ev("window.__med ? JSON.stringify(window.__med) : null")
            if med:
                break
            time.sleep(2)
        if not med:
            sys.exit("a medicao nao terminou em 10 min")
        d = json.loads(med)
        if "falha" in d:
            sys.exit("falha no worker: %s" % d["falha"])
        mb = d["tamanho_save"] / 1048576
        print("Pyodide no navegador (headless, sem freio), %d semanas, save de %.2f MB" % (len(d["semanas"]), mb))
        print("subir o motor        %6.2f s  (Pyodide %.2f, save %.2f, .py %.2f, importar %.2f)" % (
            d["carga"]["total"] / 1000, d["carga"]["pyodide"] / 1000, d["carga"]["save"] / 1000,
            d["carga"]["arquivos"] / 1000, d["carga"]["importar"] / 1000))
        print("criar o mundo        %6.2f s" % d["criar_mundo"])
        print("semana (media/pior)  %6.2f / %.2f s   so o motor %.2f s" % (d["semana"]["media"], d["semana"]["pior"], d["motor"]["media"]))
        print("gravar (salvar)      %6.3f s   serializar (json.dumps) %.3f s   escrever/resto %.3f s" % (
            d["gravar"]["media"], d.get("serializar", {}).get("media", 0), d["gravar"]["media"] - d.get("serializar", {}).get("media", 0)))
        print("IndexedDB (%.1f MB)   %6.3f s   (syncfs do arquivo, fora do pedido: o worker responde antes)" % (mb, d["indexeddb_ms"] / 1000))
        print("abrir o save         %6.3f s   (carregar: loads + migrar)   so json.loads %.3f s" % (d["carregar_save"], d.get("abrir_json", 0)))
        for nivel, z in sorted((d.get("zlib") or {}).items()):
            print("zlib nivel %s         comprimir %.3f s, %.2f MB (%.0f%%), abrir (decompress+loads) %.3f s" % (
                nivel, z["comprimir"], z["tamanho"] / 1048576, 100.0 * z["tamanho"] / d["tamanho_save"], z["abrir"]))
        print("memoria do wasm      %d MB" % d["memoria_mb"])
        print("por semana (total/motor/gravar/serializar, s): " + " ".join(
            "%.2f/%.2f/%.2f/%.2f" % (s["total"], s["motor"], s["gravar"], s.get("serializar", 0)) for s in d["semanas"]))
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


main()
