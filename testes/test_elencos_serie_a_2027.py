# -*- coding: utf-8 -*-
"""Os 20 clubes da Serie A 2027 tem elenco real de dez/2026, pela conta do desempenho (docs/elencos-serie-a-2027.md).

Trava o que o Kaua e a auditoria pediram: sem jogador repetido entre clubes, pelo menos 3 goleiros por clube, posicao do
Transfermarkt, medalhao que nao joga caindo, destaque do Brasileirao subindo, os convocados a selecao no jogo, e o teto de 80
(so o Santos passa dele, por decisao do Kaua). Le o bloco ELENCOS_EMBUTIDOS direto, sem sortear mundo.
"""

import base64
import collections
import json
import re
import unicodedata
import unittest
import zlib

import apoio

eng = apoio.eng

SERIE_A_2027 = ["Flamengo", "Palmeiras", "Cruzeiro", "Fluminense", "Bahia", "Athletico-PR", "Santos", "Red Bull Bragantino", "Vasco da Gama",
                "Atletico-MG", "Sao Paulo", "Corinthians", "Coritiba", "Vitoria", "Mirassol", "Gremio", "Novorizontino", "Juventude",
                "Vila Nova", "Fortaleza"]
EMB = json.loads(zlib.decompress(base64.b64decode(eng.ELENCOS_EMBUTIDOS)).decode("utf-8"))


def _n(x):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip()


def _jog(clube, nome):
    achados = [j for j in EMB[clube] if j["nome"] == nome]
    assert achados, "%s nao esta no %s" % (nome, clube)
    return achados[0]


class TestSerieA2027(unittest.TestCase):
    def test_todos_os_20_clubes_tem_elenco(self):
        for c in SERIE_A_2027:
            self.assertIn(c, EMB)
            self.assertGreaterEqual(len(EMB[c]), 22, c)
            self.assertGreaterEqual(sum(1 for j in EMB[c] if j["pos"] == "GOL"), 3, c)
            for j in EMB[c]:
                self.assertIn(j["pos"], ("GOL", "ZAG", "LAT", "VOL", "MEI", "ATA"), (c, j))
                self.assertTrue(16 <= j["idade"] <= 46, (c, j))
                self.assertTrue(40 <= j["ovr"] <= (84 if c == "Santos" else 80), (c, j))
                self.assertTrue("pot" not in j or j["pot"] >= j["ovr"], (c, j))

    def test_sem_jogador_repetido_entre_os_clubes_da_a(self):
        vistos = collections.defaultdict(list)
        for c in SERIE_A_2027:
            ids = collections.Counter((_n(j["nome"]), j["idade"]) for j in EMB[c])
            self.assertFalse([k for k, v in ids.items() if v > 1], "repetido dentro do %s" % c)
            for j in EMB[c]:
                vistos[(_n(j["nome"]), j["idade"], j["pos"])].append(c)
        self.assertEqual({k: v for k, v in vistos.items() if len(v) > 1}, {})

    def test_o_santos_e_as_decisoes_do_kaua_ficam(self):
        self.assertEqual(_jog("Santos", "Neymar Jr")["ovr"], 84)
        self.assertEqual(_jog("Santos", "Rollheiser")["ovr"], 75)
        bontempo = _jog("Santos", "Gabriel Bontempo")
        self.assertEqual((bontempo["ovr"], bontempo["pot"]), (76, 94))     # 94 - 12 (E4) = 82 na carreira nova

    def test_destaques_do_brasileirao_sobem(self):
        self.assertGreaterEqual(_jog("Flamengo", "Samuel Lino")["ovr"], 77)        # 14G+9A, 2a nota da liga (75 antes)
        self.assertGreaterEqual(_jog("Athletico-PR", "Kevin Viveros")["ovr"], 75)  # 2o artilheiro, 21G+3A (68 antes)
        self.assertGreaterEqual(_jog("Athletico-PR", "Lucas Esquivel")["ovr"], 73)
        self.assertGreaterEqual(_jog("Corinthians", "Kaio Cesar")["ovr"], 71)
        self.assertGreaterEqual(_jog("Mirassol", "Igor Formiga")["ovr"], 73)
        self.assertGreaterEqual(_jog("Bahia", "Luciano Juba")["ovr"], 76)

    def test_medalhoes_que_nao_jogam_caem(self):
        self.assertLessEqual(_jog("Corinthians", "Alex Santana")["ovr"], 68)       # 23 minutos na Serie A (73 antes)
        self.assertLessEqual(_jog("Bahia", "Guido Herrera")["ovr"], 68)            # nenhum jogo (73 antes)
        self.assertLessEqual(_jog("Flamengo", "De la Cruz")["ovr"], 70)            # 268 minutos (75 antes)

    def test_convocados_a_selecao_estao_no_jogo(self):
        self.assertGreaterEqual(_jog("Coritiba", "Pedro Morisco")["ovr"], 68)      # goleiro, 22 anos, convocado
        self.assertGreaterEqual(_jog("Athletico-PR", "Arthur Dias")["ovr"], 66)    # zagueiro, 19 anos, convocado
        self.assertGreaterEqual(_jog("Cruzeiro", "Jonathan Jesus")["ovr"], 72)

    def test_os_titulares_de_2026_que_faltavam_entram(self):
        for clube, nome in (("Coritiba", "Pedro Rocha"), ("Coritiba", "Breno Lopes"), ("Novorizontino", "Luis Oyama")):
            _jog(clube, nome)

    def test_o_mundo_novo_abre_com_esses_elencos(self):
        eng.rng.seed(11)
        G = eng.criar_mundo("Teste Serie A 2027")
        for c in G["clubes"].values():
            if c["nome"] in ("Coritiba", "Athletico-PR", "Novorizontino"):
                nomes = {G["jogadores"][p]["nome"] for p in c["elenco"]}
                self.assertTrue(nomes & {j["nome"] for j in EMB[c["nome"]]}, c["nome"])


if __name__ == "__main__":
    unittest.main()
