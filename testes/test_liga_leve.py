# -*- coding: utf-8 -*-
"""D3 (2026-12-02): as 12 ligas de fora menores jogam o jogo de liga na versao leve.

O que a regra promete:
- so as 12 ligas menores (as seis grandes, as series brasileiras e toda copa seguem completas);
- nunca o clube do jogador, nem clube que pode cruzar comigo numa copa naquela semana;
- o rng do jogo nao e consumido por esses jogos (RNG proprio por mundo, temporada, semana e liga);
- tabela, caixa, minutagem, gols e lesoes continuam existindo, e o save antigo abre.
"""

import copy
import os
import random
import unittest

import apoio

eng = apoio.eng


def _mundo(seed=808):
    eng.rng.seed(seed)
    G = eng.criar_mundo("Teste D3")
    G["clube"] = next(c["id"] for c in G["clubes"].values() if c["divisao"] == "A")
    return G


class TestLigasLeves(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.G = _mundo()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_so_as_doze_menores(self):
        self.assertEqual(set(eng.LIGAS_LEVES), {"USA", "ARG", "SAU", "NED", "URU", "PAR", "CHI", "COL", "EQU", "PER", "BOL", "VEN"})
        for grande in ("ENG", "ESP", "GER", "ITA", "FRA", "POR", "A", "B", "C", "D"):
            self.assertNotIn(grande, eng.LIGAS_LEVES)
        self.assertTrue(set(eng.LIGAS_LEVES) <= set(self.G["ligas"]))

    def _rodada(self, G, div, leve=True):
        """Joga uma rodada contando quantos jogos passaram pela versao leve e pela completa."""
        n = {"leve": 0, "completa": 0}
        orig_leve, orig_simular = eng.partida_leve, eng.simular

        def contar_leve(*a, **k):
            n["leve"] += 1
            return orig_leve(*a, **k)

        def contar_simular(*a, **k):
            n["completa"] += 1
            return orig_simular(*a, **k)
        eng.partida_leve, eng.simular = contar_leve, contar_simular
        try:
            res = eng.jogar_rodada_liga(G, div)
        finally:
            eng.partida_leve, eng.simular = orig_leve, orig_simular
        return res, n

    def test_liga_menor_joga_leve_e_liga_grande_joga_completa(self):
        G = copy.deepcopy(self.G)
        res, n = self._rodada(G, "USA")
        self.assertEqual(n["completa"], 0)
        self.assertEqual(n["leve"], len(res))
        self.assertGreater(len(res), 5)
        res, n = self._rodada(G, "ENG")
        self.assertEqual(n["leve"], 0)
        self.assertEqual(n["completa"], len(res))

    def test_nao_consome_o_rng_do_jogo(self):
        G = copy.deepcopy(self.G)
        G["semente_leve"] = 12345            # a semente do mundo e sorteada uma vez; aqui ja existe
        antes, objeto = eng.rng.getstate(), eng.rng
        res, n = self._rodada(G, "NED")
        self.assertEqual(n["leve"], len(res))
        self.assertEqual(eng.rng.getstate(), antes, "a liga leve mexeu no rng do jogo")
        self.assertIs(eng.rng, objeto, "o rng do jogo nao voltou")
        # a completa consome
        res, n = self._rodada(G, "ENG")
        self.assertNotEqual(eng.rng.getstate(), antes)

    def test_semente_do_mundo_nasce_uma_vez_e_o_resultado_se_repete(self):
        a, b = copy.deepcopy(self.G), copy.deepcopy(self.G)
        self.assertNotIn("semente_leve", a)          # save antigo / mundo novo sem a chave
        eng.rng.seed(5)
        self._rodada(a, "NED")
        semente = a["semente_leve"]
        self.assertIsInstance(semente, int)
        b["semente_leve"] = semente
        eng.rng.seed(999)                            # outro estado do rng do jogo: a liga leve nao pode depender dele
        self._rodada(b, "NED")
        self.assertEqual(a["ligas"]["NED"]["ultimos"], b["ligas"]["NED"]["ultimos"])
        # outra semana, outra liga e outro mundo: outro sorteio
        c = copy.deepcopy(self.G)
        c["semente_leve"] = semente + 1
        self._rodada(c, "NED")
        self.assertNotEqual(a["ligas"]["NED"]["ultimos"], c["ligas"]["NED"]["ultimos"])

    def test_meu_clube_e_quem_cruza_comigo_em_copa_jogam_completo(self):
        G = copy.deepcopy(self.G)
        usa = G["ligas"]["USA"]["times"]
        G["clube"] = usa[0]                          # treinando uma liga leve: a liga inteira dele e completa
        G["semente_leve"] = 1
        res, n = self._rodada(G, "USA")
        self.assertEqual(n["leve"], 0)
        self.assertEqual(n["completa"], len(res))
        # copa: o grupo do meu clube nesta semana fica completo
        G = copy.deepcopy(self.G)
        lib = G["copas"]["lib"]
        G["clube"] = lib["grupos"][0]["times"][0]
        G["semana"] = lib["semanas_grupos"][lib["rodada_grupo"]]
        protegidos = eng.clubes_em_copa_comigo(G)
        self.assertTrue(set(lib["grupos"][0]["times"]) <= protegidos)
        G["clube"] = None
        self.assertEqual(eng.clubes_em_copa_comigo(G), set())

    def test_liga_do_meu_clube_joga_completa_e_grava_nota_as_outras_ligas_leves_seguem_leves(self):
        """Treinando um clube de liga leve: os outros jogos da propria liga dele tambem sao completos (a nota de cada
        jogador, usada em Nota media e nos premios do ano, so existe no jogo completo); as outras ligas seguem leves."""
        G = copy.deepcopy(self.G)
        G["semente_leve"] = 3
        arg = G["ligas"]["ARG"]["times"]
        G["clube"] = arg[0]
        for _ in range(3):
            res, n = self._rodada(G, "ARG")
            self.assertEqual((n["leve"], n["completa"]), (0, len(res)))
        elenco = [p for c in arg for p in G["clubes"][c]["elenco"]]
        sem_nota = [p for p in elenco if G["jogadores"][p]["j"] > 0 and not G["jogadores"][p].get("nota_j")]
        com_jogo = [p for p in elenco if G["jogadores"][p]["j"] > 0]
        self.assertGreater(len(com_jogo), 100)
        self.assertEqual(sem_nota, [], "jogador da liga do meu clube jogou sem nota")
        res, n = self._rodada(G, "NED")
        self.assertEqual((n["leve"], n["completa"]), (len(res), 0))
        res, n = self._rodada(G, "USA")
        self.assertEqual((n["leve"], n["completa"]), (len(res), 0))

    def test_tabela_caixa_minutagem_gols_e_lesoes_continuam(self):
        G = copy.deepcopy(self.G)
        G["semente_leve"] = 7
        liga = G["ligas"]["USA"]
        caixa = {c: G["clubes"][c]["dinheiro"] for c in liga["times"]}
        jogos_antes = {p: j["j"] for p, j in G["jogadores"].items()}
        for _ in range(8):
            self._rodada(G, "USA")
        tab = liga["tabela"]
        self.assertEqual(sum(t["j"] for t in tab.values()), 2 * sum(len(r) for r in liga["resultados"]))
        self.assertEqual(sum(t["gp"] for t in tab.values()), sum(t["gc"] for t in tab.values()))
        self.assertTrue(any(G["clubes"][c]["dinheiro"] != caixa[c] for c in liga["times"]))   # bilheteria entrou
        elenco = [p for c in liga["times"] for p in G["clubes"][c]["elenco"]]
        self.assertGreater(sum(G["jogadores"][p]["j"] - jogos_antes[p] for p in elenco), 8 * 12)
        self.assertGreater(sum(G["jogadores"][p]["g"] for p in elenco), 0)
        self.assertGreater(sum(G["jogadores"][p]["a"] for p in elenco), 0)
        self.assertTrue(any(G["jogadores"][p]["ca"] > 0 for p in elenco))
        self.assertTrue(any(G["jogadores"][p]["cond"] < 100 for p in elenco))
        # os gols das tabelas batem com os gols dos jogadores (cada gol tem autor)
        gols_tabela = sum(t["gp"] for t in tab.values())
        gols_autor = sum(G["jogadores"][p]["g"] for p in elenco)
        self.assertGreaterEqual(gols_tabela, gols_autor)
        self.assertLessEqual(gols_tabela - gols_autor, 0.05 * gols_tabela + 3)

    def test_gols_por_jogo_dentro_da_faixa(self):
        G = copy.deepcopy(self.G)
        G["semente_leve"] = 11
        for _ in range(15):
            self._rodada(G, "USA")
            self._rodada(G, "SAU")
        jogos = [j for d in ("USA", "SAU") for r in G["ligas"][d]["resultados"] for j in r]
        media = sum(j[2] + j[3] for j in jogos) / len(jogos)
        self.assertGreater(len(jogos), 300)
        self.assertTrue(2.0 <= media <= 3.4, media)
        casa = sum(1 for j in jogos if j[2] > j[3]) / len(jogos)
        self.assertTrue(0.30 <= casa <= 0.60, casa)

    def test_save_antigo_abre_e_ida_e_volta_guarda_a_semente(self):
        G = copy.deepcopy(self.G)
        self.assertNotIn("semente_leve", G)
        eng.migrar(G)                                  # save antigo: nada novo para migrar
        self.assertNotIn("semente_leve", G)
        self._rodada(G, "CHI")
        self.assertIn("semente_leve", G)
        caminho = os.path.join(apoio.TMP, "test_liga_leve_save.json")
        try:
            eng.salvar(G, caminho)
            volta = eng.carregar(caminho)
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
        self.assertEqual(volta["semente_leve"], G["semente_leve"])
        self._rodada(volta, "COL")                     # o mundo reaberto joga a rodada leve sem erro


if __name__ == "__main__":
    unittest.main()
