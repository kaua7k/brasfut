# -*- coding: utf-8 -*-
"""E3: o avanco de semana grava o save a cada 2 avancos (api/sessao.py: AVANCOS_POR_GRAVACAO), no servidor e no celular.

Gate pedido pelo Kauã:
- no MAXIMO 1 avanco fica so na memoria (o disco nunca fica mais de 1 semana atras);
- sair/fechar grava: voltar ao menu, Salvar, trocar de slot, abrir de novo, exportar, e o hook de saida do servidor;
- crash simulado: o processo "morre" (le-se o disco sem nenhum flush) e o save e valido e esta a no maximo 1 semana;
  gravar com erro no meio nunca deixa o save pela metade;
- virada do ano e demissao pendente gravam na hora; falha ao gravar nao perde a conta.
Tudo em testes/_tmp: o save real nunca e tocado."""

import json
import os
import shutil
import tempfile
import unittest

import apoio
from api import navegador as nav, rotas, sessao

eng = apoio.eng
SESSAO = apoio.SESSAO


def semana_abs(G):
    return eng.semana_absoluta(G)


def no_disco():
    return eng.carregar(eng.SAVE)


def bytes_de(caminho):
    with open(caminho, "rb") as f:
        return f.read()


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.save_antes, cls.base_antes = eng.SAVE, SESSAO._save_base
        cls.pasta = tempfile.mkdtemp(prefix="brasfut-salvar2-", dir=apoio.TMP)
        eng.SAVE = os.path.join(cls.pasta, "brasfut_save.json")
        SESSAO._save_base = None

    @classmethod
    def tearDownClass(cls):
        eng.SAVE, SESSAO._save_base = cls.save_antes, cls.base_antes
        shutil.rmtree(cls.pasta, ignore_errors=True)
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def carreira_nova(self, seed):
        for n in (1, 2, 3):
            for arq in (SESSAO.caminho_slot(n), eng.caminho_resumo_save(SESSAO.caminho_slot(n))):
                if os.path.exists(arq):
                    os.remove(arq)
        SESSAO.fechar()
        eng.rng.seed(seed)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Salvar2", "opcoes": {"sem_demissao": True}, "slot": 1})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        SESSAO.avancos_sem_gravar = 0

    def contar_escritas(self):
        """Conta quantas vezes o motor escreveu o save do slot aberto."""
        escritas = []
        original = sessao._salvar_do_motor

        def contado(G, caminho=None):
            escritas.append(caminho)
            return original(G, caminho)

        sessao._salvar_do_motor = contado
        self.addCleanup(setattr, sessao, "_salvar_do_motor", original)
        return escritas


