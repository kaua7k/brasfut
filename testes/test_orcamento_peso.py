# -*- coding: utf-8 -*-
"""Orcamento de peso da web (ferramentas/orcamento_peso.py).

O CI roda o script depois do `npm run build`; aqui ele roda contra o
web/dist VERSIONADO, para a suite pegar o mesmo estouro antes da PR. Dois
lados: com o web/orcamento.json real tem de passar (codigo 0) e com um limite
minusculo tem de falhar (codigo 1) - sem o segundo, um script que sempre
devolve 0 passaria no primeiro e o orcamento viraria enfeite.

Nao importa `apoio`: nao toca no motor nem no save, so le web/dist.
"""

import json
import os
import subprocess
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(RAIZ, "ferramentas", "orcamento_peso.py")
DIST = os.path.join(RAIZ, "web", "dist")
ORCAMENTO = os.path.join(RAIZ, "web", "orcamento.json")


def rodar(*args):
    return subprocess.run([sys.executable, SCRIPT] + list(args), cwd=RAIZ,
                          capture_output=True, text=True, encoding="utf-8", timeout=60)


@unittest.skipUnless(os.path.isdir(os.path.join(DIST, "assets")),
                     "web/dist nao existe: rode 'cd web && npm run build'")
class OrcamentoDePeso(unittest.TestCase):

    def test_orcamento_real_passa(self):
        r = rodar()
        self.assertEqual(r.returncode, 0, "web/dist passou do web/orcamento.json:\n" + r.stdout + r.stderr)
        self.assertNotIn("ESTOUROU", r.stdout)

    def test_limite_minusculo_de_js_falha(self):
        r = rodar("--limite-js", "1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ESTOUROU", r.stdout)

    def test_limite_minusculo_de_css_falha(self):
        r = rodar("--limite-css", "1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ESTOUROU", r.stdout)

    def test_limite_minusculo_da_entrada_falha(self):
        # com as telas em React.lazy, o que protege a entrada de uma tela
        # voltar a ser importada direto no App e este limite proprio
        r = rodar("--limite-entrada", "1")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ESTOUROU", r.stdout)

    def test_orcamento_json_tem_os_tres_limites(self):
        with open(ORCAMENTO, encoding="utf-8") as f:
            orc = json.load(f)
        for chave in ("js_kb", "css_kb", "entrada_kb"):
            self.assertIn(chave, orc)
            self.assertGreater(float(orc[chave]), 0)


if __name__ == "__main__":
    unittest.main()
