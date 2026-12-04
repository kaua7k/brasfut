"""Teste de fumaca das telas da web: cada tela abre e desenha de verdade.

Sobe uma copia isolada do jogo (a mesma do capturas.py: motor, api, web/dist,
sorteio semeado; sem save cria uma carreira nova) e abre cada uma das 17 telas
no Chrome/Edge headless, com --dump-dom. Uma tela passa quando o DOM final
mostra texto que so ela tem: o servidor entrega os dados da tela, e pelo menos
um texto desses aparece no DOM da propria tela e em nenhuma das outras. Assim
o teste nao depende de classe CSS nem do desenho da casca (menu, abas, topo).

Pega o que o `npm run build` nao pega: chunk do React.lazy que nao carrega
(404 depois de um deploy, import quebrado), tela que lanca erro ao desenhar
(a arvore do React some) e a mensagem "Nao deu para carregar esta tela".

    python ferramentas/fumaca_telas.py                  # as 17 telas
    python ferramentas/fumaca_telas.py --telas painel,elenco
    python ferramentas/fumaca_telas.py --salvar pasta   # guarda o DOM de cada tela

Porta: BRASFUT_PORTA (padrao: uma livre). Navegador: BRASFUT_NAVEGADOR, ou o Chrome/
Edge/Chromium que achar. Sai com 1 se alguma tela falhar. So stdlib.
"""

import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import capturas  # noqa: E402  (lancador isolado, abrir_carreira, _post)

PORTA = int(os.environ.get("BRASFUT_PORTA") or capturas.porta_livre())
# virtual-time-budget corre o relogio da pagina sem esperar o de verdade; o
# limite real e so a rede de seguranca para um navegador que nao volta
ORCAMENTO_VIRTUAL = 10000
LIMITE_REAL = 90

# id do hash -> rota da API que entrega os dados da tela (a mesma que o front chama)
ROTAS = [
    ("painel", "api/painel"),
    ("calendario", "api/calendario"),
    ("noticias", "api/noticias"),
    ("elenco", "api/elenco"),
    ("escalacao", "api/escalacao"),
    ("treino", "api/treino"),
    ("base", "api/base"),
    ("mercado", "api/mercado"),
    ("tabela", "api/tabela"),
    ("copas", "api/competicoes"),
    ("estatisticas", "api/estatisticas"),
    ("financas", "api/financas"),
    ("estadio", "api/estadio"),
    ("infra", "api/infra"),
    ("clube", "api/clube/ficha"),
    ("carreira", "api/carreira"),
]
ERRO_DE_CHUNK = "Não deu para carregar esta tela"
MIN_TEXTO = 10


def achar_navegador():
    pedido = os.environ.get("BRASFUT_NAVEGADOR")
    if pedido:
        return pedido
    for nome in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        achado = shutil.which(nome)
        if achado:
            return achado
    fixos = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for caminho in fixos:
        if os.path.exists(caminho):
            return caminho
    sys.exit("nenhum Chrome/Edge/Chromium achado (defina BRASFUT_NAVEGADOR)")


def _encerrar(proc):
    """Mata o navegador e os filhos (renderizador, gpu) que sobram."""
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            import signal
            os.killpg(proc.pid, signal.SIGKILL)
    except Exception:
        proc.kill()


def dump_dom(navegador, url):
    """O DOM final da pagina depois de rodar o relogio virtual."""
    perfil = tempfile.mkdtemp(prefix="brasfut-fumaca-")
    args = [navegador, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
            "--user-data-dir=" + perfil, "--virtual-time-budget=%d" % ORCAMENTO_VIRTUAL,
            "--dump-dom"]
    if os.name != "nt":
        # o runner do CI roda sem user namespace para o sandbox do Chrome
        args += ["--no-sandbox", "--disable-dev-shm-usage"]
    args.append(url)
    kwargs = {} if os.name == "nt" else {"start_new_session": True}
    proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **kwargs)
    try:
        saida, _ = proc.communicate(timeout=LIMITE_REAL)
        return saida.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        _encerrar(proc)
        proc.communicate()
        return None
    finally:
        _encerrar(proc)
        shutil.rmtree(perfil, ignore_errors=True)


def texto_do_dom(dom):
    """So o texto visivel do <body>: sem script, estilo, tags nem atributos."""
    corpo = re.split(r"<body\b[^>]*>", dom, maxsplit=1)[-1]
    corpo = re.sub(r"<(script|style)\b.*?</\1>", " ", corpo, flags=re.S | re.I)
    corpo = re.sub(r"<[^>]+>", " ", corpo)
    return normalizar(html.unescape(corpo))


def normalizar(texto):
    return " ".join(texto.split())


def _strings(valor, saida):
    if isinstance(valor, str):
        saida.append(valor)
    elif isinstance(valor, dict):
        for v in valor.values():
            _strings(v, saida)
    elif isinstance(valor, list):
        for v in valor:
            _strings(v, saida)


