# -*- coding: utf-8 -*-
"""Decisao de "a captura serve?" do ferramentas/capturas.py (_defeito).

A leva de capturas nao pode cair por causa de uma foto ruim: arquivo vazio ou
que nao e PNG (o navegador caiu no meio) vira defeito e a foto e repetida; foto
em branco continua sendo defeito; foto com conteudo passa. Sem navegador, sem
rede e sem `apoio`: nao toca no motor nem no save.
"""

import os
import socket
import struct
import sys
import tempfile
import unittest
import zlib

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))
import capturas  # noqa: E402


def _png(caminho, largura, altura, cor_do_pixel):
    """PNG RGB de 8 bits, sem entrelacamento (o que o ler_png entende)."""
    linhas = b""
    for y in range(altura):
        linhas += b"\x00" + b"".join(bytes(cor_do_pixel(x, y)) for x in range(largura))

    def bloco(tipo, dados):
        corpo = tipo + dados
        return struct.pack(">I", len(dados)) + corpo + struct.pack(">I", zlib.crc32(corpo) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", largura, altura, 8, 2, 0, 0, 0)
    with open(caminho, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", ihdr) + bloco(b"IDAT", zlib.compress(linhas)) + bloco(b"IEND", b""))


class TestDefeitoDaCaptura(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="brasfut-test-capturas-")
        self.addCleanup(lambda: __import__("shutil").rmtree(self.pasta, ignore_errors=True))

    def caminho(self, nome):
        return os.path.join(self.pasta, nome)

    def test_arquivo_vazio_e_defeito_e_nao_derruba(self):
        caminho = self.caminho("vazio.png")
        open(caminho, "wb").close()
        self.assertEqual(capturas._defeito(caminho), "arquivo de imagem invalido")

    def test_arquivo_que_nao_e_png_e_defeito(self):
        caminho = self.caminho("texto.png")
        with open(caminho, "wb") as f:
            f.write(b"isto nao e um PNG")
        self.assertEqual(capturas._defeito(caminho), "arquivo de imagem invalido")

    def test_arquivo_que_nao_existe_e_defeito(self):
        self.assertEqual(capturas._defeito(self.caminho("nao-existe.png")), "arquivo de imagem invalido")

    def test_foto_em_branco_e_defeito(self):
        caminho = self.caminho("branco.png")
        _png(caminho, 96, 56, lambda x, y: (10, 14, 20))
        self.assertEqual(capturas._defeito(caminho), "em branco")

    def test_foto_com_conteudo_serve(self):
        caminho = self.caminho("tela.png")
        _png(caminho, 96, 56, lambda x, y: ((x * 7) % 256, (y * 13) % 256, ((x + y) * 5) % 256))
        self.assertEqual(capturas._defeito(caminho), "")


class TestPortaLivre(unittest.TestCase):
    """Duas execucoes das ferramentas na mesma maquina (dois agentes, ou voce e o CI local)
    nao podem brigar pela mesma porta: sem BRASFUT_PORTA cada uma pede uma livre."""

    def test_devolve_uma_porta_que_da_para_ligar(self):
        porta = capturas.porta_livre()
        self.assertGreater(porta, 1023)
        with socket.socket() as soquete:
            soquete.bind(("127.0.0.1", porta))

    def test_nao_devolve_a_porta_que_esta_ocupada(self):
        with socket.socket() as ocupada:
            ocupada.bind(("127.0.0.1", 0))
            ocupada.listen(1)
            self.assertNotEqual(capturas.porta_livre(), ocupada.getsockname()[1])

    def test_as_tres_ferramentas_nao_tem_porta_fixa(self):
        for nome in ("capturas.py", "fumaca_telas.py", "interacao_casca.py"):
            texto = open(os.path.join(RAIZ, "ferramentas", nome), encoding="utf-8").read()
            for fixa in ("8791", "8792", "8796", "9333"):
                self.assertNotIn(fixa, texto, "%s ainda cita a porta fixa %s" % (nome, fixa))


if __name__ == "__main__":
    unittest.main()
