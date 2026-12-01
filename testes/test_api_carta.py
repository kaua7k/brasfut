# -*- coding: utf-8 -*-
"""A carta FUT (redesign, fase 2) precisa de idade, selecao, leitura do olheiro
e fisico: os Destaques do Painel e a ficha do jogador trazem os quatro."""

import os
import re
import unittest

import apoio

eng = apoio.eng
from api import dto  # noqa: E402


class TestDadosDaCarta(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2612)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Carta", "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c for c in clubes if c["divisao"] == "A")["id"]})
        cls.G = apoio.SESSAO.G

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        assert apoio.hash_do_save_real() == cls.hash_antes

    def test_destaques_trazem_os_dados_da_carta(self):
        destaques = dto._destaques(self.G)
        self.assertTrue(destaques)
        for d in destaques:
            self.assertIsInstance(d["idade"], int)
            self.assertRegex(d["pais"], r"^[A-Z]{3}$")
            self.assertRegex(d["teto"], r"\d")
            self.assertTrue(0 <= d["cond"] <= 100)

    def test_ficha_traz_os_dados_da_carta(self):
        pid = self.G["clubes"][self.G["clube"]]["elenco"][0]
        f = dto.ficha(pid)
        self.assertRegex(f["pais"], r"^[A-Z]{3}$")
        self.assertTrue(re.search(r"\d", f["teto"]))
        self.assertTrue(0 <= f["cond"] <= 100)
        self.assertEqual(f["teto"], eng.scout(self.G, self.G["jogadores"][pid]))


if __name__ == "__main__":
    unittest.main()
