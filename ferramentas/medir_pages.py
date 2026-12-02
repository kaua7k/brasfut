"""Mede o motor NO navegador (Pyodide, Web Worker), sem tocar na tela (D1: so mede).

    cd web && npm run build:pages          # gera web/dist-pages
    python ferramentas/medir_pages.py [semanas]    # padrao: 10 semanas
    python ferramentas/medir_pages.py --trocas [N] # N trocas de titulares seguidas (padrao 10), medidas na pagina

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


# 10 cliques "leves" da Escalacao (inverter dois titulares) pelo mesmo caminho da tela: o tempo de cada
# resposta, medido na pagina (ida e volta da mensagem ao worker), e o total. Depois espera o ocioso do
# worker e manda `gravar` (se o adiamento esta ligado, o save do ocioso ja saiu e esse pedido e barato).
JS_TROCAS = """(async () => {
  const w = new Worker('%s%s', {type: 'module'});
  const pend = new Map(); let n = 0;
  w.onmessage = (e) => { const m = e.data; if (m.id && pend.has(m.id)) { pend.get(m.id)(m); pend.delete(m.id) } };
  const call = (msg) => new Promise((ok) => { const id = ++n; pend.set(id, ok); w.postMessage({...msg, id}) });
  const rota = async (metodo, caminho, corpo) => { const t = performance.now(); const r = await call({tipo: 'pedido', metodo, caminho, corpo}); return [performance.now() - t, r] };
  await call({tipo: 'iniciar', base: '%s'});
  const [, novo] = await rota('POST', '/api/novo', {nome: 'Trocas', opcoes: {sem_demissao: true}, slot: 1});
  const clube = novo.corpo.clubes.find((c) => c.divisao === 'A');
  await rota('POST', '/api/clube', {id: clube.id});
  const [, painel] = await rota('GET', '/api/painel');
  const xi = painel.corpo.painel.escalacao.jogadores.map((j) => j.id);
  const tempos = [];
  const t0 = performance.now();
  for (let i = 0; i < %d; i++) {
    const [dt, r] = await rota('POST', '/api/escalacao/inverter', {a: xi[0], b: xi[1]});
    tempos.push([dt, r.status]);
  }
  const total = performance.now() - t0;
  const t1 = performance.now();
  await Promise.race([call({tipo: 'gravar'}), new Promise((r) => setTimeout(r, 3000))]);   // build antigo ignora `gravar`
  const gravar_final = performance.now() - t1;
  // o ocioso: mais 3 trocas, 5,5 s de espera SEM pedir nada e entao `gravar`: se o temporizador de 4 s do worker
  // ja gravou o save, esse pedido e quase de graca
  for (let i = 0; i < 3; i++) await rota('POST', '/api/escalacao/inverter', {a: xi[0], b: xi[1]});
  await new Promise((r) => setTimeout(r, 5500));
  const t2 = performance.now();
  await Promise.race([call({tipo: 'gravar'}), new Promise((r) => setTimeout(r, 3000))]);
  window.__trocas = {tempos, total, gravar_final, gravar_apos_ocioso: performance.now() - t2};
})()"""


def trocas(cdp, raiz, worker, n):
    cdp.ev(JS_TROCAS % (raiz, worker, raiz, n))
    fim = time.time() + 300
    while time.time() < fim:
        r = cdp.ev("window.__trocas ? JSON.stringify(window.__trocas) : null")
        if r:
            return json.loads(r)
        time.sleep(1)
    sys.exit("as trocas nao terminaram")


def main():
    modo_trocas = len(sys.argv) > 1 and sys.argv[1] == "--trocas"
    n_trocas = int(sys.argv[2]) if modo_trocas and len(sys.argv) > 2 else 10
    semanas = 10 if modo_trocas else (int(sys.argv[1]) if len(sys.argv) > 1 else 10)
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
        if modo_trocas:
            d = trocas(cdp, raiz, worker, n_trocas)
            ts = [t for t, _ in d["tempos"]]
            print("%d trocas de titulares seguidas (POST /api/escalacao/inverter), Pyodide no navegador, sem freio" % len(ts))
            print("cada clique (s): " + " ".join("%.3f" % (t / 1000) for t in ts))
            print("status: %s" % sorted({st for _, st in d["tempos"]}))
            print("total %.2f s (media %.3f s por clique); `gravar` logo depois %.3f s" % (
                d["total"] / 1000, sum(ts) / len(ts) / 1000, d["gravar_final"] / 1000))
            print("`gravar` depois de 3 trocas e 5,5 s de ocioso: %.3f s (barato = o temporizador de 4 s ja gravou)" % (
                d["gravar_apos_ocioso"] / 1000))
            return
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
        mb_json = d.get("tamanho_json", d["tamanho_save"]) / 1048576
        mb_final = d.get("tamanho_save_final", d["tamanho_save"]) / 1048576
        print("Pyodide no navegador (headless, sem freio), %d semanas, save no disco: %.2f MB ao criar, %.2f MB no fim (JSON puro: %.2f MB)" % (len(d["semanas"]), mb, mb_final, mb_json))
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
            print("zlib nivel %s         comprimir %.3f s, %.2f MB (%.0f%% do JSON), abrir (decompress+loads) %.3f s" % (
                nivel, z["comprimir"], z["tamanho"] / 1048576, 100.0 * z["tamanho"] / (mb_json * 1048576), z["abrir"]))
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
