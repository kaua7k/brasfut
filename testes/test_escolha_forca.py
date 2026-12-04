# -*- coding: utf-8 -*-
"""Tela de escolha de clube (docs/mundo-2027.md, secao 7): o numero ao lado do clube e a forca do elenco
(media de overall dos 11 melhores, brasfut.forca_elenco), nao a reputacao interna.

O que se promete aqui:
- /api/novo manda `forca` em cada clube, inteira e igual a forca_elenco do mundo recem-criado;
- a reputacao continua no payload (os harness e a conta da economia leem);
- a forca separa as series: a media da A fica acima da da B, da C e da D.
"""

import unittest

import apoio

eng = apoio.eng


class TestEscolhaForca(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        eng.rng.seed(11)
        cls.clubes = apoio.chamar("POST", "/api/novo", {"nome": "Escolha", "opcoes": {"sem_demissao": True}})["clubes"]

    def test_todo_clube_traz_forca_inteira_e_reputacao(self):
        self.assertGreaterEqual(len(self.clubes), 80)
        for c in self.clubes:
            self.assertIsInstance(c["forca"], int, c["nome"])
            self.assertIn("reputacao", c)
            self.assertTrue(30 <= c["forca"] <= 99, (c["nome"], c["forca"]))

    def test_forca_e_a_media_dos_11_melhores(self):
        from api.sessao import SESSAO
        G = getattr(SESSAO, "_pendente_novo", None) or SESSAO.G
        for c in self.clubes:
            esperado = int(round(eng.forca_elenco(G, G["clubes"][c["id"]])))
            self.assertEqual(c["forca"], esperado, c["nome"])

    def test_series_brasileiras_em_ordem_de_forca(self):
        media = {}
        for d in "ABCD":
            fs = [c["forca"] for c in self.clubes if c["divisao"] == d]
            self.assertEqual(len(fs), 20, d)
            media[d] = sum(fs) / len(fs)
        self.assertGreater(media["A"], media["B"])
        self.assertGreater(media["B"], media["C"])
        self.assertGreater(media["C"], media["D"])


if __name__ == "__main__":
    unittest.main()
