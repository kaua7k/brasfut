# -*- coding: utf-8 -*-
"""POST /api/financas/mensalidade e o cartao de socios em /api/financas.

Confere o contrato (formato do painel, faixa, recado), nao os numeros da regra:
quem fecha os numeros e o motor.
"""

import os
import unittest

import apoio

eng = apoio.eng
CAMPOS = {"numero", "variacao_4sem", "mensalidade", "referencia", "min", "max",
          "receita_mes", "alvo", "tendencia", "causas", "historico", "curva"}


class TestApiMensalidade(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(1127)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Mensalidade"})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "B"][0]["id"]})

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def painel(self):
        return apoio.chamar("GET", "/api/financas")["tela"]["socios"]

    def test_painel_segue_o_contrato(self):
        s = self.painel()
        self.assertTrue(CAMPOS <= set(s), CAMPOS - set(s))
        self.assertIn(s["tendencia"], ("sobe", "cai", "estavel"))
        self.assertEqual(len(s["curva"]), 7)
        self.assertEqual(s["curva"][0]["mensalidade"], s["min"])
        self.assertEqual(s["curva"][-1]["mensalidade"], s["max"])
        self.assertLessEqual(s["min"], s["mensalidade"])
        self.assertLessEqual(s["mensalidade"], s["max"])

    def test_muda_a_mensalidade_e_devolve_a_tela(self):
        s = self.painel()
        novo = s["referencia"] + 5
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": novo})
        self.assertIsInstance(r["recado"], str)
        self.assertTrue(r["recado"])
        self.assertEqual(r["tela"]["socios"]["mensalidade"], novo)
        self.assertEqual(self.painel()["mensalidade"], novo)

    def test_preso_na_faixa(self):
        s = self.painel()
        alto = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": s["max"] * 10})
        self.assertEqual(alto["tela"]["socios"]["mensalidade"], s["max"])
        baixo = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": 1})
        self.assertEqual(baixo["tela"]["socios"]["mensalidade"], s["min"])

    def test_valor_que_nao_e_numero_e_erro_de_uso(self):
        for lixo in ("abc", None, ""):
            r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": lixo}, status=400)
            self.assertIn("erro", r)

    def test_numero_que_nao_cabe_e_400_e_nao_500(self):
        # json.loads aceita 1e999, Infinity e NaN: viram float nao finito
        for rota, campo in (("/api/financas/mensalidade", "valor"), ("/api/estadio/preco", "preco")):
            for lixo in (float("inf"), float("-inf"), float("nan"), 1e999):
                r = apoio.chamar("POST", rota, {campo: lixo}, status=400)
                self.assertIn("erro", r)

    def test_clube_mostra_a_mensalidade(self):
        info = {i["nome"]: i["valor"] for i in apoio.chamar("GET", "/api/clube/ficha")["tela"]["info"]}
        self.assertIn("mensalidade", info["Socios"])


if __name__ == "__main__":
    unittest.main()