class TestMaximoUmAvancoSemGravar(Base):
    def test_a_cada_2_avancos_e_nunca_mais_de_1_para_tras(self):
        self.carreira_nova(2201)
        escritas = self.contar_escritas()
        feitos = []
        for i in range(1, 9):
            apoio.avancar({"leve": True})
            feitos.append(len(escritas))
            atras = semana_abs(SESSAO.G) - semana_abs(no_disco())
            self.assertIn(atras, (0, 1), "o disco ficou %d semanas atras apos o avanco %d" % (atras, i))
            self.assertIn(SESSAO.avancos_sem_gravar, (0, 1))
            self.assertEqual(SESSAO.avancos_sem_gravar, atras)
        # 8 avancos: gravou nos pares (2, 4, 6, 8), nao nos impares
        self.assertEqual(feitos, [0, 1, 1, 2, 2, 3, 3, 4])

    def test_outra_rota_que_grava_poe_o_mundo_em_dia_e_zera_a_conta(self):
        self.carreira_nova(2202)
        apoio.avancar({"leve": True})
        self.assertEqual(SESSAO.avancos_sem_gravar, 1)
        preco = SESSAO.clube["preco"]
        apoio.chamar("POST", "/api/estadio/preco", {"preco": preco + 1 if preco < 100 else preco - 1})   # grava o G inteiro
        self.assertEqual(SESSAO.avancos_sem_gravar, 0)
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))
        apoio.avancar({"leve": True})      # recomeca a conta: este e o 1o
        self.assertEqual(SESSAO.avancos_sem_gravar, 1)

    def test_falha_ao_gravar_nao_perde_a_conta(self):
        self.carreira_nova(2203)
        apoio.avancar({"leve": True})
        original = sessao._salvar_do_motor
        sessao._salvar_do_motor = lambda G, caminho=None: (_ for _ in ()).throw(OSError("disco cheio"))
        try:
            apoio.avancar({"leve": True})         # era o 2o: tenta gravar e falha
            self.assertEqual(SESSAO.avancos_sem_gravar, 2)
            self.assertIn("disco cheio", eng.FALHA_AO_SALVAR or "")
        finally:
            sessao._salvar_do_motor = original
        apoio.avancar({"leve": True})              # o proximo tenta de novo e agora grava
        self.assertEqual(SESSAO.avancos_sem_gravar, 0)
        self.assertIsNone(eng.FALHA_AO_SALVAR)
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))

    def test_virada_do_ano_grava_na_hora(self):
        self.carreira_nova(2204)
        G = SESSAO.G
        for _ in range(90):
            if eng.temporada_encerrada(G):
                break
            apoio.avancar({"leve": True})
        # semana 38 jogada: o proximo avanco e a virada, que grava mesmo sendo o 1o ou o 2o da conta
        SESSAO.avancos_sem_gravar = 0
        apoio.avancar()
        self.assertEqual(SESSAO.avancos_sem_gravar, 0, "a virada do ano nao pode ficar so na memoria")
        self.assertEqual(no_disco()["temporada"], SESSAO.G["temporada"])


