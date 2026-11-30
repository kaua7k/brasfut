"""Capturas das telas web em varias resolucoes, e a comparacao entre duas levas.

Sobe uma copia isolada do jogo (motor, api, web/dist e uma copia do save) numa
pasta temporaria e numa porta propria, e fotografa cada tela com o Edge
headless. Nada toca o save de verdade nem o servidor que estiver aberto.

    python ferramentas/capturas.py tirar  <pasta>            # 13 telas x 5 resolucoes
    python ferramentas/capturas.py tirar  <pasta> --telas painel,elenco --res 1280x720
    python ferramentas/capturas.py tirar  <pasta> --avancar 6  # joga 6 semanas na copia antes
    python ferramentas/capturas.py tirar  <pasta> --query "?x=1"  # parametro na URL (build de teste)
    python ferramentas/capturas.py comparar <antes> <depois>  # % de pixels diferentes

So stdlib: o PNG do Edge e lido com zlib (8 bits, RGB/RGBA, sem entrelacamento).
"""

import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request
import zlib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TELAS = ["painel", "elenco", "base", "treino", "escalacao", "tabela", "copas",
         "mercado", "financas", "estadio", "infra", "noticias", "carreira"]
RESOLUCOES = ["1280x720", "1366x768", "1440x900", "1920x1080", "2560x1440"]
PORTA = int(os.environ.get("BRASFUT_PORTA", "8791"))
SEMENTE = 20261130
EDGE = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]


def _edge():
    """Chrome/Edge/Chromium: BRASFUT_NAVEGADOR, o do PATH (Linux, CI) ou o Edge do Windows."""
    pedido = os.environ.get("BRASFUT_NAVEGADOR")
    if pedido:
        return pedido
    for nome in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        achado = shutil.which(nome)
        if achado:
            return achado
    for caminho in EDGE:
        if os.path.exists(caminho):
            return caminho
    sys.exit("nenhum Chrome/Edge/Chromium achado (defina BRASFUT_NAVEGADOR)")


def flags_do_sistema():
    """O runner do CI roda sem user namespace para o sandbox do Chrome e com /dev/shm pequeno."""
    return [] if os.name == "nt" else ["--no-sandbox", "--disable-dev-shm-usage"]


