# -*- coding: utf-8 -*-
"""E4 (2026-12-02): desconto de potencial e teto de salario so nas series brasileiras.

Medido em testes/variantes_economia.py (L3BR d=12 + L2a). Aqui o que a regra promete:
- quem nasce em clube/base A-D sai com POT_DESCONTO_BR a menos no potencial (nunca abaixo do overall);
- Europa e demais ligas ficam como estavam;
- a IA brasileira nao paga salario acima de MULT x alvo x receita do mes / 28 (contratacao, renovacao,
  transferencia); o clube do usuario negocia como antes;
- nada retroativo: save antigo e jogador que ja existe nao mudam, e salvar/abrir devolve o mesmo mundo.
"""

import copy
import os
import unittest

import apoio

eng = apoio.eng


def _mundo(seed, desconto):
    antes = eng.POT_DESCONTO_BR
    eng.POT_DESCONTO_BR = desconto
    try:
        eng.rng.seed(seed)
        return eng.criar_mundo("Teste E4")
    finally:
        eng.POT_DESCONTO_BR = antes


class TestConstantes(unittest.TestCase):
    def test_valores_aprovados(self):
        self.assertEqual(eng.POT_DESCONTO_BR, 12)
        self.assertEqual(eng.TETO_SALARIO_ALVO, {"A": 0.35, "B": 0.50, "C": 0.50, "D": 0.50})
        self.assertEqual(eng.TETO_SALARIO_MULT, 2.2)


class TestPotencial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.sem = _mundo(515, 0)
        cls.com = _mundo(515, 12)

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_potencial_br_desconta_e_nao_passa_do_overall(self):
        c = next(x for x in self.com["clubes"].values() if x["divisao"] == "B")
        self.assertEqual(eng.potencial_br(c, 60, 80), 68)
        self.assertEqual(eng.potencial_br(c, 60, 66), 60)       # piso: o overall
        self.assertEqual(eng.potencial_br(c, 60, 60), 60)

    def test_fora_do_brasil_nao_muda(self):
        ext = next(x for x in self.com["clubes"].values() if eng.de_liga_ext(x))
        self.assertEqual(eng.potencial_br(ext, 60, 80), 80)
        ex = next(x for x in self.com["clubes"].values() if x["divisao"] == "EX")
        self.assertEqual(eng.potencial_br(ex, 60, 80), 80)

    def test_mundo_novo_desconta_so_clube_brasileiro(self):
        """Mesma semente, com e sem desconto: o elenco das series A-D perde ate 12 de potencial, o resto igual."""
        self.assertEqual(set(self.sem["jogadores"]), set(self.com["jogadores"]))
        vistos_br = vistos_fora = 0
        for cid, c in self.com["clubes"].items():
            for p in c["elenco"]:
                a, b = self.sem["jogadores"][p], self.com["jogadores"][p]
                self.assertEqual(a["ovr"], b["ovr"])
                if c["divisao"] in eng.DIVISOES_BR:
                    vistos_br += 1
                    self.assertEqual(b["pot"], max(b["ovr"], a["pot"] - 12) if not eng.da_base(b) else b["pot"], (cid, p))
                    self.assertGreaterEqual(b["pot"], b["ovr"])
                else:
                    vistos_fora += 1
                    self.assertEqual(a["pot"], b["pot"], (cid, p))
        self.assertGreater(vistos_br, 1000)
        self.assertGreater(vistos_fora, 1000)

    def test_base_brasileira_nasce_descontada_e_a_de_fora_nao(self):
        def cria(clube_id, desconto, seed=33):
            G = copy.deepcopy(self.com)
            antes = eng.POT_DESCONTO_BR
            eng.POT_DESCONTO_BR = desconto
            try:
                eng.rng.seed(seed)
                j = eng.gerar_cria(G, G["clubes"][clube_id], set(), idade=15)
            finally:
                eng.POT_DESCONTO_BR = antes
            return j
        br = next(c["id"] for c in self.com["clubes"].values() if c["divisao"] == "A")
        ext = next(c["id"] for c in self.com["clubes"].values() if eng.de_liga_ext(c))
        a, b = cria(br, 0), cria(br, 12)
        self.assertEqual(b["pot"], max(b["ovr"], a["pot"] - 12))
        a, b = cria(ext, 0), cria(ext, 12)
        self.assertEqual(a["pot"], b["pot"])

    def test_peneira_brasileira_desconta(self):
        G = copy.deepcopy(self.com)
        br = G["clubes"][next(c["id"] for c in G["clubes"].values() if c["divisao"] == "A")]
        regiao = next(iter(eng.REGIOES_PENEIRA))

        def cand(desconto):
            antes = eng.POT_DESCONTO_BR
            eng.POT_DESCONTO_BR = desconto
            try:
                eng.rng.seed(8)
                return eng._novo_candidato(G, br, regiao, None)
            finally:
                eng.POT_DESCONTO_BR = antes
        a, b = cand(0), cand(12)
        self.assertEqual(b["pot"], max(b["ovr"], a["pot"] - 12))

    def test_save_ida_e_volta_nao_muda_potencial_e_save_antigo_nao_e_mexido(self):
        caminho = os.path.join(apoio.TMP, "test_economia_e4_save.json")
        try:
            eng.salvar(self.com, caminho)
            volta = eng.carregar(caminho)
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
        for p, j in self.com["jogadores"].items():
            self.assertEqual(volta["jogadores"][p]["pot"], j["pot"])
            self.assertEqual(volta["jogadores"][p]["salario"], j["salario"])
        # "save antigo": mundo criado sem desconto, aberto com a regra nova: migrar() nao toca em nada
        antigo = copy.deepcopy(self.sem)
        pots = {p: j["pot"] for p, j in antigo["jogadores"].items()}
        sals = {p: j["salario"] for p, j in antigo["jogadores"].items()}
        eng.migrar(antigo)
        self.assertEqual(pots, {p: j["pot"] for p, j in antigo["jogadores"].items()})
        self.assertEqual(sals, {p: j["salario"] for p, j in antigo["jogadores"].items()})


