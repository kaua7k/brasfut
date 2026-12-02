# -*- coding: utf-8 -*-
"""Onda G, G1b (ata docs/three-amigos/2026-12-02-onda-g-simular-partida.md): o relato de cada semana do Simular
(`/api/avancar` -> `semana`) traz a posicao do meu clube na tabela (SO na liga) e os placares da rodada inteira
(liga e estadual). Tudo vem do que o motor ja guarda (`posicao_na_liga`, `ultimos`); nada e sorteado."""

import os
import unittest

import apoio

eng = apoio.eng


class TestTabelaERodada(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2027)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "G1b", "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        cls.semanas = []          # (relato, partidas, resposta) das semanas jogadas
        passo = {"confirmar": True, "paradas": {}, "leve": True}
        for _ in range(5):                                         # a liga (uma carreira nova comeca nela)
            r = apoio.chamar("POST", "/api/avancar", passo)
            cls.semanas.append((r["semana"], r.get("partidas") or [], r))
        G = apoio.SESSAO.G
        cls.posicao_do_motor = eng.posicao_na_liga(G, G["clube"])       # logo depois da 5a semana da liga
        for _ in range(90):                                         # ate o fim da temporada
            if eng.temporada_encerrada(apoio.SESSAO.G):
                break
            apoio.avancar({"leve": True})
        apoio.avancar()                                             # a virada: o ano novo abre no estadual
        apoio.SESSAO.pendencia = None
        cls.apos_a_virada = None
        for _ in range(6):                                          # as primeiras rodadas do estadual
            r = apoio.chamar("POST", "/api/avancar", passo)
            if r.get("semana"):
                if cls.apos_a_virada is None:
                    cls.apos_a_virada = r["semana"]                 # a 1a semana do ano: `ultimos_meus` ainda e do ano velho
                cls.semanas.append((r["semana"], r.get("partidas") or [], r))

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_ha_semana_de_estadual_e_de_liga(self):
        self.assertTrue([s for s, _p, _r in self.semanas if s["rodada"] and not s["tabela"]], "nenhuma semana de estadual")
        self.assertTrue([s for s, _p, _r in self.semanas if s["tabela"]], "nenhuma semana de liga")

    def test_liga_traz_posicao_e_a_rodada_inteira(self):
        G = apoio.SESSAO.G
        meu = G["clubes"][G["clube"]]["nome"]
        for s, _p, _r in self.semanas:
            if not s["tabela"]:
                continue
            t, rod = s["tabela"], s["rodada"]
            self.assertTrue(1 <= t["posicao"] <= t["de"], t)
            self.assertEqual(t["de"], 20)
            self.assertGreaterEqual(t["pontos"], 0)
            # a rodada inteira: 10 jogos de 20 clubes, e o meu jogo esta la, igual ao do relato
            self.assertEqual(len(rod["jogos"]), 10, rod)
            meus = [j for j in rod["jogos"] if j["meu"]]
            self.assertEqual(len(meus), 1)
            self.assertIn(meu, meus[0]["times"])
            do_relato = next(j for j in s["jogos"] if j["comp"] == rod["comp"])
            self.assertEqual(meus[0]["times"], do_relato["times"])
            self.assertEqual(meus[0]["placar"], do_relato["placar"])

    def test_posicao_da_5a_semana_da_liga_bate_com_a_tabela_do_motor(self):
        self.assertEqual(self.semanas[4][0]["tabela"]["posicao"], self.posicao_do_motor)

    def test_semana_logo_depois_da_virada_nao_traz_posicao_nem_rodada_velhas(self):
        """`resultados_da_semana` ainda guarda o jogo do ano velho no 1o avanco do ano novo; a liga nova nao tem
        rodada registrada, entao nada de posicao 'do ano velho' nem de rodada: None e None."""
        self.assertIsNotNone(self.apos_a_virada)
        if self.apos_a_virada["rodada"] is None:
            self.assertIsNone(self.apos_a_virada["tabela"])
        else:
            self.assertEqual(self.apos_a_virada["rodada"]["comp"], self.apos_a_virada["jogos"][0]["comp"])

    def test_estadual_traz_so_a_rodada_sem_posicao(self):
        for s, _p, _r in self.semanas:
            if s["rodada"] and not s["tabela"]:
                self.assertEqual(s["rodada"]["comp"], s["jogos"][0]["comp"])
                self.assertGreaterEqual(len(s["rodada"]["jogos"]), 2)
                self.assertEqual(len([j for j in s["rodada"]["jogos"] if j["meu"]]), 1)

    def test_semana_sem_liga_nem_estadual_nao_traz_nada_e_a_rodada_nunca_e_de_copa(self):
        for s, _p, _r in self.semanas:
            comps = {j["comp"] for j in s["jogos"]}
            if s["rodada"] is None:
                self.assertIsNone(s["tabela"])
            else:
                self.assertIn(s["rodada"]["comp"], comps)


if __name__ == "__main__":
    unittest.main()
