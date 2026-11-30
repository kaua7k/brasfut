"""Cliente minimo do Chrome DevTools Protocol, so stdlib (socket + WebSocket na mao).

Existe porque o `--screenshot` do Chrome/Edge headless tem largura minima de
janela (~500 px) e recorta a foto de um celular de 390 px; com o CDP da para
emular o viewport de verdade (Emulation.setDeviceMetricsOverride) e tambem
rodar JS na pagina e apertar teclas. Usado pelo capturas.py e pelo
interacao_casca.py.

    cdp = conectar(porta)             # depois de abrir o navegador com --remote-debugging-port
    cdp.call("Page.navigate", url=...)
    cdp.ev("document.title")
    cdp.esperar("document.readyState=='complete'", limite=20)
    png = cdp.foto()
"""

import base64
import json
import os
import socket
import struct
import time
import urllib.request


class _WebSocket:
    def __init__(self, url):
        _, resto = url.split("://")
        hp, caminho = resto.split("/", 1)
        host, porta = hp.split(":")
        self.s = socket.create_connection((host, int(porta)), timeout=60)
        chave = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /%s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                        "Sec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n\r\n" % (caminho, hp, chave)).encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.s.recv(4096)
        self.resto = buf.split(b"\r\n\r\n", 1)[1]

    def _ler(self, n):
        while len(self.resto) < n:
            pedaco = self.s.recv(65536)
            if not pedaco:
                raise ConnectionError("o navegador fechou a conexao do CDP")
            self.resto += pedaco
        dados, self.resto = self.resto[:n], self.resto[n:]
        return dados

    def enviar(self, texto):
        d = texto.encode()
        cab = bytearray([0x81])
        if len(d) < 126:
            cab.append(0x80 | len(d))
        elif len(d) < 65536:
            cab += bytes([0x80 | 126]) + struct.pack(">H", len(d))
        else:
            cab += bytes([0x80 | 127]) + struct.pack(">Q", len(d))
        mascara = os.urandom(4)
        self.s.sendall(bytes(cab) + mascara + bytes(b ^ mascara[i % 4] for i, b in enumerate(d)))

    def receber(self):
        partes = b""
        while True:
            b0, b1 = self._ler(2)
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._ler(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._ler(8))[0]
            corpo = self._ler(n)
            if b0 & 0x0F == 9:  # ping
                continue
            partes += corpo
            if b0 & 0x80:
                return partes.decode("utf-8", "replace")

    def fechar(self):
        try:
            self.s.close()
        except OSError:
            pass


class CDP:
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    def call(self, metodo, **params):
        self.n += 1
        self.ws.enviar(json.dumps({"id": self.n, "method": metodo, "params": params}))
        while True:
            r = json.loads(self.ws.receber())
            if r.get("id") == self.n:
                if "error" in r:
                    raise RuntimeError("%s: %s" % (metodo, r["error"]))
                return r.get("result", {})

    def ev(self, js):
        r = self.call("Runtime.evaluate", expression=js, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError("js: " + json.dumps(r["exceptionDetails"])[:300])
        return r["result"].get("value")

    def esperar(self, js, limite=25.0, passo=0.25):
        """Repete o JS ate ele devolver algo verdadeiro; None se o limite estourar."""
        fim = time.time() + limite
        while time.time() < fim:
            try:
                v = self.ev(js)
            except RuntimeError:
                v = None
            if v:
                return v
            time.sleep(passo)
        return None

    def foto(self):
        return base64.b64decode(self.call("Page.captureScreenshot", format="png")["data"])

    def tecla(self, key, code=None, vk=0, mods=0, texto=None, pausa=0.4):
        """Aperta e solta uma tecla de verdade (Input.dispatchKeyEvent).
        mods: Alt=1, Ctrl=2, Meta=4, Shift=8."""
        base = dict(key=key, code=code or key, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk, modifiers=mods)
        t = texto if texto is not None else (key if len(key) == 1 else None)
        if t and not (mods & 6):
            self.call("Input.dispatchKeyEvent", type="keyDown", text=t, **base)
        else:
            self.call("Input.dispatchKeyEvent", type="rawKeyDown", **base)
        self.call("Input.dispatchKeyEvent", type="keyUp", **base)
        time.sleep(pausa)

    def letra(self, ch, mods=0):
        self.tecla(ch, "Key" + ch.upper(), ord(ch.upper()), mods)

    def espaco(self, mods=0):
        self.tecla(" ", "Space", 32, mods, texto=" ")

    def clique(self, x, y):
        """Clique de mouse de verdade (o foco sai do botao, como com o dedo)."""
        for tipo in ("mouseMoved", "mousePressed", "mouseReleased"):
            self.call("Input.dispatchMouseEvent", type=tipo, x=x, y=y, button="left",
                      clickCount=0 if tipo == "mouseMoved" else 1)
        time.sleep(0.4)

    def viewport(self, largura, altura, movel):
        self.call("Emulation.setDeviceMetricsOverride", width=largura, height=altura,
                  deviceScaleFactor=1, mobile=movel)

    def fechar(self):
        self.ws.fechar()


def conectar(porta, tentativas=60):
    """Liga na primeira aba do navegador aberto com --remote-debugging-port=<porta>."""
    ultimo = None
    for _ in range(tentativas):
        try:
            abas = json.loads(urllib.request.urlopen("http://127.0.0.1:%d/json/list" % porta, timeout=2).read())
            pagina = [a for a in abas if a["type"] == "page"][0]
            return CDP(_WebSocket(pagina["webSocketDebuggerUrl"]))
        except Exception as e:  # o navegador ainda esta subindo
            ultimo = e
            time.sleep(0.5)
    raise RuntimeError("nao consegui ligar no CDP da porta %d: %s" % (porta, ultimo))