class TestSairEFecharGravam(Base):
    def avanco_impar(self, seed):
        self.carreira_nova(seed)
        apoio.avancar({"leve": True})
        self.assertEqual(SESSAO.avancos_sem_gravar, 1)
        self.assertEqual(semana_abs(SESSAO.G) - semana_abs(no_disco()), 1)

    def test_salvar_grava(self):
        self.avanco_impar(2211)
        apoio.chamar("POST", "/api/salvar")
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))
        self.assertEqual(SESSAO.avancos_sem_gravar, 0)

    def test_voltar_ao_menu_grava(self):
        self.avanco_impar(2212)
        semana = semana_abs(SESSAO.G)
        apoio.chamar("POST", "/api/menu")
        self.assertEqual(semana_abs(no_disco()), semana)

    def test_gravar_ao_sair_do_servidor_grava_e_nao_levanta(self):
        self.avanco_impar(2213)
        semana = semana_abs(SESSAO.G)
        self.assertTrue(sessao.gravar_ao_sair())
        self.assertEqual(semana_abs(no_disco()), semana)
        self.assertFalse(sessao.gravar_ao_sair(), "sem avanco pendente nao grava de novo")
        # nunca levanta, mesmo sem jogo aberto
        SESSAO.fechar()
        self.assertFalse(sessao.gravar_ao_sair())

    def test_gravar_ao_sair_nao_trava_se_o_cadeado_esta_preso(self):
        import threading
        self.avanco_impar(2214)
        preso, solto = threading.Event(), threading.Event()

        def segurar():
            with SESSAO.cadeado:
                preso.set()
                solto.wait(10)

        t = threading.Thread(target=segurar)
        t.start()
        preso.wait(5)
        try:
            self.assertFalse(SESSAO.gravar_pendente(espera=0.2), "sair nao pode esperar para sempre por uma requisicao presa")
        finally:
            solto.set()
            t.join()

    def test_abrir_o_mesmo_slot_nao_volta_uma_semana(self):
        self.avanco_impar(2215)
        semana = semana_abs(SESSAO.G)
        apoio.chamar("POST", "/api/abrir", {"slot": 1})
        self.assertEqual(semana_abs(SESSAO.G), semana, "reabrir leu o disco velho e perdeu o avanco")

    def test_trocar_de_slot_grava_no_slot_de_onde_se_sai(self):
        self.avanco_impar(2216)
        semana = semana_abs(SESSAO.G)
        # slot 2 existe (copia do 1): abrir o 2 grava o avanco pendente no slot 1, nao no 2
        shutil.copyfile(SESSAO.caminho_slot(1), SESSAO.caminho_slot(2))
        shutil.copyfile(eng.caminho_resumo_save(SESSAO.caminho_slot(1)), eng.caminho_resumo_save(SESSAO.caminho_slot(2)))
        antes_do_2 = bytes_de(SESSAO.caminho_slot(2))
        apoio.chamar("POST", "/api/abrir", {"slot": 2})
        self.assertEqual(bytes_de(SESSAO.caminho_slot(2)), antes_do_2, "gravou o mundo do slot 1 por cima do 2")
        eng.SAVE = SESSAO.caminho_slot(1)
        self.assertEqual(semana_abs(eng.carregar(SESSAO.caminho_slot(1))), semana)
        SESSAO.usar_slot(1)

    def test_nova_carreira_grava_a_aberta_antes(self):
        self.avanco_impar(2217)
        semana = semana_abs(SESSAO.G)
        apoio.chamar("POST", "/api/novo", {"nome": "Outra", "opcoes": {}, "slot": 2})
        self.assertEqual(semana_abs(eng.carregar(SESSAO.caminho_slot(1))), semana)

    def test_exportar_leva_o_avanco_pendente(self):
        self.avanco_impar(2218)
        r = apoio.chamar("POST", "/api/save/exportar", {"slot": 1})
        self.assertEqual(r["resumo"]["semana"], SESSAO.G["semana"])

    def test_importar_no_slot_aberto_descarta_o_pendente_sem_sobrescrever_o_importado(self):
        self.avanco_impar(2219)
        exportado = apoio.chamar("POST", "/api/save/exportar", {"slot": 1})["dados"]      # ja grava o pendente
        apoio.avancar({"leve": True})          # 1 avanco novo so na memoria
        self.assertEqual(SESSAO.avancos_sem_gravar, 1)
        semana_do_arquivo = eng.carregar(SESSAO.caminho_slot(1))["semana"]
        apoio.chamar("POST", "/api/save/importar", {"slot": 1, "dados": exportado, "confirmar": True})
        # o que valeu foi o arquivo importado (nao o mundo velho da memoria por cima dele)
        self.assertEqual(SESSAO.G["semana"], semana_do_arquivo)
        self.assertEqual(SESSAO.avancos_sem_gravar, 0)


class TestCrashSimulado(Base):
    def test_o_processo_morre_e_o_disco_esta_a_no_maximo_1_semana_e_valido(self):
        for seed, avancos in ((2221, 1), (2222, 2), (2223, 3), (2224, 5)):
            self.carreira_nova(seed)
            for _ in range(avancos):
                apoio.avancar({"leve": True})
            esperada = semana_abs(SESSAO.G)
            # "crash": ninguem chama gravar nada; um processo novo so le o arquivo
            G = eng.carregar(eng.SAVE)
            self.assertIn(esperada - semana_abs(G), (0, 1), "seed %d: %d avancos" % (seed, avancos))
            self.assertTrue(G["clubes"] and G["jogadores"] and G["clube"] in G["clubes"])
            # e o jogo abre e continua dali
            eng.rng.seed(seed)
            semana_antes = semana_abs(G)
            sessao.capturar(eng.jogar_semana, G)
            self.assertEqual(semana_abs(G), semana_antes + 1)

    def test_gravar_com_erro_no_meio_nao_deixa_o_save_pela_metade(self):
        self.carreira_nova(2225)
        apoio.avancar({"leve": True})
        apoio.avancar({"leve": True})                     # 2 avancos: gravou
        bom = bytes_de(eng.SAVE)
        apoio.avancar({"leve": True})                     # o 3o fica so na memoria
        real_replace = os.replace

        def morre(origem, destino):
            raise OSError("o processo morreu antes de trocar o arquivo")

        os.replace = morre
        try:
            ok = SESSAO.gravar_pendente()
        finally:
            os.replace = real_replace
        self.assertFalse(ok)
        self.assertEqual(bytes_de(eng.SAVE), bom, "o save antigo foi tocado")
        eng.carregar(eng.SAVE)                            # continua valido
        self.assertTrue(SESSAO.gravar_pendente())          # e a proxima tentativa grava
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))


