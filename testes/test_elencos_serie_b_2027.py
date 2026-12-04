# -*- coding: utf-8 -*-
"""Os 16 clubes da Serie B 2027 com dado de 2026 tem elenco real de dez/2026, pela conta do desempenho
(docs/elencos-serie-b-2027.md).

Trava o que o Kaua pediu: o mesmo criterio da A (pelo menos 3 goleiros por clube, posicao do Transfermarkt, teto de 80,
medalhao que nao joga caindo, destaque da liga subindo) e **nenhum jogador repetido entre a A e a B**. Os 4 acessos da
Serie C (Maringa, Ferroviaria, Santa Cruz e Inter de Limeira) ficam com elenco gerado: o Transfermarkt nao tem valor de
mercado deles e o FotMob nao tem nota nem assistencia da C. Le o bloco ELENCOS_EMBUTIDOS direto, sem sortear mundo.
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
SERIE_B_REAL = ["Botafogo", "Internacional", "Remo", "Chapecoense", "Ceara", "Sport", "Atletico-GO", "Botafogo-SP", "CRB", "Criciuma",
                "Cuiaba", "Goias", "Nautico", "Operario-PR", "Sao Bernardo", "Athletic"]
ACESSOS_DA_C = ["Maringa", "Ferroviaria", "Santa Cruz", "Inter de Limeira"]
# O Transfermarkt lista 1 goleiro no Ceara (o FotMob lista 3, sem valor de mercado no TM): o motor completa as reservas
# ao abrir o mundo, e o teste do mundo novo confere que o clube fecha com 3.
POUCOS_GOLEIROS = {"Ceara": 1}
# Homonimos de verdade (ids e datas de nascimento diferentes no Transfermarkt), nao repeticao:
# Vitao do Flamengo (02/02/2000, TM 428783) e Vitao do Cuiaba (17/09/2000, TM 982039).
HOMONIMOS_VERIFICADOS = {("vitao", 26, "ZAG"): ["Flamengo", "Cuiaba"]}
EMB = json.loads(zlib.decompress(base64.b64decode(eng.ELENCOS_EMBUTIDOS)).decode("utf-8"))


def _n(x):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode().lower()).strip()


def _jog(clube, nome):
    achados = [j for j in EMB[clube] if j["nome"] == nome]
    assert achados, "%s nao esta no %s" % (nome, clube)
    return achados[0]


class TestSerieB2027(unittest.TestCase):
    def test_os_16_clubes_tem_elenco_real(self):
        for c in SERIE_B_REAL:
            self.assertIn(c, EMB)
            self.assertGreaterEqual(len(EMB[c]), 22, c)
            self.assertGreaterEqual(sum(1 for j in EMB[c] if j["pos"] == "GOL"), POUCOS_GOLEIROS.get(c, 3), c)
            for j in EMB[c]:
                self.assertIn(j["pos"], ("GOL", "ZAG", "LAT", "VOL", "MEI", "ATA"), (c, j))
                self.assertTrue(16 <= j["idade"] <= 46, (c, j))
                self.assertTrue(40 <= j["ovr"] <= 80, (c, j))
                self.assertTrue("pot" not in j or j["pot"] >= j["ovr"], (c, j))

    def test_sem_jogador_repetido_entre_a_e_b(self):
        vistos = collections.defaultdict(list)
        for c in SERIE_A_2027 + SERIE_B_REAL:
            ids = collections.Counter((_n(j["nome"]), j["idade"]) for j in EMB[c])
            self.assertFalse([k for k, v in ids.items() if v > 1], "repetido dentro do %s" % c)
            for j in EMB[c]:
                vistos[(_n(j["nome"]), j["idade"], j["pos"])].append(c)
        repetidos = {k: v for k, v in vistos.items() if len(v) > 1}
        self.assertEqual(repetidos, HOMONIMOS_VERIFICADOS)

    def test_as_tres_copias_velhas_que_a_etapa_1_deixou_sairam(self):
        for clube, nome in (("Criciuma", "Leo Mana"), ("Cuiaba", "Denilson"), ("Botafogo-SP", "Marco Antonio")):
            self.assertNotIn(nome, [j["nome"] for j in EMB[clube]], clube)

    def test_rebaixados_da_a_seguem_na_b_com_os_melhores_da_serie_a(self):
        self.assertGreaterEqual(_jog("Botafogo", "Danilo")["ovr"], 74)             # nota 7,24 na A, 12 G+A
        self.assertGreaterEqual(_jog("Internacional", "Alan Patrick")["ovr"], 73)

    def test_destaques_da_serie_b_sobem(self):
        self.assertGreaterEqual(_jog("Operario-PR", "Gabriel Boschilia")["ovr"], 73)   # nota 7,64 e 17 G+A (64 antes)
        self.assertGreaterEqual(_jog("CRB", "Dada")["ovr"], 71)                        # nota 7,48 e 12 G+A (60 antes)
        self.assertGreaterEqual(_jog("Botafogo-SP", "Everton Morelli")["ovr"], 71)     # 14 G+A em 2937' (60 antes)

    def test_medalhoes_que_nao_jogam_caem(self):
        self.assertLessEqual(_jog("Internacional", "Antonio Sanabria")["ovr"], 70)     # 102 minutos na A (74 antes)
        self.assertLessEqual(_jog("Botafogo", "Kaio Pantaleao")["ovr"], 70)            # 213 minutos na A (74 antes)

    def test_rebaixados_para_a_c_voltam_a_ser_gerados(self):
        for clube in ("Avai", "America-MG"):
            self.assertNotIn(clube, EMB)

    def test_os_acessos_da_c_seguem_gerados(self):
        for clube in ACESSOS_DA_C:
            self.assertNotIn(clube, EMB)

    def test_o_mundo_novo_abre_com_esses_elencos(self):
        eng.rng.seed(11)
        G = eng.criar_mundo("Teste Serie B 2027")
        por_nome = {c["nome"]: c for c in G["clubes"].values() if c["divisao"] in "ABCD"}      # ha um Athletic na Espanha
        for nome in SERIE_B_REAL:
            c = por_nome[nome]
            self.assertEqual(c["divisao"], "B", nome)
            nomes = {G["jogadores"][p]["nome"] for p in c["elenco"]}
            self.assertGreaterEqual(len(nomes & {j["nome"] for j in EMB[nome]}), 20, nome)
            self.assertGreaterEqual(sum(1 for p in c["elenco"] if G["jogadores"][p]["pos"] == "GOL"), 3, nome)
        for nome in ACESSOS_DA_C:
            c = por_nome[nome]
            self.assertEqual(c["divisao"], "B", nome)
            self.assertGreaterEqual(len(c["elenco"]), 18, nome)


if __name__ == "__main__":
    unittest.main()