class TestTetoSalario(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.G = _mundo(616, 12)
        cls.G["clube"] = next(c["id"] for c in cls.G["clubes"].values() if c["divisao"] == "A")

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def _ia(self, div):
        return next(c for c in self.G["clubes"].values() if c["divisao"] == div and c["id"] != self.G["clube"])

    def test_formula_do_teto(self):
        for div, alvo in (("A", 0.35), ("B", 0.50), ("C", 0.50), ("D", 0.50)):
            c = self._ia(div)
            esperado = int(2.2 * alvo * eng.receita_mensal(self.G, c) / 28.0)
            self.assertEqual(eng.teto_salario_clube(self.G, c), esperado, div)
            self.assertEqual(eng.limitar_salario(self.G, c, esperado * 10), esperado)
            self.assertEqual(eng.limitar_salario(self.G, c, 100), 100)

    def test_usuario_europa_e_exterior_sem_teto(self):
        self.assertIsNone(eng.teto_salario_clube(self.G, self.G["clubes"][self.G["clube"]]))
        ext = next(c for c in self.G["clubes"].values() if eng.de_liga_ext(c))
        self.assertIsNone(eng.teto_salario_clube(self.G, ext))
        ex = next(c for c in self.G["clubes"].values() if c["divisao"] == "EX")
        self.assertIsNone(eng.teto_salario_clube(self.G, ex))
        self.assertEqual(eng.limitar_salario(self.G, ext, 99_999_999), 99_999_999)

    def test_transferir_para_clube_da_ia_brasileiro_respeita_o_teto(self):
        G = copy.deepcopy(self.G)
        c = next(x for x in G["clubes"].values() if x["divisao"] == "D" and x["id"] != G["clube"])
        craque = max((j for j in G["jogadores"].values() if j["clube"] and not eng.da_base(j)),
                     key=lambda j: j["ovr"])
        self.assertGreater(eng.salario_de(craque["ovr"]), eng.teto_salario_clube(G, c))
        eng.transferir(G, craque["id"], c["id"], 0)
        self.assertEqual(craque["salario"], eng.teto_salario_clube(G, c))

    def test_transferir_para_o_usuario_e_para_a_europa_nao_limita(self):
        G = copy.deepcopy(self.G)
        craque = max((j for j in G["jogadores"].values() if j["clube"] and not eng.da_base(j)),
                     key=lambda j: j["ovr"])
        ext = next(x for x in G["clubes"].values() if eng.de_liga_ext(x))
        eng.transferir(G, craque["id"], ext["id"], 0)
        self.assertEqual(craque["salario"], eng.salario_de(craque["ovr"]))
        eng.transferir(G, craque["id"], G["clube"], 0)
        self.assertEqual(craque["salario"], eng.salario_de(craque["ovr"]))

    def test_exigencia_da_ia_respeita_o_teto_e_a_do_usuario_nao_muda(self):
        G = copy.deepcopy(self.G)
        craque = max((j for j in G["jogadores"].values() if j["clube"] and not eng.da_base(j)),
                     key=lambda j: j["ovr"])
        c = next(x for x in G["clubes"].values() if x["divisao"] == "D" and x["id"] != G["clube"])
        self.assertLessEqual(eng.exigencia_salarial(G, craque, c), eng.teto_salario_clube(G, c))
        meu = G["clubes"][G["clube"]]
        com_teto_infinito = copy.deepcopy(G)
        antes = eng.TETO_SALARIO_MULT
        eng.TETO_SALARIO_MULT = 1e9
        try:
            sem = eng.exigencia_salarial(com_teto_infinito, com_teto_infinito["jogadores"][craque["id"]],
                                         com_teto_infinito["clubes"][meu["id"]])
        finally:
            eng.TETO_SALARIO_MULT = antes
        self.assertEqual(eng.exigencia_salarial(G, craque, meu), sem)

    def test_renovacao_da_ia_respeita_o_teto(self):
        G = copy.deepcopy(self.G)
        c = next(x for x in G["clubes"].values() if x["divisao"] == "D" and x["id"] != G["clube"])
        alvo = max((G["jogadores"][p] for p in c["elenco"] if not eng.da_base(G["jogadores"][p])),
                   key=lambda j: j["ovr"])
        alvo["ovr"] = 85                # craque na D: o salario de mercado passa do teto
        teto = eng.teto_salario_clube(G, c)
        self.assertGreater(eng.salario_de(alvo["ovr"]), teto)
        cabe = eng.cabe_na_folha
        eng.cabe_na_folha = lambda *a, **k: True         # o teste e do teto, nao da folha
        try:
            for outro in G["jogadores"].values():
                if outro["id"] != alvo["id"]:
                    outro["contrato"] = max(1, outro["contrato"])
            for tentativa in range(40):
                eng.rng.seed(tentativa)
                alvo["contrato"] = 0
                alvo["salario"] = 1_000
                if alvo["id"] not in c["elenco"]:
                    c["elenco"].append(alvo["id"])
                    alvo["clube"] = c["id"]
                eng.fim_de_contrato(G)
                if alvo["clube"] == c["id"] and alvo["contrato"] > 0:
                    break
        finally:
            eng.cabe_na_folha = cabe
        self.assertGreater(alvo["contrato"], 0)
        self.assertEqual(alvo["salario"], teto)


if __name__ == "__main__":
    unittest.main()
