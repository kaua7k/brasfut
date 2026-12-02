# -*- coding: utf-8 -*-
"""Abrir mais rapido no celular (D2): o build manda um .pyc ao lado de cada .py (api/boot.py abre o motor).
O .pyc e so um atalho: corrompido, cortado, vazio, de outro formato ou velho em relacao ao fonte, o jogo tem que
abrir do mesmo jeito (pelo .py) e com o codigo do .py de hoje. Cada caso roda num subprocesso com uma copia
do motor numa pasta temporaria, com o Python de quem roda os testes (o .pyc e gerado por ele)."""

import json
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
import importlib.util

import apoio

RAIZ = apoio.RAIZ
SEM_PYC = {"api/__init__.py", "api/boot.py"}

SCRIPT = """
import json, os, sys
pasta, save = sys.argv[1], sys.argv[2]
sys.path.insert(0, pasta)
sys.dont_write_bytecode = True
from api import boot
nav = boot.abrir(save)
r = json.loads(nav.pedido("GET", "/api/estado", None))
import brasfut
print(json.dumps({"status": r["status"], "marca": getattr(brasfut, "MARCA_TESTE", None),
                  "pycache": os.path.isdir(os.path.join(pasta, "__pycache__")),
                  "api_pycache": os.path.isdir(os.path.join(pasta, "api", "__pycache__"))}))
"""


def _arquivos():
    out = ["brasfut.py", "dados_mundo.py", "dados_clubes.py"]
    out += ["api/" + n for n in sorted(os.listdir(os.path.join(RAIZ, "api"))) if n.endswith(".py")]
    return out


class TestAbrirComPyc(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="brasfut-boot-", dir=apoio.TMP)
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.motor = os.path.join(self.pasta, "motor")
        self.save = os.path.join(self.pasta, "save")
        os.makedirs(self.save)
        for rel in _arquivos():
            destino = os.path.join(self.motor, *rel.split("/"))
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            shutil.copy2(os.path.join(RAIZ, *rel.split("/")), destino)
            if rel in SEM_PYC:
                continue
            py_compile.compile(destino, cfile=importlib.util.cache_from_source(destino), doraise=True,
                               invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)

    def pyc(self, rel):
        return importlib.util.cache_from_source(os.path.join(self.motor, *rel.split("/")))

    def abrir(self):
        r = subprocess.run([sys.executable, "-I", "-c", SCRIPT, self.motor, self.save],
                           capture_output=True, text=True, timeout=180)
        self.assertEqual(r.returncode, 0, r.stderr[-1500:])
        return json.loads(r.stdout.strip().splitlines()[-1])

    def test_com_pyc_validos_abre_e_os_pyc_ficam(self):
        r = self.abrir()
        self.assertEqual(r["status"], 200)
        self.assertTrue(r["pycache"] and r["api_pycache"], "os .pyc validos foram apagados sem necessidade")

    def test_pyc_cortado_no_corpo_abre_pelo_py_e_apaga_os_pyc(self):
        # cabecalho valido (16 bytes) e corpo cortado: o import levanta EOFError, nao cai sozinho no .py
        p = self.pyc("brasfut.py")
        with open(p, "rb") as f:
            dados = f.read()
        with open(p, "wb") as f:
            f.write(dados[:120])
        r = self.abrir()
        self.assertEqual(r["status"], 200)
        self.assertFalse(r["pycache"] or r["api_pycache"], "o fallback nao apagou os .pyc ruins")

    def test_pyc_cortado_de_um_modulo_da_api_tambem_abre(self):
        p = self.pyc("api/dto.py")
        with open(p, "rb") as f:
            dados = f.read()
        with open(p, "wb") as f:
            f.write(dados[:200])
        self.assertEqual(self.abrir()["status"], 200)

    def test_pyc_vazio_abre(self):
        with open(self.pyc("brasfut.py"), "wb"):
            pass
        self.assertEqual(self.abrir()["status"], 200)

    def test_pyc_de_outro_formato_e_ignorado_pelo_python(self):
        # outra versao do Python = outro numero magico: o Python ignora e usa o .py sem nem falhar o import
        p = self.pyc("brasfut.py")
        with open(p, "rb") as f:
            dados = bytearray(f.read())
        dados[:4] = b"\x00\x00\x00\x00"
        with open(p, "wb") as f:
            f.write(bytes(dados))
        self.assertEqual(self.abrir()["status"], 200)

    def test_pyc_velho_em_relacao_ao_fonte_vira_recompilacao(self):
        # CHECKED_HASH: o fonte mudou depois do .pyc: vale o .py de hoje, nunca o codigo velho do .pyc
        with open(os.path.join(self.motor, "brasfut.py"), "a", encoding="utf-8") as f:
            f.write("\nMARCA_TESTE = 7\n")
        r = self.abrir()
        self.assertEqual(r["status"], 200)
        self.assertEqual(r["marca"], 7, "usou o codigo velho do .pyc")

    def test_sem_nenhum_pyc_abre(self):
        for pasta, nomes, _ in os.walk(self.motor):
            if "__pycache__" in nomes:
                shutil.rmtree(os.path.join(pasta, "__pycache__"))
        self.assertEqual(self.abrir()["status"], 200)


if __name__ == "__main__":
    unittest.main()
