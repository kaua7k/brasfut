# -*- coding: utf-8 -*-
"""Situacao inicial dos clubes brasileiros (2026-12-03): moral do elenco e caixa de abertura pela vida real.

Os fatos estao em dados_clubes.SITUACAO_2026; o motor deriva moral e caixa (brasfut.situacao_inicial). O que
a regra promete:
- so carreira nova: o efeito e so em criar_mundo, depois dos elencos; save aberto nao muda;
- nao sorteia e nao mexe em overall, potencial, reputacao nem receita: o mundo e o de antes, com moral e
  caixa deslocados;
- boa fase abre com moral alta e o que ficou abaixo da reputacao com moral baixa; clube sem dado fica como era;
- divida alta abre com caixa menor, sem divida com folga; o Santos abre com moral de boa fase sem virar o mais rico.
"""

import copy
import statistics as st
import unittest

import apoio

eng = apoio.eng


def _mundo(seed, com_situacao):
    real = eng.situacao_clubes
    if not com_situacao:
        eng.situacao_clubes = lambda: {}
    try:
        eng.rng.seed(seed)
        return eng.criar_mundo("Teste Situacao")
    finally:
        eng.situacao_clubes = real


def _clube(G, nome):
    return next(c for c in G["clubes"].values() if c["nome"] == nome)


def _moral(G, c):
    return st.mean(G["jogadores"][p]["moral"] for p in c["elenco"])


class TestRegra(unittest.TestCase):
    def test_moral_sobe_com_boa_fase_e_cai_com_queda(self):
        s = eng.situacao_clubes()
        self.assertGreater(eng.moral_inicial_delta(s["Cruzeiro"], 9), 0)
        self.assertLess(eng.moral_inicial_delta(s["Botafogo"], 3), 0)
        self.assertLess(eng.moral_inicial_delta(s["Internacional"], 7), 0)

    def test_moral_e_limitada(self):
        extremo = {"pos": 20, "forma": "DDDDD"}
        self.assertEqual(eng.moral_inicial_delta(extremo, 1), -eng.MORAL_INICIAL_MAX)
        topo = {"pos": 1, "forma": "VVVVV"}
        self.assertEqual(eng.moral_inicial_delta(topo, 20), eng.MORAL_INICIAL_MAX)

    def test_sem_posicao_nao_mexe_na_moral(self):
        self.assertEqual(eng.moral_inicial_delta({"liq": 100}, 0), 0)

    def test_caixa_por_divida(self):
        self.assertEqual(eng.caixa_inicial_mult({}), 1.0)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 0}), eng.CAIXA_SEM_DIVIDA)
        # razao divida/receita: <0,35 folga, <1 normal, <2 alta, acima disso critica
        self.assertEqual(eng.caixa_inicial_mult({"liq": 200, "rec": 1000}), 1.3)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 600, "rec": 1000}), 1.0)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 1500, "rec": 1000}), 0.6)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 3000, "rec": 1000}), 0.35)
        # sem receita na fonte vale o valor em R$ milhoes
        self.assertEqual(eng.caixa_inicial_mult({"liq": 200}), 1.3)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 500}), 1.0)
        self.assertEqual(eng.caixa_inicial_mult({"liq": 900}), 0.6)

    def test_tabela_cobre_a_serie_a_de_2026(self):
        s = eng.situacao_clubes()
        for serie in ("A", "B", "C"):
            posicoes = sorted(v["pos"] for v in s.values() if v.get("pos") and v.get("serie", "A") == serie)
            self.assertEqual(posicoes, list(range(1, 21)), serie)
        for nome, v in s.items():
            if v.get("pos"):
                self.assertEqual(len(v["forma"]), 5, nome)
                self.assertTrue(set(v["forma"]) <= set("VED"), nome)

    def test_a_ordem_pela_reputacao_vale_dentro_da_serie_de_2026(self):
        # um clube da B medido contra os da A subiria sempre na "expectativa": a conta tem que usar a B
        s = eng.situacao_clubes()
        self.assertEqual(s["Novorizontino"]["serie"], "B")
        # lider da B com 4 vitorias: moral alta mesmo sendo o 20o em reputacao entre os 40
        self.assertGreater(eng.moral_inicial_delta(s["Novorizontino"], 18), 0)
        # lanterna da B em 20o na reputacao entre os da B: so a posicao e a forma puxam para baixo
        self.assertLess(eng.moral_inicial_delta(s["Ponte Preta"], 20), 0)


