# -*- coding: utf-8 -*-
"""Gravar menos no celular (D1): no navegador (api/navegador.py) as rotas LEVES so marcam o save como
sujo e a gravacao vem depois (`gravar()`: ocioso de 4 s, aba escondida, Salvar); as IMPORTANTES gravam
antes de responder. So o navegador adia: o servidor (rotas.despachar direto) grava a cada clique.
Contador = quantas vezes o motor escreveu o save de verdade. Tudo em pasta temporaria."""

import json
import os
import shutil
import tempfile
import unittest

import apoio
from api import dto, navegador as nav, rotas

eng = apoio.eng
SESSAO = apoio.SESSAO


class TestAdiarGravacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.save_antes, cls.base_antes, cls.pasta_antes = eng.SAVE, SESSAO._save_base, nav.PASTA
        cls.flag_antes = eng.COMPRIMIR_SAVE
        cls.pasta = tempfile.mkdtemp(prefix="brasfut-adiar-", dir=apoio.TMP)
        nav.iniciar(cls.pasta)
        eng.rng.seed(3131)
        clubes = cls.pedir("POST", "/api/novo", {"nome": "Adiar", "opcoes": {"sem_demissao": True}, "slot": 1})["corpo"]["clubes"]
        cls.pedir("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})

    @classmethod
    def tearDownClass(cls):
        eng.SAVE, SESSAO._save_base, nav.PASTA = cls.save_antes, cls.base_antes, cls.pasta_antes
        eng.COMPRIMIR_SAVE = cls.flag_antes
        shutil.rmtree(cls.pasta, ignore_errors=True)
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    @staticmethod
    def pedir(metodo, caminho, corpo=None):
        r = json.loads(nav.pedido(metodo, caminho, None if corpo is None else json.dumps(corpo)))
        return r

    def setUp(self):
        # garante que cada teste parte do disco em dia e do slot 1 aberto
        if SESSAO.G is None or SESSAO.slot != 1:
            self.pedir("POST", "/api/abrir", {"slot": 1})
        nav.gravar()
        real = nav._salvar_original
        self.escritas = 0
        self.real = real

        def contado(G, caminho=None):
            self.escritas += 1
            return real(G, caminho)

        nav._salvar_original = contado
        self.addCleanup(setattr, nav, "_salvar_original", real)

    def preco_novo(self):
        atual = SESSAO.clube["preco"]
        return atual + 1 if atual < dto.PRECO_MAX else atual - 1

    def preco_no_disco(self):
        return eng.carregar(eng.SAVE)["clubes"][SESSAO.G["clube"]]["preco"]

    def mexer_preco(self):
        novo = self.preco_novo()
        r = self.pedir("POST", "/api/estadio/preco", {"preco": novo})
        self.assertEqual(r["status"], 200)
        return novo, r

    # ------------------------------------------------------------------ rota leve
    def test_rota_leve_nao_grava_e_marca_sujo(self):
        antigo = SESSAO.clube["preco"]
        novo, r = self.mexer_preco()
        self.assertEqual(self.escritas, 0, "a rota leve gravou o save")
        self.assertTrue(r["sujo"])
        self.assertFalse(r["gravou"], "nada mudou no disco: o IndexedDB nao precisa sincronizar")
        self.assertEqual(SESSAO.clube["preco"], novo)
        self.assertEqual(self.preco_no_disco(), antigo, "o disco ja tem a mexida")

    def test_get_nunca_grava_nem_limpa_o_sujo(self):
        self.mexer_preco()
        r = self.pedir("GET", "/api/painel")
        self.assertEqual(self.escritas, 0)
        self.assertTrue(r["sujo"])

    def test_rota_leve_com_erro_nao_deixa_sujo(self):
        r = self.pedir("POST", "/api/estadio/preco", {"preco": "abc"})
        self.assertEqual(r["status"], 400)
        self.assertFalse(r["sujo"])
        self.assertEqual(self.escritas, 0)

    def test_servidor_nao_adia(self):
        # o server.py chama rotas.despachar direto: la cada clique grava, como sempre
        novo = self.preco_novo()
        rotas.despachar("POST", "/api/estadio/preco", {"preco": novo})
        self.assertEqual(self.escritas, 1)
        self.assertEqual(self.preco_no_disco(), novo)

    # ------------------------------------------------------------------ gravar()
    def test_gravar_escreve_uma_vez_e_zera_o_sujo(self):
        novo, _ = self.mexer_preco()
        self.mexer_preco()      # duas mexidas leves, uma gravacao
        r = json.loads(nav.gravar())
        self.assertEqual((r["gravou"], r["sujo"]), (True, False))
        self.assertEqual(self.escritas, 1)
        self.assertEqual(self.preco_no_disco(), SESSAO.clube["preco"])
        r = json.loads(nav.gravar())
        self.assertEqual((r["gravou"], self.escritas), (False, 1), "sem sujo nao grava")

    # ------------------------------------------------------------------ rota importante
    def test_importante_grava_uma_vez_e_leva_a_mexida_junto(self):
        novo, _ = self.mexer_preco()
        r = self.pedir("POST", "/api/salvar")
        self.assertEqual(self.escritas, 1, "gravou em dobro (o sujo e a rota)")
        self.assertFalse(r["sujo"])
        self.assertTrue(r["gravou"])
        self.assertEqual(self.preco_no_disco(), novo)

    def test_avancar_nao_forca_o_flush_e_o_segundo_avanco_leva_a_mexida_junto(self):
        # E3: o avanco de semana grava a cada 2 avancos (test_salvar_a_cada_2.py); o 1o fica sujo, o 2o grava tudo
        novo, _ = self.mexer_preco()
        semana = SESSAO.G["semana"]
        r = self.pedir("POST", "/api/avancar", {"confirmar": True})
        self.assertEqual(r["status"], 200)
        self.assertEqual(self.escritas, 0, "o 1o avanco gravou")
        self.assertTrue(r["sujo"])
        r = self.pedir("POST", "/api/avancar", {"confirmar": True})
        self.assertEqual(r["status"], 200)
        self.assertEqual(self.escritas, 1)
        self.assertFalse(r["sujo"])
        no_disco = eng.carregar(eng.SAVE)
        self.assertEqual(no_disco["clubes"][SESSAO.G["clube"]]["preco"], novo)
        self.assertGreater((no_disco["temporada"], no_disco["semana"]), (SESSAO.G["temporada"], semana - 1))

    def test_importante_que_nao_grava_leva_o_sujo_junto(self):
        # /api/config grava so o brasfut_config.json: ainda assim o save sai em dia antes de responder
        novo, _ = self.mexer_preco()
        r = self.pedir("POST", "/api/config", {"escala": 100})
        self.assertEqual(self.escritas, 1)
        self.assertFalse(r["sujo"])
        self.assertEqual(self.preco_no_disco(), novo)

    def test_post_de_leitura_nao_forca_o_flush(self):
        # a previa da formacao (e a mesa, a ficha, as tabelas...) so le: o sujo continua esperando
        self.mexer_preco()
        r = self.pedir("POST", "/api/escalacao/previa", {})
        self.assertEqual(self.escritas, 0, "um POST de leitura gravou o save")
        self.assertTrue(r["sujo"])

    def test_rota_leve_nao_apaga_o_aviso_de_falha_de_save(self):
        eng.FALHA_AO_SALVAR = "OSError: disco cheio"
        self.addCleanup(setattr, eng, "FALHA_AO_SALVAR", None)
        self.mexer_preco()
        self.assertEqual(eng.FALHA_AO_SALVAR, "OSError: disco cheio",
                         "o clique leve apagou o aviso enquanto o save segue sujo")
        nav.gravar()                      # gravou de verdade: o aviso sai
        self.assertIsNone(eng.FALHA_AO_SALVAR)

    def test_trocar_de_carreira_sem_conseguir_gravar_aborta(self):
        novo, _ = self.mexer_preco()
        G = SESSAO.G

        def falha(G2, caminho=None):
            raise OSError("sem espaco")

        nav._salvar_original = falha
        self.addCleanup(setattr, eng, "FALHA_AO_SALVAR", None)
        r = self.pedir("POST", "/api/abrir", {"slot": 1})
        self.assertEqual(r["status"], 400)
        self.assertIn("Nao deu para gravar", r["corpo"]["erro"])
        self.assertIs(SESSAO.G, G, "trocou de carreira sem gravar as mexidas")
        self.assertTrue(r["sujo"])
        self.assertEqual(SESSAO.clube["preco"], novo)

    def test_medir_nao_zera_o_sujo_da_carreira_aberta(self):
        self.mexer_preco()
        nav.medir(1)
        self.assertTrue(nav.sujo(), "a medicao apagou a mexida leve pendente")

    def test_abrir_outro_slot_grava_o_sujo_do_slot_de_antes(self):
        exportado = self.pedir("POST", "/api/save/exportar", {"slot": 1})["corpo"]
        self.pedir("POST", "/api/save/importar", {"dados": exportado["dados"], "slot": 2, "confirmar": True})
        novo, _ = self.mexer_preco()
        caminho1 = SESSAO.caminho_slot(1)
        self.pedir("POST", "/api/abrir", {"slot": 2})
        self.assertEqual(SESSAO.slot, 2)
        self.assertEqual(eng.carregar(caminho1)["clubes"][SESSAO.G["clube"]]["preco"], novo,
                         "a mexida leve do slot 1 se perdeu ao abrir o slot 2")
        self.assertFalse(nav.sujo())
        self.pedir("POST", "/api/abrir", {"slot": 1})
        self.addCleanup(lambda: os.path.exists(SESSAO.caminho_slot(2)) and SESSAO.apagar_slot(2))

    # ------------------------------------------------------------------ a aba morre
    def test_aba_morre_perde_so_a_mexida_leve(self):
        # E3: o avanco grava a cada 2: dois avancos deixam a semana no disco (o 1o ficaria so na memoria)
        self.pedir("POST", "/api/avancar", {"confirmar": True})
        self.pedir("POST", "/api/avancar", {"confirmar": True})        # semana gravada na hora (o 2o avanco)
        semana = SESSAO.G["semana"]
        no_disco = self.preco_no_disco()
        novo, _ = self.mexer_preco()                                     # leve, ainda sujo
        # "a aba morre": nada de gravar(); reabre do disco
        depois = eng.carregar(eng.SAVE)
        self.assertEqual(depois["semana"], semana, "a semana jogada nao pode se perder")
        self.assertEqual(depois["clubes"][SESSAO.G["clube"]]["preco"], no_disco)
        self.assertNotEqual(depois["clubes"][SESSAO.G["clube"]]["preco"], novo,
                            "a mexida leve ja estava no disco: o adiamento nao adiou")


if __name__ == "__main__":
    unittest.main()
