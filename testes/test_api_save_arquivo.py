# -*- coding: utf-8 -*-
"""Levar o save entre aparelhos (D6): exportar um slot como arquivo e importar um arquivo no
mesmo ou em outro slot. Vale igual no servidor (arquivo em disco) e no Pyodide (IndexedDB): a rota
so mexe em arquivos da pasta do save, e o worker sincroniza quando algum muda. Tudo na copia do
save em testes/_tmp (apoio): o brasfut_save.json de verdade nunca e tocado."""

import base64
import gzip
import hashlib
import json
import os
import unittest

import apoio

eng = apoio.eng
from api.sessao import SESSAO  # noqa: E402


def _b64(bruto):
    return base64.b64encode(bruto).decode("ascii")


def _hash(caminho):
    if not os.path.exists(caminho):
        return None
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _mundo(caminho):
    """O save do slot como o motor o carrega, para comparar duas carreiras."""
    return json.dumps(eng.carregar(caminho), sort_keys=True, default=str)


def _limpar(slots):
    for n in slots:
        caminho = SESSAO.caminho_slot(n)
        for arq in (caminho, eng.caminho_resumo_save(caminho)):
            if os.path.exists(arq):
                os.remove(arq)


class TestSaveEmArquivo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        _limpar((1, 2, 3))
        eng.rng.seed(4242)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Mala", "opcoes": {"sem_demissao": True}, "slot": 1})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c for c in clubes if c["divisao"] == "A")["id"]})
        for _ in range(3):
            apoio.avancar()
        apoio.chamar("POST", "/api/salvar")

    @classmethod
    def tearDownClass(cls):
        _limpar((2, 3))
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def setUp(self):
        _limpar((2, 3))

    def exportar(self, slot=1):
        return apoio.chamar("POST", "/api/save/exportar", {"slot": slot})

    # ------------------------------------------------------------------ exportar
    def test_exporta_gzip_em_base64_com_nome_do_clube(self):
        r = self.exportar()
        bruto = base64.b64decode(r["dados"])
        self.assertEqual(bruto[:2], b"\x1f\x8b", "nao veio compactado")
        self.assertEqual(r["bytes"], len(bruto))
        with open(SESSAO.caminho_slot(1), "rb") as f:
            self.assertEqual(gzip.decompress(bruto), f.read(), "o arquivo nao e o save do slot")
        self.assertRegex(r["arquivo"], r"^brasfut-[a-z0-9-]+-t\d+-s\d+\.json\.gz$")
        self.assertEqual(r["resumo"]["clube"], SESSAO.clube["nome"])

    def test_slot_vazio_nao_exporta(self):
        apoio.chamar("POST", "/api/save/exportar", {"slot": 3}, status=400)

    # ------------------------------------------------------------------ ida e volta
    def test_ida_e_volta_para_outro_slot_da_a_mesma_carreira(self):
        r = self.exportar()
        pergunta = apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 2})
        self.assertIn("confirmar", pergunta)
        self.assertFalse(pergunta["confirmar"]["perigo"], "slot vazio nao tem o que perder")
        self.assertFalse(os.path.exists(SESSAO.caminho_slot(2)), "gravou antes de confirmar")
        feito = apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 2, "confirmar": True})
        self.assertEqual(feito["importado"]["clube"], r["resumo"]["clube"])
        self.assertNotIn("cabecalho", feito, "o slot 2 nao e a carreira aberta")
        self.assertEqual(_mundo(SESSAO.caminho_slot(2)), _mundo(SESSAO.caminho_slot(1)))
        self.assertFalse(feito["slots"][1]["vazio"])

    def test_importar_na_carreira_aberta_pergunta_e_recarrega(self):
        r = self.exportar()
        mundo_antes = _mundo(SESSAO.caminho_slot(1))
        pergunta = apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"]})
        self.assertTrue(pergunta["confirmar"]["perigo"])
        self.assertIn("sera substituido", pergunta["confirmar"]["texto"])
        # joga mais uma semana e volta ao arquivo: a carreira aberta volta ao que foi exportado
        apoio.avancar()
        apoio.chamar("POST", "/api/salvar")
        self.assertNotEqual(_mundo(SESSAO.caminho_slot(1)), mundo_antes)
        feito = apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "confirmar": True})
        self.assertEqual(feito["jogo"], "pronto")
        self.assertEqual(feito["cabecalho"]["clube"], r["resumo"]["clube"])
        self.assertEqual(_mundo(SESSAO.caminho_slot(1)), mundo_antes)
        self.assertEqual(SESSAO.G["semana"], r["resumo"]["semana"])

    def test_json_puro_do_save_tambem_vale(self):
        with open(SESSAO.caminho_slot(1), "rb") as f:
            bruto = f.read()
        feito = apoio.chamar("POST", "/api/save/importar", {"dados": _b64(bruto), "slot": 3, "confirmar": True})
        self.assertEqual(_mundo(SESSAO.caminho_slot(3)), _mundo(SESSAO.caminho_slot(1)))
        self.assertEqual(feito["slot"], 3)

    def test_save_antigo_passa_pela_migracao(self):
        with open(SESSAO.caminho_slot(1), encoding="utf-8") as f:
            d = json.load(f)
        # o que um save antigo nao tinha: o migrar devolve (setdefault em cada jogador)
        for j in d["jogadores"].values():
            for k in ("dono", "emp_pct", "ovr_frac"):
                j.pop(k, None)
        apoio.chamar("POST", "/api/save/importar",
                     {"dados": _b64(json.dumps(d).encode("utf-8")), "slot": 3, "confirmar": True})
        G = eng.carregar(SESSAO.caminho_slot(3))
        j = next(iter(G["jogadores"].values()))
        self.assertIn("dono", j)
        self.assertEqual(j["emp_pct"], 100)

    # ------------------------------------------------------------- arquivo invalido
    def recusa(self, dados, **extra):
        antes = {n: _hash(SESSAO.caminho_slot(n)) for n in (1, 2, 3)}
        r = apoio.chamar("POST", "/api/save/importar", dict({"dados": dados, "slot": 2, "confirmar": True}, **extra),
                         status=400)
        self.assertIn("erro", r)
        self.assertEqual({n: _hash(SESSAO.caminho_slot(n)) for n in (1, 2, 3)}, antes, "um arquivo recusado gravou")
        return r["erro"]

    def test_recusa_o_que_nao_e_save_do_brasfut(self):
        for lixo in (_b64(b"isto nao e um save"), _b64(json.dumps({"a": 1}).encode()),
                     _b64(json.dumps([1, 2, 3]).encode()), _b64(gzip.compress(b"lixo qualquer")),
                     _b64(b"\x1f\x8b\x08\x00quebrado"), "isto-nao-e-base64!!", "", None):
            self.assertIn("nao e um save", self.recusa(lixo))

    def test_recusa_save_sem_o_clube_ou_com_clube_que_nao_existe(self):
        with open(SESSAO.caminho_slot(1), encoding="utf-8") as f:
            d = json.load(f)
        sem = dict(d)
        del sem["clube"]
        self.assertIn("nao e um save", self.recusa(_b64(json.dumps(sem).encode())))
        fantasma = dict(d, clube=-5)
        self.assertIn("nao e um save", self.recusa(_b64(json.dumps(fantasma).encode())))
        quebrado = dict(d, clubes={"1": 7}, jogadores={})
        self.assertIn("quebrado", self.recusa(_b64(json.dumps(quebrado).encode())))

    def test_recusa_gzip_que_expande_alem_do_teto(self):
        # um gzip pequeno que vira muito mais na memoria (bomba): o teto corta na descompactacao
        teto = eng.LIMITE_SAVE_DESCOMPRIMIDO
        eng.LIMITE_SAVE_DESCOMPRIMIDO = 1024 * 1024
        try:
            bomba = gzip.compress(b" " * (4 * 1024 * 1024))
            self.assertLess(len(bomba), 100 * 1024)
            self.assertIn("nao e um save", self.recusa(_b64(bomba)))
        finally:
            eng.LIMITE_SAVE_DESCOMPRIMIDO = teto

    def test_recusa_save_de_motor_mais_novo_e_aceita_o_antigo_sem_versao(self):
        with open(SESSAO.caminho_slot(1), encoding="utf-8") as f:
            d = json.load(f)
        self.assertEqual(d["versao_salva"], eng.VERSAO, "o save nao diz que versao o gravou")
        novo = dict(d, versao_salva="99.1")
        self.assertIn("versao mais nova", self.recusa(_b64(json.dumps(novo).encode())))
        # save antigo: sem versao_salva e com a versao da carreira de um motor anterior
        antigo = dict(d, versao="2.0")
        del antigo["versao_salva"]
        apoio.chamar("POST", "/api/save/importar", {"dados": _b64(json.dumps(antigo).encode()), "slot": 3, "confirmar": True})

    def test_json_puro_acima_do_teto_tambem_e_recusado(self):
        teto = eng.LIMITE_SAVE_DESCOMPRIMIDO
        eng.LIMITE_SAVE_DESCOMPRIMIDO = 1024
        try:
            with open(SESSAO.caminho_slot(1), "rb") as f:
                self.assertIn("nao e um save", self.recusa(_b64(f.read())))
        finally:
            eng.LIMITE_SAVE_DESCOMPRIMIDO = teto

    def test_importar_que_falha_ao_abrir_deixa_o_slot_como_estava(self):
        from unittest import mock
        r = self.exportar()
        apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 2, "confirmar": True})
        antes = _hash(SESSAO.caminho_slot(2))
        with mock.patch.object(eng, "carregar", side_effect=ValueError("quebrado")):
            apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 2, "confirmar": True}, status=400)
        self.assertEqual(_hash(SESSAO.caminho_slot(2)), antes, "o slot mudou mesmo com a falha")
        sobras = [n for n in os.listdir(os.path.dirname(SESSAO.caminho_slot(2))) if "importado" in n]
        self.assertEqual(sobras, [], "sobrou arquivo temporario")

    def test_recusa_gzip_cortado_no_meio(self):
        r = self.exportar()
        cortado = base64.b64decode(r["dados"])[:200]
        self.assertIn("nao e um save", self.recusa(_b64(cortado)))

    def test_slot_invalido_e_recusado(self):
        r = self.exportar()
        apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 9, "confirmar": True}, status=400)


if __name__ == "__main__":
    unittest.main()
