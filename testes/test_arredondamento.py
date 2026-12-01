# -*- coding: utf-8 -*-
"""Numero com casa decimal vindo do cliente: arredonda (meio para cima) e AVISA.

Antes int() cortava 50,9 para 50 em silencio. Agora 50,9 e 50,5 viram 51, 50,4 vira 50, e a
resposta traz o aviso no `recado` (a tela ja mostra o recado). Inteiro nao avisa; texto, NaN e
Infinity continuam recusados.
"""

import os
import unittest

import apoio

eng = apoio.eng
from api import dto, mercado, numeros  # noqa: E402


class TestArredondar(unittest.TestCase):
    def test_meio_para_cima_e_nao_para_par(self):
        # o round() do Python daria 2, 50 e 0 (meio para par): aqui sobe sempre
        for entrada, esperado in ((50.9, 51), (50.5, 51), (50.4, 50), (2.5, 3), (0.5, 1), (1.5, 2),
                                  (0.49, 0), (1e15 + 0.5, int(1e15) + 1)):
            valor, arredondou = numeros.arredondar(entrada)
            self.assertEqual(valor, esperado, entrada)
            self.assertTrue(arredondou, entrada)

    def test_inteiro_nao_e_arredondado(self):
        for entrada in (51, 51.0, "51", 0, 10 ** 30):
            self.assertFalse(numeros.arredondar(entrada)[1], entrada)
        self.assertEqual(numeros.arredondar(51.0)[0], 51)
        self.assertEqual(numeros.arredondar(10 ** 30)[0], 10 ** 30)

    def test_texto_numerico_arredonda_e_texto_comum_e_recusado(self):
        self.assertEqual(numeros.arredondar("50.9"), (51, True))
        for lixo in ("abc", "", None, float("nan"), float("inf"), float("-inf"), 1e999, [1], {}):
            with self.assertRaises((TypeError, ValueError, OverflowError), msg=repr(lixo)):
                numeros.arredondar(lixo)


