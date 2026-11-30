# -*- coding: utf-8 -*-
"""O cabecalho que as abas do topo (redesign FIFA 17, fase 1) desenham.

`liga` e `quando` repartem o subtitulo (o celular mostra so o `quando`) e
`confianca` leva a diretoria para o topo: o mesmo numero e a mesma tendencia do
cartao do Painel, sem conta nova na API.
"""

import os
import unittest

import apoio

eng = apoio.eng
SESSAO = apoio.SESSAO


def mundo_novo(semente):
    if os.path.exists(apoio.SAVE_TESTE):
        os.remove(apoio.SAVE_TESTE)
    eng.rng.seed(semente)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Cabecalho", "opcoes": {}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "A"][0]["id"]})
    return SESSAO.G


class TestCabecalho(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.G = mundo_novo(88)

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def cabecalho(self):
        return apoio.chamar("GET", "/api/painel")["painel"]["cabecalho"]

    def test_subtitulo_e_liga_mais_quando(self):
        cab = self.cabecalho()
        self.assertTrue(cab["liga"])
        self.assertTrue(cab["quando"])
        self.assertEqual(cab["subtitulo"], "%s · %s" % (cab["liga"], cab["quando"]))

    def test_confianca_do_topo_e_a_do_painel(self):
        painel = apoio.chamar("GET", "/api/painel")["painel"]
        cab = painel["cabecalho"]["confianca"]
        conf = eng.confianca(self.G)
        self.assertEqual(cab["valor"], conf["valor"])
        self.assertEqual(cab["tendencia"], eng.tendencia_confianca(self.G))
        self.assertIn(cab["estado"], ("ok", "atencao", "critico"))
        self.assertIsInstance(cab["aviso"], bool)
        self.assertTrue(cab["fala"])

    def test_confianca_acompanha_o_motor(self):
        h = eng.confianca(self.G)
        antes = h["valor"]
        h["valor"] = 20
        try:
            cab = self.cabecalho()["confianca"]
            self.assertEqual(cab["valor"], 20)
            self.assertEqual(cab["estado"], "critico")
        finally:
            h["valor"] = antes

    def test_menu_traz_as_dezesseis_telas(self):
        ids = [m["id"] for m in self.cabecalho()["menu"]]
        self.assertEqual(len(ids), 16)
        # cada tela pertence a uma das seis abas do topo (web/src/navegacao.ts)
        abas = {"painel", "calendario", "noticias", "elenco", "escalacao", "treino", "base",
                "mercado", "tabela", "copas", "estatisticas", "financas", "estadio", "infra",
                "clube", "carreira"}
        self.assertEqual(set(ids), abas)


if __name__ == "__main__":
    unittest.main()
