# -*- coding: utf-8 -*-
"""Santos pelo desempenho de 2026 (docs/elencos-br-2026-12.md, secao 5): as decisoes do Kaua ficam travadas.

Neymar 84 (acima do teto de 80 da Serie A), Bontempo 76 com potencial 82 NA CARREIRA NOVA (o dado embutido leva 94 porque a
E4 desconta 12), Alexis Duarte fora do elenco, e o Santos continua forte sem virar o favorito.
"""

import unittest

import apoio

eng = apoio.eng


def _jogador(G, nome):
    """O jogador do Santos com esse nome (ha homonimos em outros clubes: ha mais de um Gabriel Barbosa no mundo)."""
    return next(j for j in G["jogadores"].values() if j["nome"] == nome and G["clubes"][j["clube"]]["nome"] == "Santos")


class TestSantosDesempenho(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mundos = []
        for seed in (11, 23):
            eng.rng.seed(seed)
            cls.mundos.append(eng.criar_mundo("Teste Santos"))

    def test_neymar_e_bontempo_na_carreira_nova(self):
        for G in self.mundos:
            neymar, bontempo = _jogador(G, "Neymar Jr"), _jogador(G, "Gabriel Bontempo")
            self.assertEqual((neymar["ovr"], bontempo["ovr"], bontempo["pot"]), (84, 76, 82))
            self.assertEqual(G["clubes"][neymar["clube"]]["nome"], "Santos")
            self.assertEqual(G["clubes"][bontempo["clube"]]["nome"], "Santos")

    def test_quem_decide_gol_e_o_mercado_valoriza_nao_fica_abaixo_dos_titulares_baratos(self):
        for G in self.mundos:
            barbosa, rollheiser = _jogador(G, "Gabriel Barbosa"), _jogador(G, "Rollheiser")
            self.assertEqual(barbosa["ovr"], 79)                      # artilheiro (26G+12A), 4a nota da liga
            self.assertEqual(rollheiser["ovr"], 75)                   # decisao do Kaua (a conta dava 73; 3o do time em G+A, EUR 11 mi)
            for barato in ("Escobar", "Willian Arao", "Luan Peres"):
                self.assertGreaterEqual(rollheiser["ovr"], _jogador(G, barato)["ovr"], barato)

    def test_alexis_duarte_fora_do_santos(self):
        for G in self.mundos:
            santos = next(c for c in G["clubes"].values() if c["nome"] == "Santos")
            self.assertNotIn("Alexis Duarte", [G["jogadores"][p]["nome"] for p in santos["elenco"] + santos["base_elenco"]])

    def test_santos_forte_sem_ser_o_favorito(self):
        for G in self.mundos:
            fortes = {}
            for c in G["clubes"].values():
                if c["divisao"] == "A":
                    xi = eng.auto_escalar(G, c)
                    fortes[c["nome"]] = sum(G["jogadores"][p]["ovr"] for p in xi) / float(len(xi))
            ordem = sorted(fortes, key=lambda n: -fortes[n])
            self.assertLessEqual(ordem.index("Santos"), 5)            # entre os 6 mais fortes
            self.assertNotEqual(ordem[0], "Santos")                   # nunca o 1o
            self.assertGreater(fortes[ordem[0]] - fortes["Santos"], 1.5)


if __name__ == "__main__":
    unittest.main()