def _copia_isolada():
    pasta = tempfile.mkdtemp(prefix="brasfut-cap-")
    for nome in ("brasfut.py", "dados_mundo.py", "dados_clubes.py", "server.py", "brasfut_save.json"):
        origem = os.path.join(RAIZ, nome)
        if os.path.exists(origem):
            shutil.copy2(origem, pasta)
    shutil.copytree(os.path.join(RAIZ, "api"), os.path.join(pasta, "api"),
                    ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(os.path.join(RAIZ, "web", "dist"), os.path.join(pasta, "web", "dist"))
    # o motor sorteia (propostas, lesoes...) com um Random proprio e sem semente:
    # duas levas do mesmo codigo davam telas diferentes. O lancador fixa a semente.
    with open(os.path.join(pasta, "lancador_capturas.py"), "w", encoding="utf-8") as f:
        f.write("import runpy, sys\n"
                "import brasfut\n"
                "brasfut.rng.seed(%d)\n"
                "sys.argv = ['server.py', '--sem-abrir']\n"
                "runpy.run_path('server.py', run_name='__main__')\n" % SEMENTE)
    return pasta


def _esperar_servidor(url, limite=30.0):
    fim = time.time() + limite
    while time.time() < fim:
        try:
            urllib.request.urlopen(url + "api/estado", timeout=2).read()
            return
        except Exception:
            time.sleep(0.3)
    sys.exit("o servidor da copia nao subiu em %.0fs" % limite)


def _post(url, caminho, corpo):
    pedido = urllib.request.Request(url + caminho, data=json.dumps(corpo).encode("utf-8"),
                                    method="POST", headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(pedido, timeout=300).read() or b"{}")


def abrir_carreira(url):
    """Deixa o servidor da copia com uma carreira aberta, com ou sem save.

    Com save (a maquina do Kaua) abre o save da copia. Sem save (worktree novo,
    CI) cria uma carreira: o sorteio e semeado pelo lancador, entao o clube de
    maior reputacao da primeira liga e sempre o mesmo e duas levas batem."""
    jogo = json.loads(urllib.request.urlopen(url + "api/estado", timeout=10).read())["jogo"]
    if jogo == "pronto":
        return
    if jogo == "tem_save":
        _post(url, "api/abrir", {})
        return
    clubes = _post(url, "api/novo", {"nome": "QA", "opcoes": {}, "slot": 1})["clubes"]
    _post(url, "api/clube", {"id": clubes[0]["id"]})


# espera real (ms) de cada tentativa: a maquina carregada (outros agentes, build)
# atrasava o Edge e a foto saia com a Abertura ou em branco
ESPERAS = [12000, 25000, 40000]


# o Edge headless nao abre janela menor que ~500 px de largura: o --screenshot
# de 390x844 saia recortado na direita. Abaixo disto a foto vai pelo CDP, com
# o viewport emulado de verdade (cdp_min.py), e a rolagem horizontal e medida
LARGURA_MINIMA_JANELA = 500
PRONTA = ("!!document.querySelector('header.topo') && document.readyState=='complete' && "
          "!/abrindo o jogo/.test(document.body.innerText)")
ROLAGEM_HORIZONTAL = {}  # arquivo -> px de rolagem horizontal da pagina (so nas fotos moveis)


def _foto_movel(edge, url, arquivo, w, h, espera, pronta):
    """Foto com viewport de celular emulado (mobile, 1x). `pronta` e o JS que
    diz que a tela desenhou; sem ele o Edge fotografava a Abertura de passagem."""
    import cdp_min
    if os.path.exists(arquivo):
        os.remove(arquivo)
    perfil = tempfile.mkdtemp(prefix="brasfut-edge-")
    porta = PORTA + 100
    proc = subprocess.Popen([edge, "--headless=new", "--disable-gpu", "--remote-debugging-port=%d" % porta,
                             "--remote-allow-origins=*", "--user-data-dir=" + perfil, "about:blank"]
                            + flags_do_sistema(),
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    cdp = None
    try:
        cdp = cdp_min.conectar(porta)
        cdp.call("Page.enable")
        cdp.viewport(int(w), int(h), True)
        cdp.call("Page.navigate", url=url)
        cdp.esperar(pronta, espera / 1000.0)
        time.sleep(1.0)  # fontes e layout assentam
        ROLAGEM_HORIZONTAL[arquivo] = cdp.ev(
            "Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - innerWidth")
        with open(arquivo, "wb") as f:
            f.write(cdp.foto())
    except Exception as e:
        print("  CDP falhou: %s" % e)
    finally:
        if cdp:
            cdp.fechar()
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        shutil.rmtree(perfil, ignore_errors=True)
    return os.path.exists(arquivo)


def _foto(edge, url, arquivo, w, h, espera, pronta=PRONTA):
    """Uma foto; True se o arquivo saiu. O --timeout corta a espera quando a
    pagina nunca fica ociosa (a Escalacao tem animacao infinita e segurava o
    Edge para sempre)."""
    if int(w) < LARGURA_MINIMA_JANELA:
        return _foto_movel(edge, url, arquivo, w, h, espera, pronta)
    if os.path.exists(arquivo):
        os.remove(arquivo)
    perfil = tempfile.mkdtemp(prefix="brasfut-edge-")
    try:
        subprocess.run([edge, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                        "--user-data-dir=" + perfil, "--window-size=%s,%s" % (w, h),
                        "--virtual-time-budget=6000", "--timeout=%d" % espera,
                        "--screenshot=" + arquivo, url],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=espera / 1000 + 60)
    except subprocess.TimeoutExpired:
        pass
    # o Edge escreve o arquivo um pouco depois de sair
    for _ in range(50):
        if os.path.exists(arquivo):
            break
        time.sleep(0.1)
    shutil.rmtree(perfil, ignore_errors=True)
    return os.path.exists(arquivo)


def _grade(caminho, colunas=24, linhas=14):
    """Cor media de uma grade sobre a captura: impressao digital barata."""
    largura, altura, bpp, rows = ler_png(caminho)
    celulas = []
    for j in range(linhas):
        y0, y1 = j * altura // linhas, (j + 1) * altura // linhas
        for i in range(colunas):
            x0, x1 = i * largura // colunas, (i + 1) * largura // colunas
            soma, n = [0, 0, 0], 0
            for y in range(y0, y1, max(1, (y1 - y0) // 4)):
                linha = rows[y]
                for x in range(x0, x1, max(1, (x1 - x0) // 4)):
                    for c in range(3):
                        soma[c] += linha[x * bpp + c]
                    n += 1
            celulas.append(tuple(v / max(n, 1) for v in soma))
    return celulas


def _distancia(a, b):
    """Diferenca media por canal (0 a 255) entre duas grades."""
    return sum(abs(x - y) for ca, cb in zip(a, b) for x, y in zip(ca, cb)) / (3.0 * len(a))


def _defeito(arquivo, abertura):
    """Por que a captura nao serve ('' se serve): em branco ou a Abertura."""
    grade = _grade(arquivo)
    if len(set(tuple(int(v) // 12 for v in c) for c in grade)) <= 3:
        return "em branco"
    if abertura is not None and _distancia(grade, abertura) < 6:
        return "saiu a Abertura"
    return ""


def _foto_confiavel(edge, url, arquivo, w, h, abertura):
    """Tira a foto e repete, com mais espera, se sair em branco ou a Abertura."""
    defeito = "sem arquivo"
    for espera in ESPERAS:
        if _foto(edge, url, arquivo, w, h, espera):
            defeito = _defeito(arquivo, abertura)
            if not defeito:
                return ""
        print("  tentativa com %ds: %s, repetindo" % (espera // 1000, defeito))
    return defeito


def tirar(destino, telas, resolucoes, avancar=0, query=""):
    os.makedirs(destino, exist_ok=True)
    edge = _edge()
    pasta = _copia_isolada()
    env = dict(os.environ, BRASFUT_PORTA=str(PORTA))
    servidor = subprocess.Popen([sys.executable, "lancador_capturas.py"], cwd=pasta, env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = "http://127.0.0.1:%d/" % PORTA
    try:
        _esperar_servidor(url)
        # a Abertura de cada resolucao, antes de abrir a carreira: e o que o
        # Edge fotografa quando a captura sai antes da tela carregar
        abertura = {}
        for res in resolucoes:
            w, h = res.split("x")
            ref = os.path.join(tempfile.gettempdir(), "brasfut-abertura-%s.png" % res)
            if _foto(edge, url + query, ref, w, h, ESPERAS[1], "!!document.querySelector('.ab-titulo')"):
                abertura[res] = _grade(ref)
            if os.path.exists(ref):
                os.remove(ref)
        # sem isto toda captura para no menu principal: abrir e decisao do usuario
        abrir_carreira(url)
        # a copia joga semanas antes da foto (cartao da partida, historico...);
        # confirmar pula aviso de virada e de time quebrado
        for _ in range(avancar):
            r = _post(url, "api/avancar", {"confirmar": True, "leve": True})
            if r.get("pendencia"):
                break
        for res in resolucoes:
            w, h = res.split("x")
            for tela in telas:
                arquivo = os.path.abspath(os.path.join(destino, "%s-%s.png" % (tela, res)))
                defeito = _foto_confiavel(edge, url + query + "#" + tela, arquivo, w, h, abertura.get(res))
                rolagem = ROLAGEM_HORIZONTAL.get(arquivo, 0)
                aviso = " ROLAGEM HORIZONTAL de %dpx" % rolagem if rolagem and rolagem > 0 else ""
                print("%-10s %-9s %s%s" % (tela, res, "ok" if not defeito else "FALHOU (%s)" % defeito, aviso))
    finally:
        servidor.terminate()
        servidor.wait(timeout=10)
        shutil.rmtree(pasta, ignore_errors=True)


def ler_png(caminho):
    """(largura, altura, bytes por pixel, linhas desfiltradas)."""
    with open(caminho, "rb") as f:
        dados = f.read()
    if dados[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("nao e PNG: %s" % caminho)
    pos, idat = 8, []
    largura = altura = bpp = 0
    while pos < len(dados):
        n, tipo = struct.unpack(">I4s", dados[pos:pos + 8])
        corpo = dados[pos + 8:pos + 8 + n]
        if tipo == b"IHDR":
            largura, altura, prof, cor, _, _, entrelacado = struct.unpack(">IIBBBBB", corpo)
            if prof != 8 or cor not in (2, 6) or entrelacado:
                raise ValueError("PNG fora do formato do Edge: %s" % caminho)
            bpp = 3 if cor == 2 else 4
        elif tipo == b"IDAT":
            idat.append(corpo)
        pos += 12 + n
    cru = zlib.decompress(b"".join(idat))
    passo = largura * bpp
    linhas, anterior = [], bytearray(passo)
    for y in range(altura):
        ini = y * (passo + 1)
        filtro, linha = cru[ini], bytearray(cru[ini + 1:ini + 1 + passo])
        for x in range(passo):
            a = linha[x - bpp] if x >= bpp else 0
            b = anterior[x]
            c = anterior[x - bpp] if x >= bpp else 0
            if filtro == 1:
                linha[x] = (linha[x] + a) & 255
            elif filtro == 2:
                linha[x] = (linha[x] + b) & 255
            elif filtro == 3:
                linha[x] = (linha[x] + (a + b) // 2) & 255
            elif filtro == 4:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pred = a if pa <= pb and pa <= pc else (b if pb <= pc else c)
                linha[x] = (linha[x] + pred) & 255
        linhas.append(bytes(linha))
        anterior = linha
    return largura, altura, bpp, linhas


def diferenca(a, b):
    """Fracao de pixels diferentes (1.0 se o tamanho mudou)."""
    la, aa, bpa, pa = ler_png(a)
    lb, ab, bpb, pb = ler_png(b)
    if (la, aa) != (lb, ab):
        return 1.0
    diferentes = 0
    for ya, yb in zip(pa, pb):
        if ya == yb:
            continue
        for x in range(la):
            if ya[x * bpa:x * bpa + 3] != yb[x * bpb:x * bpb + 3]:
                diferentes += 1
    return diferentes / float(la * aa)


def comparar(antes, depois):
    nomes = sorted(n for n in os.listdir(antes) if n.endswith(".png"))
    for nome in nomes:
        outro = os.path.join(depois, nome)
        if not os.path.exists(outro):
            print("%-28s sem par" % nome)
            continue
        d = diferenca(os.path.join(antes, nome), outro)
        print("%-28s %6.2f%%" % (nome, d * 100))


def main(args):
    if len(args) >= 2 and args[0] == "tirar":
        telas, res = TELAS, RESOLUCOES
        if "--telas" in args:
            telas = args[args.index("--telas") + 1].split(",")
        if "--res" in args:
            res = args[args.index("--res") + 1].split(",")
        avancar = int(args[args.index("--avancar") + 1]) if "--avancar" in args else 0
        query = args[args.index("--query") + 1] if "--query" in args else ""
        tirar(args[1], telas, res, avancar, query)
    elif len(args) == 3 and args[0] == "comparar":
        comparar(args[1], args[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