class TestCelular(Base):
    """navegador.pedido: o avanco impar conta como sujo (o worker grava 4 s depois, ao esconder a aba ou na proxima rota
    importante) e a rota nao forca o flush; o par grava. A D1 (rotas leves adiadas) segue como era."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.flag = eng.COMPRIMIR_SAVE
        cls.pasta_antes = nav.PASTA
        nav.iniciar(cls.pasta)

    @classmethod
    def tearDownClass(cls):
        eng.COMPRIMIR_SAVE = cls.flag
        nav.PASTA = cls.pasta_antes
        super().tearDownClass()

    @staticmethod
    def pedir(metodo, caminho, corpo=None):
        return json.loads(nav.pedido(metodo, caminho, None if corpo is None else json.dumps(corpo)))

    def abrir_carreira(self, seed):
        SESSAO.fechar()
        for arq in (eng.SAVE, eng.caminho_resumo_save(eng.SAVE)):
            if os.path.exists(arq):
                os.remove(arq)
        eng.rng.seed(seed)
        clubes = self.pedir("POST", "/api/novo", {"nome": "Cel", "opcoes": {"sem_demissao": True}, "slot": 1})["corpo"]["clubes"]
        self.pedir("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        nav.gravar()

    def test_avanco_impar_fica_sujo_sem_forcar_o_flush_e_o_par_grava(self):
        self.abrir_carreira(2231)
        escritas = self.contar_escritas()
        r1 = self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        self.assertEqual((r1["status"], len(escritas), r1["sujo"], r1["gravou"]), (200, 0, True, False))
        self.assertEqual(semana_abs(SESSAO.G) - semana_abs(no_disco()), 1)
        r2 = self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        self.assertEqual((r2["status"], len(escritas), r2["sujo"], r2["gravou"]), (200, 1, False, True))
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))

    def test_o_worker_grava_o_impar_ao_chamar_gravar(self):
        self.abrir_carreira(2232)
        self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        r = json.loads(nav.gravar())            # o temporizador de 4 s, a aba escondida (pagehide)
        self.assertEqual((r["gravou"], r["sujo"]), (True, False))
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))

    def test_rota_importante_leva_o_avanco_pendente_junto(self):
        self.abrir_carreira(2233)
        self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        r = self.pedir("POST", "/api/salvar")
        self.assertFalse(r["sujo"])
        self.assertEqual(semana_abs(no_disco()), semana_abs(SESSAO.G))

    def test_trocar_de_carreira_grava_o_avanco_pendente_antes(self):
        self.abrir_carreira(2234)
        self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        semana = semana_abs(SESSAO.G)
        self.pedir("POST", "/api/novo", {"nome": "Outra", "opcoes": {}, "slot": 2})
        self.assertEqual(semana_abs(eng.carregar(SESSAO.caminho_slot(1))), semana)

    def test_rota_leve_mais_avanco_ficam_sujos_e_o_gravar_leva_os_dois(self):
        self.abrir_carreira(2235)
        preco = SESSAO.clube["preco"]
        self.pedir("POST", "/api/estadio/preco", {"preco": preco + 1 if preco < 100 else preco - 1})
        self.pedir("POST", "/api/avancar", {"confirmar": True, "leve": True})
        r = json.loads(nav.gravar())
        self.assertEqual((r["gravou"], r["sujo"]), (True, False))
        G = no_disco()
        self.assertEqual(semana_abs(G), semana_abs(SESSAO.G))
        self.assertEqual(G["clubes"][SESSAO.G["clube"]]["preco"], SESSAO.clube["preco"])


if __name__ == "__main__":
    unittest.main()