class TestArredondamentoNasRotas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(1127)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Arredonda"})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "B"][0]["id"]})

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def clube(self):
        G = apoio.SESSAO.exigir()
        return G["clubes"][G["clube"]]

    # ------------------------------------------------------------------- preco
    def preco(self, valor, status=200):
        return apoio.chamar("POST", "/api/estadio/preco", {"preco": valor}, status=status)

    def test_preco_50_9_vira_51_e_avisa(self):
        r = self.preco(50.9)
        self.assertEqual(self.clube()["preco"], 51)
        self.assertTrue(r["recado"].startswith("Arredondado para R$ 51."), r["recado"])
        self.assertIn("Ingresso a R$ 51", r["recado"])

    def test_preco_50_5_vira_51_e_nao_50(self):
        r = self.preco(50.5)
        self.assertEqual(self.clube()["preco"], 51)
        self.assertIn("Arredondado para R$ 51", r["recado"])

    def test_preco_50_4_vira_50_e_avisa(self):
        r = self.preco(50.4)
        self.assertEqual(self.clube()["preco"], 50)
        self.assertIn("Arredondado para R$ 50", r["recado"])

    def test_preco_inteiro_nao_avisa(self):
        for valor in (50, 50.0):
            r = self.preco(valor)
            self.assertEqual(self.clube()["preco"], 50)
            self.assertNotIn("Arredondado", r["recado"])
            self.assertTrue(r["recado"].startswith("Ingresso a R$ 50"), r["recado"])

    def test_preco_texto_nan_e_infinito_sao_recusados(self):
        antes = self.clube()["preco"]
        for lixo in ("abc", "", None, float("nan"), float("inf"), 1e999):
            r = self.preco(lixo, status=400)
            self.assertIn("erro", r)
        self.assertEqual(self.clube()["preco"], antes)

    def test_aviso_diz_o_valor_arredondado_e_o_recado_o_que_valeu_depois_da_faixa(self):
        r = self.preco(dto.PRECO_MAX + 0.5)
        self.assertEqual(self.clube()["preco"], dto.PRECO_MAX)
        self.assertIn("Arredondado para R$ %d" % (dto.PRECO_MAX + 1), r["recado"])
        self.assertIn("Ingresso a R$ %d" % dto.PRECO_MAX, r["recado"])

    # -------------------------------------------------------------- mensalidade
    def test_mensalidade_decimal_arredonda_e_avisa(self):
        s = apoio.chamar("GET", "/api/financas")["tela"]["socios"]
        base = s["referencia"]
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": base + 0.5})
        self.assertTrue(r["recado"].startswith("Arredondado para R$ %d." % (base + 1)), r["recado"])
        self.assertEqual(r["tela"]["socios"]["mensalidade"], base + 1)
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": base})
        self.assertNotIn("Arredondado", r["recado"])
        apoio.chamar("POST", "/api/financas/mensalidade", {"valor": "abc"}, status=400)

    # -------------------------------------------------------------------- obra
    def test_obra_com_lugares_decimais_avisa_na_confirmacao(self):
        self.clube()["dinheiro"] = 10 ** 9
        r = apoio.chamar("POST", "/api/estadio/obra", {"lugares": dto.LUGARES_MIN + 0.5})
        texto = r["confirmar"]["texto"]
        self.assertTrue(texto.startswith("Arredondado para %s lugares." % dto.milhar(dto.LUGARES_MIN + 1)), texto)
        r = apoio.chamar("POST", "/api/estadio/obra", {"lugares": dto.LUGARES_MIN})
        self.assertNotIn("Arredondado", r["confirmar"]["texto"])

    # ------------------------------------------------------------------ credito
    def test_credito_decimal_arredonda_e_avisa(self):
        self.clube()["dinheiro"] = 10 ** 9
        r = apoio.chamar("POST", "/api/credito", {"acao": "tomar", "valor": 1000000.5, "meses": 12})
        self.assertTrue(r["recado"].startswith("Arredondado para R$ 1.000.001."), r["recado"])
        apoio.chamar("POST", "/api/credito", {"acao": "tomar", "valor": float("nan"), "meses": 12}, status=400)

    # ------------------------------------------------------------------ mercado
    def test_mercado_arredonda_meio_para_cima_e_nao_corta(self):
        self.assertEqual(mercado._inteiro(50.9), 51)
        self.assertEqual(mercado._inteiro(50.5), 51)
        self.assertEqual(mercado._inteiro(50.4), 50)
        self.assertEqual(mercado._inteiro(51), 51)
        self.assertEqual(mercado._inteiro(-3.2, 7), 0)          # nunca negativo, como antes
        for lixo in ("abc", None, float("nan"), float("inf")):
            self.assertEqual(mercado._inteiro(lixo, 9), 9)      # texto, NaN e Infinity: o padrao

    def test_aviso_da_proposta_lista_so_o_que_foi_arredondado(self):
        self.assertEqual(mercado.aviso_de_arredondamento({"salario": 100000, "anos": 3}), "")
        self.assertEqual(mercado.aviso_de_arredondamento(None), "")
        aviso = mercado.aviso_de_arredondamento({"salario": 100000.5, "valor": 2000000, "pct": 40.5})
        self.assertTrue(aviso.startswith("Arredondado: o salario para ") and "o percentual para 41" in aviso, aviso)
        self.assertNotIn("o valor", aviso)

    def test_proposta_com_decimal_leva_o_aviso_na_fala_da_mesa(self):
        G = apoio.SESSAO.exigir()
        meu = G["clube"]
        livre = next(j for j in G["jogadores"].values() if j["clube"] is None)
        r = apoio.chamar("POST", "/api/mercado/propor",
                         {"tipo": "compra", "id": livre["id"], "proposta": {"salario": 1000.5, "anos": 2}})
        self.assertTrue(any(f.startswith("Arredondado: o salario para") for f in r["mesa"]["falas"]), r["mesa"]["falas"])
        self.assertEqual(G["clube"], meu)


if __name__ == "__main__":
    unittest.main()