class TestMundoNovo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.antes = _mundo(11, False)
        cls.depois = _mundo(11, True)

    def test_overall_potencial_e_reputacao_ficam_iguais(self):
        for pid, j in self.antes["jogadores"].items():
            k = self.depois["jogadores"][pid]
            self.assertEqual((j["ovr"], j["pot"], j["nome"], j["clube"]), (k["ovr"], k["pot"], k["nome"], k["clube"]))
        for cid, c in self.antes["clubes"].items():
            self.assertEqual(c["reputacao"], self.depois["clubes"][cid]["reputacao"])

    def test_clube_sem_dado_fica_como_era(self):
        sits = eng.situacao_clubes()
        for cid, c in self.antes["clubes"].items():
            if c["nome"] in sits and eng.brasileiro(c):
                continue
            d = self.depois["clubes"][cid]
            self.assertEqual(c["dinheiro"], d["dinheiro"], c["nome"])
            self.assertEqual([self.antes["jogadores"][p]["moral"] for p in c["elenco"]],
                             [self.depois["jogadores"][p]["moral"] for p in d["elenco"]], c["nome"])

    def test_bom_e_mau_momento(self):
        d, a = self.depois, self.antes
        self.assertGreater(_moral(d, _clube(d, "Cruzeiro")), _moral(a, _clube(a, "Cruzeiro")) + 5)
        self.assertLess(_moral(d, _clube(d, "Botafogo")), _moral(a, _clube(a, "Botafogo")) - 5)
        # o Internacional perde exatamente 5 por jogador: a media cai 5 na conta exata e o float erra por ~1e-14
        self.assertLessEqual(_moral(d, _clube(d, "Internacional")), _moral(a, _clube(a, "Internacional")) - 5 + 1e-9)
        self.assertGreater(_moral(d, _clube(d, "Cruzeiro")), _moral(d, _clube(d, "Botafogo")) + 10)

    def test_santos_boa_fase_sem_virar_o_mais_rico(self):
        d, a = self.depois, self.antes
        santos = _clube(d, "Santos")
        self.assertGreaterEqual(_moral(d, santos), _moral(a, _clube(a, "Santos")) + 3)
        caixas = sorted((c["dinheiro"] for c in d["clubes"].values() if c["divisao"] == "A"), reverse=True)
        self.assertGreater(caixas.index(santos["dinheiro"]), 8)         # fora do top 9 em caixa
        self.assertEqual(santos["reputacao"], _clube(a, "Santos")["reputacao"])
        self.assertEqual(eng.media_elenco(d, santos), eng.media_elenco(a, _clube(a, "Santos")))

    def test_endividado_abre_com_menos_caixa_e_sem_divida_com_mais(self):
        d, a = self.depois, self.antes
        for nome in ("Atletico-MG", "Corinthians", "Botafogo", "Santos"):
            self.assertLess(_clube(d, nome)["dinheiro"], _clube(a, nome)["dinheiro"], nome)
        for nome in ("Flamengo", "Bahia", "Mirassol"):
            self.assertGreater(_clube(d, nome)["dinheiro"], _clube(a, nome)["dinheiro"], nome)
        pior = _clube(d, "Atletico-MG")
        self.assertLess(pior["dinheiro"], 0.5 * _clube(a, "Atletico-MG")["dinheiro"])

    def test_ninguem_abre_no_vermelho(self):
        for c in self.depois["clubes"].values():
            self.assertGreater(c["dinheiro"], 0, c["nome"])

    def test_moral_dentro_da_faixa(self):
        for c in self.depois["clubes"].values():
            for p in c["elenco"] + c["base_elenco"]:
                self.assertTrue(5 <= self.depois["jogadores"][p]["moral"] <= 100)

    def test_mesma_semente_mesmo_mundo(self):
        outro = _mundo(11, True)
        self.assertEqual({k: v["dinheiro"] for k, v in self.depois["clubes"].items()},
                         {k: v["dinheiro"] for k, v in outro["clubes"].items()})
        self.assertEqual({k: v["moral"] for k, v in self.depois["jogadores"].items()},
                         {k: v["moral"] for k, v in outro["jogadores"].items()})


