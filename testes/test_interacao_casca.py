# -*- coding: utf-8 -*-
"""Pecas do roteiro ferramentas/interacao_casca.py que nao precisam de navegador.

O roteiro e um verificador: se ele reprova por uma pagina meio carregada (e nao por
defeito da tela), o CI passa a falhar sem motivo; e se aprovar o que nao desenhou,
nao serve. Aqui o CDP e um falso que responde o que o teste manda. Nao importa
`apoio`: nao toca no motor nem no save.
"""

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))
import interacao_casca as ic  # noqa: E402


class CdpFalso:
    """Registra as navegacoes e responde ao 'desenhou?' na ordem de `respostas`."""

    def __init__(self, respostas):
        self.respostas = list(respostas)
        self.navegou = []

    def call(self, metodo, **params):
        if metodo == "Page.navigate":
            self.navegou.append(params["url"])
        return {}

    def esperar(self, js, limite=25.0, passo=0.25):
        return self.respostas.pop(0)


class TestAbrirTela(unittest.TestCase):
    def test_desenhou_de_primeira_navega_uma_vez(self):
        cdp = CdpFalso([True])
        self.assertTrue(ic.abrir_tela(cdp, "http://x/", "elenco"))
        self.assertEqual(cdp.navegou, ["about:blank", "http://x/#elenco"])

    def test_nao_desenhou_recarrega_uma_vez_e_aprova_se_agora_desenhou(self):
        cdp = CdpFalso([None, True])
        self.assertTrue(ic.abrir_tela(cdp, "http://x/", "calendario"))
        self.assertEqual(cdp.navegou, ["about:blank", "http://x/#calendario"] * 2)

    def test_nao_desenhou_nas_duas_tentativas_reprova(self):
        cdp = CdpFalso([None, None])
        self.assertFalse(ic.abrir_tela(cdp, "http://x/", "mercado"))
        self.assertEqual(len(cdp.navegou), 4)

    def test_nao_tenta_mais_que_o_pedido(self):
        cdp = CdpFalso([None, None, None])
        self.assertFalse(ic.abrir_tela(cdp, "http://x/", "base", tentativas=3))
        self.assertEqual(len(cdp.navegou), 6)


if __name__ == "__main__":
    unittest.main()
