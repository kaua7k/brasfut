# -*- coding: utf-8 -*-
"""Ba-Vi e Re-Pa nas copas regionais: Bahia e Vitoria (2 clubes) nao tem Baiano, Paysandu e Remo (3 do Para) nao tem
Paraense; o classico tem de existir na Copa do Nordeste e na Copa Verde, em qualquer sorteio e em qualquer reputacao."""

import os
import unittest

import apoio

eng = apoio.eng
PARES = {"Ba-Vi": ("Bahia", "Vitoria", "reg-Nordeste"), "Re-Pa": ("Paysandu", "Remo", "reg-Verde")}


def mundo(semente=7):
    if os.path.exists(apoio.SAVE_TESTE):
        os.remove(apoio.SAVE_TESTE)
    eng.rng.seed(semente)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Classicos", "opcoes": {"sem_demissao": True}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": clubes[0]["id"]})
    return apoio.SESSAO.G


def ids_do_par(G, a, b):
    por_nome = {c["nome"]: c["id"] for c in G["clubes"].values() if c["divisao"] in "ABCD"}
    return por_nome[a], por_nome[b]


def joga_na_primeira_fase(G, chave, x, y):
    est = G["estaduais"][chave]
    return any({x, y} == set(j) for rd in est["rodadas"] for j in rd)


class TestClassicosCopaRegional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.G = mundo()
        cls.hash_antes = apoio.hash_do_save_real()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_os_dois_estados_nao_tem_estadual_proprio(self):
        eng.montar_estaduais(self.G)
        for chave in ("uf-BA", "uf-PA"):
            self.assertNotIn(chave, self.G["estaduais"])
        for _, (a, b, chave) in PARES.items():
            self.assertIn(chave, self.G["estaduais"])

    def test_classico_joga_na_copa_regional_em_30_sorteios(self):
        for semente in range(30):
            eng.rng.seed(semente)
            eng.montar_estaduais(self.G)
            for nome, (a, b, chave) in PARES.items():
                x, y = ids_do_par(self.G, a, b)
                self.assertTrue(joga_na_primeira_fase(self.G, chave, x, y), (nome, semente))

    def test_classico_joga_mesmo_com_a_reputacao_mudada(self):
        """Reputacao muda na carreira: com o Vitoria longe do Bahia nos potes, o par nao pode cair junto."""
        G = self.G
        x, y = ids_do_par(G, "Bahia", "Vitoria")
        antes = G["clubes"][y]["reputacao"]
        try:
            for rep in (20, 35, 50, 62, 90):
                G["clubes"][y]["reputacao"] = rep
                for semente in range(25):
                    eng.rng.seed(semente)
                    eng.montar_estaduais(G)
                    self.assertTrue(joga_na_primeira_fase(G, "reg-Nordeste", x, y), (rep, semente))
        finally:
            G["clubes"][y]["reputacao"] = antes

    def test_separador_troca_so_o_que_precisa(self):
        G = self.G
        x, y = ids_do_par(G, "Bahia", "Vitoria")
        outros = [i for i in G["estaduais"]["reg-Nordeste"]["times"] if i not in (x, y)][:6]
        grupos = [[x, y, outros[0]], [outros[1], outros[2], outros[3]]]
        eng._separar_classicos_da_copa(G, grupos)
        self.assertEqual([len(g) for g in grupos], [3, 3])
        self.assertFalse(x in grupos[0] and y in grupos[0])
        self.assertFalse(x in grupos[1] and y in grupos[1])
        ja_separados = [[x, outros[0]], [y, outros[1]]]
        copia = [list(g) for g in ja_separados]
        eng._separar_classicos_da_copa(G, ja_separados)
        self.assertEqual(ja_separados, copia)


if __name__ == "__main__":
    unittest.main()