def textos_da_tela(url, rota):
    """Os textos que o servidor entrega para a tela, fora o cabecalho (a casca
    tambem o desenha, entao ele nao diz nada sobre a tela)."""
    try:
        dados = json.loads(urllib.request.urlopen(url + rota, timeout=60).read())
    except Exception:
        dados = capturas._post(url, rota, {})
    miolo = dados.get("tela") or dados.get("painel") or dados
    miolo = {k: v for k, v in miolo.items() if k != "cabecalho"}
    textos = []
    _strings(miolo, textos)
    vistos, unicos = set(), []
    for t in textos:
        t = normalizar(t)
        if len(t) >= MIN_TEXTO and t not in vistos:
            vistos.add(t)
            unicos.append(t)
    return unicos


def avaliar(doms, textos):
    """{tela: (ok, motivo)}. doms: id -> texto visivel (None = navegador travou)."""
    resultado = {}
    for tela, visivel in doms.items():
        if visivel is None:
            resultado[tela] = (False, "o navegador nao terminou em %ds" % LIMITE_REAL)
            continue
        if ERRO_DE_CHUNK in visivel:
            resultado[tela] = (False, "mensagem de chunk que nao carregou: %r" % ERRO_DE_CHUNK)
            continue
        outros = [v for t, v in doms.items() if t != tela and v]
        proprios = [t for t in textos.get(tela, []) if t in visivel]
        so_meus = [t for t in proprios if not any(t in o for o in outros)]
        if so_meus:
            resultado[tela] = (True, so_meus[0][:60])
        elif proprios:
            resultado[tela] = (False, "so aparece texto que outra tela tambem mostra (%d); sem marcador proprio"
                               % len(proprios))
        else:
            resultado[tela] = (False, "nenhum texto da tela no DOM (%d chars de texto): nao desenhou"
                               % len(visivel))
    return resultado


def conferir_abertura(visivel):
    if visivel is None:
        return False, "o navegador nao terminou em %ds" % LIMITE_REAL
    if ERRO_DE_CHUNK in visivel:
        return False, "mensagem de chunk que nao carregou"
    if "abrindo o jogo" in visivel:
        return False, "ficou em 'abrindo o jogo...': a Abertura nao desenhou"
    if "BRASFUT" not in visivel:
        return False, "sem o titulo BRASFUT da Abertura"
    return True, "BRASFUT"


def fumaca(telas, salvar=None):
    navegador = achar_navegador()
    pasta = capturas._copia_isolada()
    env = dict(os.environ, BRASFUT_PORTA=str(PORTA))
    servidor = subprocess.Popen([sys.executable, "lancador_capturas.py"], cwd=pasta, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = "http://127.0.0.1:%d/" % PORTA
    capturas_dom = {}

    def guardar(nome, dom):
        if salvar and dom is not None:
            os.makedirs(salvar, exist_ok=True)
            with open(os.path.join(salvar, nome + ".html"), "w", encoding="utf-8") as f:
                f.write(dom)

    try:
        capturas._esperar_servidor(url)
        # 1) a Abertura: o servidor sem carreira aberta (com ou sem save)
        dom = dump_dom(navegador, url)
        guardar("abertura", dom)
        abertura = conferir_abertura(texto_do_dom(dom) if dom is not None else None)
        # 2) as 16 telas do jogo, com a carreira aberta
        capturas.abrir_carreira(url)
        textos = {}
        for tela, rota in ROTAS:
            if tela not in telas:
                continue
            textos[tela] = textos_da_tela(url, rota)
            dom = dump_dom(navegador, url + "#" + tela)
            guardar(tela, dom)
            capturas_dom[tela] = texto_do_dom(dom) if dom is not None else None
    finally:
        servidor.terminate()
        servidor.wait(timeout=10)
        shutil.rmtree(pasta, ignore_errors=True)
    return abertura, avaliar(capturas_dom, textos)


def main(args):
    # o texto do jogo tem acento e simbolos; o console do Windows nao e UTF-8
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    telas = [t for t, _ in ROTAS]
    if "--telas" in args:
        telas = args[args.index("--telas") + 1].split(",")
        desconhecidas = [t for t in telas if t not in dict(ROTAS)]
        if desconhecidas:
            sys.exit("tela desconhecida: %s (validas: %s)" % (", ".join(desconhecidas), ", ".join(t for t, _ in ROTAS)))
    salvar = args[args.index("--salvar") + 1] if "--salvar" in args else None
    inicio = time.time()
    abertura, resultado = fumaca(telas, salvar)
    falhas = 0
    linhas = [("abertura",) + abertura] + [(t,) + r for t, r in resultado.items()]
    for tela, ok, motivo in linhas:
        print("%-13s %-5s %s" % (tela, "ok" if ok else "FALHOU", motivo))
        falhas += 0 if ok else 1
    print("%d de %d telas desenharam (%.0fs)" % (len(linhas) - falhas, len(linhas), time.time() - inicio))
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
