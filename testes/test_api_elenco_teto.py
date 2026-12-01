# -*- coding: utf-8 -*-
"""Elenco do redesign (fase 3): cada linha traz a leitura do olheiro (`teto`),
a mesma que a ficha mostra, para o potencial aparecer na lista."""

import os
import re
import unittest

import apoio

eng = apoio.eng
from api import dto  # noqa: E402


class TestTetoNoElenco(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2613)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teto", "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c for c in clubes if c["divisao"] == "A")["id"]})
        cls.G = apoio.SESSAO.G

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        assert apoio.hash_do_save_real() == cls.hash_antes

    def test_toda_linha_do_elenco_traz_o_teto_como_texto(self):
        tela = apoio.chamar("GET", "/api/elenco")["tela"]
        self.assertTrue(tela["jogadores"])
        for j in tela["jogadores"]:
            self.assertIsInstance(j["teto"], str)
            self.assertRegex(j["teto"], r"\d")

    def test_o_teto_da_linha_e_a_leitura_do_olheiro(self):
        # a mesma funcao que a ficha usa para a leitura do olheiro
        for j in apoio.chamar("GET", "/api/elenco")["tela"]["jogadores"][:5]:
            self.assertEqual(j["teto"], eng.scout(self.G, self.G["jogadores"][j["id"]]))

    def test_ler_o_teto_nao_mexe_no_jogo(self):
        jog = next(iter(self.G["jogadores"].values()))
        antes = (jog["ovr"], jog["pot"], jog.get("obs", 0))
        dto._linha_elenco(self.G, jog)
        self.assertEqual(antes, (jog["ovr"], jog["pot"], jog.get("obs", 0)))


if __name__ == "__main__":
    unittest.main()