class TestAcessosERebaixados2027(unittest.TestCase):
    """Quem subiu abre em alta e quem caiu abre em baixa, na serie nova (docs/mundo-2027.md, etapa 2)."""

    @classmethod
    def setUpClass(cls):
        cls.antes = _mundo(11, False)
        cls.depois = _mundo(11, True)

    def _dif(self, nome):
        return _moral(self.depois, _clube(self.depois, nome)) - _moral(self.antes, _clube(self.antes, nome))

    def test_acessos_da_b_para_a_abrem_com_moral_acima_do_que_era(self):
        for nome in ("Novorizontino", "Juventude"):
            self.assertGreater(self._dif(nome), 2, nome)
        # o Fortaleza tinha a maior reputacao da B e fechou em 4o: sobe, mas pouco
        self.assertGreater(self._dif("Fortaleza"), 0)
        for nome in ("Novorizontino", "Juventude", "Fortaleza", "Vila Nova"):
            self.assertEqual(_clube(self.depois, nome)["divisao"], "A", nome)

    def test_rebaixados_da_b_para_a_c_abrem_com_moral_abaixo_do_que_era(self):
        for nome in ("Ponte Preta", "America-MG", "Londrina"):
            self.assertLess(self._dif(nome), -2, nome)
            self.assertEqual(_clube(self.depois, nome)["divisao"], "C", nome)

    def test_rebaixados_da_a_para_a_b_seguem_em_baixa(self):
        for nome in ("Botafogo", "Internacional", "Remo", "Chapecoense"):
            self.assertLess(self._dif(nome), -2, nome)
            self.assertEqual(_clube(self.depois, nome)["divisao"], "B", nome)

    def test_a_forma_pesa_dentro_da_b(self):
        # mesma serie, posicao parecida: 5 derrotas seguidas (Cuiaba, 14o) abre abaixo de quem fechou invicto (Goias, 8o)
        self.assertLess(self._dif("Cuiaba"), self._dif("Goias"))

    def test_acessos_da_c_para_a_b_abrem_em_alta(self):
        for nome in ("Maringa", "Ferroviaria", "Santa Cruz", "Inter de Limeira"):
            self.assertGreater(self._dif(nome), 2, nome)
            self.assertEqual(_clube(self.depois, nome)["divisao"], "B", nome)

    def test_rebaixados_da_c_para_a_d_abrem_em_baixa(self):
        for nome in ("Itabaiana", "Confianca"):
            self.assertLess(self._dif(nome), -2, nome)
            self.assertEqual(_clube(self.depois, nome)["divisao"], "D", nome)

    def test_clube_que_veio_da_d_nao_ganha_moral_sem_dado(self):
        # a D de 2026 tem 96 clubes em varios grupos e nenhuma fonte por clube: fica como era
        for nome in ("ABC", "CSA", "Tombense", "Sampaio Correa"):
            self.assertEqual(self._dif(nome), 0, nome)


class TestSaveAberto(unittest.TestCase):
    def test_abrir_save_nao_reaplica_a_situacao(self):
        G = _mundo(23, True)
        antes = copy.deepcopy({k: v["dinheiro"] for k, v in G["clubes"].items()})
        moral = {k: v["moral"] for k, v in G["jogadores"].items()}
        eng.migrar(G)
        self.assertEqual(antes, {k: v["dinheiro"] for k, v in G["clubes"].items()})
        self.assertEqual(moral, {k: v["moral"] for k, v in G["jogadores"].items()})

    def test_save_antigo_sem_nada_novo_abre(self):
        # a regra nao guarda campo nenhum: o save nao ganha chave por causa dela
        G = _mundo(23, True)
        for c in G["clubes"].values():
            self.assertNotIn("situacao", c)
        self.assertNotIn("situacao", G)


if __name__ == "__main__":
    unittest.main()
