# -*- coding: utf-8 -*-
"""P2 (2026-12-03): o XI de um clube da MAQUINA e reaproveitado.

Vale ate o elenco ou as baixas (lesao, suspensao, convocacao) mudarem e no maximo ESCALACAO_IA_SEMANAS semanas; vale na
liga (guardado no clube, como sempre) e nas copas (so memoria). Nunca no clube do usuario, que continua refeito a
cada semana. Nada novo no save.
"""

import copy
import os
import unittest

import apoio

eng = apoio.eng


def _mundo(seed=909):
    eng.rng.seed(seed)
    G = eng.criar_mundo("Teste P2")
    G["clube"] = next(c["id"] for c in G["clubes"].values() if c["divisao"] == "A")
    return G


class TestEscalacaoIA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.base = _mundo()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def setUp(self):
        self.G = copy.deepcopy(self.base)
        self.G["semana_abs"] = 10
        self.ia = next(c for c in self.G["clubes"].values() if c["divisao"] == "B")
        self.calculos = 0
        self._orig = eng.montar_escalacao
        teste = self

        def contar(*a, **k):
            teste.calculos += 1
            return teste._orig(*a, **k)
        eng.montar_escalacao = contar

    def tearDown(self):
        eng.montar_escalacao = self._orig

    def _na_janela(self, c):
        """semana_abs que abre a janela de 4 semanas deste clube: as 3 seguintes ficam na mesma janela."""
        self.G["semana_abs"] = 40 - (c["id"] % eng.ESCALACAO_IA_SEMANAS)
        return self.G["semana_abs"]

    def test_constante(self):
        self.assertEqual(eng.ESCALACAO_IA_SEMANAS, 4)

    def test_liga_reaproveita_o_xi_entre_semanas_enquanto_nada_muda(self):
        G, c = self.G, self.ia
        base = self._na_janela(c)
        primeiro = list(eng.escalacao_valida(G, c)[0])
        self.assertEqual(self.calculos, 1)
        for sem in (base + 1, base + 2, base + 3):
            G["semana_abs"] = sem
            G["semana"] = sem
            self.assertEqual(eng.escalacao_valida(G, c)[0], primeiro)
        self.assertEqual(self.calculos, 1, "refez o XI sem nada ter mudado")

    def test_refaz_quando_um_titular_cai_ou_alguem_volta_ou_o_elenco_muda(self):
        G, c = self.G, self.ia
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 1)
        titular = G["jogadores"][c["escalacao"][0]]
        titular["lesao"] = 2                                   # um titular se machuca
        G["semana_abs"] = 11
        esc = eng.escalacao_valida(G, c)[0]
        self.assertEqual(self.calculos, 2)
        self.assertNotIn(titular["id"], esc)
        titular["lesao"] = 0                                   # e volta
        G["semana_abs"] = 12
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 3)
        reserva = next(p for p in c["elenco"] if p not in c["escalacao"])
        G["jogadores"][reserva]["susp"]["liga"] = 1            # um reserva suspenso tambem muda as baixas
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 4)
        outro = c["elenco"].pop()                              # saiu alguem do elenco
        G["semana_abs"] = 13
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 5)
        c["elenco"].append(outro)
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 6)

    def test_convocacao_tambem_refaz(self):
        G, c = self.G, self.ia
        eng.escalacao_valida(G, c)
        G["jogadores"][c["escalacao"][3]]["convocado"] = True
        G["semana_abs"] = 11
        eng.escalacao_valida(G, c)
        self.assertEqual(self.calculos, 2)

    def test_refaz_no_maximo_a_cada_quatro_semanas(self):
        G, c = self.G, self.ia
        eng.escalacao_valida(G, c)
        base = G["semana_abs"]
        refeitos = []
        for sem in range(base + 1, base + 13):
            G["semana_abs"] = sem
            antes = self.calculos
            eng.escalacao_valida(G, c)
            if self.calculos > antes:
                refeitos.append(sem)
        self.assertGreaterEqual(len(refeitos), 2)
        for a, b in zip([base] + refeitos, refeitos):
            self.assertLessEqual(b - a, eng.ESCALACAO_IA_SEMANAS)

    def test_a_janela_comeca_em_semanas_diferentes_por_clube(self):
        G = self.G
        clubes = [c for c in G["clubes"].values() if c["divisao"] == "B"][:8]
        for c in clubes:
            eng.escalacao_valida(G, c)
        G["semana_abs"] = 11
        refeitos = []
        for sem in range(11, 19):
            G["semana_abs"] = sem
            antes = self.calculos
            for c in clubes:
                eng.escalacao_valida(G, c)
            refeitos.append(self.calculos - antes)
        self.assertLess(max(refeitos), len(clubes), "todos os clubes refizeram na mesma semana")

    def test_clube_do_usuario_nunca_reaproveita(self):
        G = self.G
        meu = G["clubes"][G["clube"]]
        eng.escalacao_valida(G, meu)
        antes = self.calculos
        for sem in (11, 12, 13):
            G["semana_abs"] = sem
            G["semana"] = sem
            eng.escalacao_valida(G, meu)
        self.assertEqual(self.calculos - antes, 3)

    def test_copa_continua_refazendo_o_xi_e_a_suspensao_da_copa_vale_so_nela(self):
        """O reaproveitamento e so da liga (o XI da liga vai no save; copa nao tem cache)."""
        G, c = self.G, self.ia
        base = self._na_janela(c)
        eng.escalacao_valida(G, c, "copa")
        G["semana_abs"] = base + 1
        eng.escalacao_valida(G, c, "copa")
        self.assertEqual(self.calculos, 2, "a copa passou a ter cache")
        suspenso = eng.escalacao_valida(G, c, "copa")[0][0]
        G["jogadores"][suspenso]["susp"]["copa"] = 1             # suspenso so na copa
        self.assertNotIn(suspenso, eng.escalacao_valida(G, c, "copa")[0])
        self.assertIn(suspenso, eng.escalacao_valida(G, c, "liga")[0])    # a liga continua com ele

    def test_nada_novo_no_clube_nem_no_save_e_save_antigo_abre(self):
        G, c = self.G, self.ia
        G["semana_abs"] = self.base["semana_abs"]          # a semana natural do mundo: migrar() conhece essa conta
        chaves = set(c)
        eng.escalacao_valida(G, c)
        self.assertEqual(set(c), chaves | {"escalacao", "esc_stamp"} if "escalacao" not in chaves else chaves | {"esc_stamp"})
        # save antigo: o carimbo velho (com a semana, sem o prefixo ia-) so faz refazer o XI uma vez
        c["escalacao"] = list(c["elenco"][:11])
        c["esc_stamp"] = "2026-3-23-0-4-4-2-1-Equilibrado-liga-A"
        antes = self.calculos
        esc = eng.escalacao_valida(G, c)[0]
        self.assertEqual(self.calculos - antes, 1)
        self.assertEqual(len(esc), 11)
        self.assertTrue(c["esc_stamp"].startswith("ia-"))
        caminho = os.path.join(apoio.TMP, "test_escalacao_ia_save.json")
        try:
            eng.salvar(G, caminho)
            volta = eng.carregar(caminho)
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
        vc = volta["clubes"][c["id"]]
        self.assertEqual(volta["semana_abs"], G["semana_abs"])
        self.assertEqual(vc["escalacao"], c["escalacao"])
        self.assertEqual(vc["esc_stamp"], c["esc_stamp"])
        antes = self.calculos
        eng.escalacao_valida(volta, vc)             # migrar() pode ajustar a mentalidade da IA: no maximo uma recontagem
        self.assertLessEqual(self.calculos - antes, 1)
        antes = self.calculos
        eng.escalacao_valida(volta, vc)
        self.assertEqual(self.calculos, antes, "o XI do save aberto nao foi reaproveitado")


if __name__ == "__main__":
    unittest.main()
