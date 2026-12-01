# -*- coding: utf-8 -*-
"""Save comprimido por espaco (D1b): no navegador o save vai ao IndexedDB em zlib (7,8 -> ~1,1 MB). Gravar
continua ao lado (.tmp) e trocando; LER aceita sempre os dois formatos (JSON puro, zlib e o gzip da
exportacao) pelo cabecalho: save antigo do celular, arquivo importado (D6) e .json do PC. O PC grava cru."""

import base64
import gzip
import hashlib
import json
import os
import shutil
import tempfile
import unittest
import zlib

import apoio

eng = apoio.eng
from api import navegador as nav  # noqa: E402
from api.sessao import SESSAO  # noqa: E402


def _b64(b):
    return base64.b64encode(b).decode("ascii")


def _hash(caminho):
    with open(caminho, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def _json_do_arquivo(caminho):
    with open(caminho, "rb") as f:
        return json.loads(eng.descomprimir_save(f.read()).decode("utf-8"))


class TestDescomprimirSave(unittest.TestCase):
    def test_json_puro_passa_direto(self):
        self.assertEqual(eng.descomprimir_save(b'{"a":1}'), b'{"a":1}')
        self.assertEqual(eng.descomprimir_save(b"  \n{}"), b"  \n{}")
        self.assertEqual(eng.descomprimir_save(b""), b"")

    def test_zlib_e_gzip_voltam_ao_json(self):
        bruto = json.dumps({"clubes": {"1": {"nome": "Café"}}}).encode("utf-8")
        for nivel in (1, 6, 9):
            self.assertEqual(eng.descomprimir_save(zlib.compress(bruto, nivel)), bruto)
        self.assertEqual(eng.descomprimir_save(gzip.compress(bruto)), bruto)

    def test_corrompido_ou_cortado_vira_save_invalido(self):
        bom = zlib.compress(b'{"x":' + b'1' * 5000 + b'}', 1)
        for ruim in (bom[:40], bom[:2] + b"lixo" * 20, bytes((0x1f, 0x8b, 8, 0)) + b"quebrado"):
            with self.assertRaises(eng.SaveInvalido):
                eng.descomprimir_save(ruim)

    def test_teto_na_descompactacao(self):
        teto = eng.LIMITE_SAVE_DESCOMPRIMIDO
        eng.LIMITE_SAVE_DESCOMPRIMIDO = 1024
        try:
            with self.assertRaises(eng.SaveInvalido):
                eng.descomprimir_save(zlib.compress(b" " * 100000, 1))
        finally:
            eng.LIMITE_SAVE_DESCOMPRIMIDO = teto


class TestSalvarComprimido(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.flag_antes = eng.COMPRIMIR_SAVE
        eng.rng.seed(909)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Zip", "opcoes": {"sem_demissao": True}, "slot": 1})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        apoio.avancar()
        cls.G = SESSAO.G

    @classmethod
    def tearDownClass(cls):
        eng.COMPRIMIR_SAVE = cls.flag_antes
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def setUp(self):
        self.pasta = tempfile.mkdtemp(prefix="brasfut-zip-", dir=apoio.TMP)
        self.caminho = os.path.join(self.pasta, "brasfut_save.json")
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.addCleanup(setattr, eng, "COMPRIMIR_SAVE", eng.COMPRIMIR_SAVE)

    def mundo(self, caminho):
        return json.dumps(eng.carregar(caminho), sort_keys=True, default=str)

    def test_o_pc_grava_json_puro(self):
        eng.COMPRIMIR_SAVE = False
        eng.salvar(self.G, self.caminho)
        with open(self.caminho, "rb") as f:
            primeiro = f.read(1)
        self.assertEqual(primeiro, b"{")

    def test_ida_e_volta_comprimido_da_o_mesmo_mundo_e_encolhe(self):
        eng.COMPRIMIR_SAVE = False
        eng.salvar(self.G, self.caminho)
        cru = os.path.getsize(self.caminho)
        mundo_cru = self.mundo(self.caminho)
        eng.COMPRIMIR_SAVE = True
        eng.salvar(self.G, self.caminho)
        comp = os.path.getsize(self.caminho)
        with open(self.caminho, "rb") as f:
            self.assertEqual(f.read(1), b"x", "nao e zlib")
        self.assertLess(comp, cru * 0.25, "o save comprimido deveria ter menos de 25%% do cru (%d x %d)" % (comp, cru))
        self.assertEqual(self.mundo(self.caminho), mundo_cru)

    def test_save_cru_antigo_abre_e_passa_a_gravar_comprimido(self):
        eng.COMPRIMIR_SAVE = False
        eng.salvar(self.G, self.caminho)                         # o save que o celular ja tinha
        eng.COMPRIMIR_SAVE = True                                # o app novo
        G = eng.carregar(self.caminho)
        self.assertEqual(G["clube"], self.G["clube"])
        eng.salvar(G, self.caminho)
        with open(self.caminho, "rb") as f:
            self.assertEqual(f.read(1), b"x")
        self.assertEqual(eng.carregar(self.caminho)["semana"], self.G["semana"])

    def test_resumo_e_gravado_ao_lado_e_continua_json(self):
        eng.COMPRIMIR_SAVE = True
        eng.salvar(self.G, self.caminho)
        with open(eng.caminho_resumo_save(self.caminho), encoding="utf-8") as f:
            self.assertEqual(json.load(f)["clube"], self.G["clubes"][self.G["clube"]]["nome"])
        self.assertEqual(eng.ler_resumo_save(self.caminho)["clube"], self.G["clubes"][self.G["clube"]]["nome"])

    def test_falha_ao_gravar_nao_perde_o_save_anterior(self):
        eng.COMPRIMIR_SAVE = True
        eng.salvar(self.G, self.caminho)
        antes = _hash(self.caminho)
        original = eng.zlib.compress

        def falha(*a, **k):
            raise MemoryError("sem memoria")

        eng.zlib.compress = falha
        try:
            with self.assertRaises(MemoryError):
                eng.salvar(self.G, self.caminho)
        finally:
            eng.zlib.compress = original
        self.assertEqual(_hash(self.caminho), antes, "o save anterior mudou")
        self.assertFalse(os.path.exists(self.caminho + ".tmp"), "sobrou o .tmp")
        self.assertEqual(eng.carregar(self.caminho)["semana"], self.G["semana"])

    def test_arquivo_corrompido_nao_abre_e_nao_e_apagado(self):
        eng.COMPRIMIR_SAVE = True
        eng.salvar(self.G, self.caminho)
        with open(self.caminho, "rb") as f:
            ruim = f.read()[:300]
        with open(self.caminho, "wb") as f:
            f.write(ruim)
        with self.assertRaises(eng.SaveInvalido):
            eng.carregar(self.caminho)
        self.assertEqual(os.path.getsize(self.caminho), 300, "o arquivo corrompido foi mexido")

    # ------------------------------------------------------------- exportar e importar (D6)
    def test_exportar_de_save_comprimido_e_sempre_gzip_do_json_e_o_importar_le(self):
        eng.COMPRIMIR_SAVE = True
        apoio.chamar("POST", "/api/salvar")
        caminho = SESSAO.caminho_slot(1)
        with open(caminho, "rb") as f:
            self.assertEqual(f.read(1), b"x", "o save do slot nao foi comprimido")
        r = apoio.chamar("POST", "/api/save/exportar", {"slot": 1})
        arquivo = gzip.decompress(base64.b64decode(r["dados"]))
        self.assertEqual(arquivo[:1], b"{", "o exportado tem que ser o JSON puro dentro do gzip")
        apoio.chamar("POST", "/api/save/importar", {"dados": r["dados"], "slot": 2, "confirmar": True})
        self.addCleanup(lambda: os.path.exists(SESSAO.caminho_slot(2)) and SESSAO.apagar_slot(2))
        # o slot 2 gravado pelo importar tambem sai comprimido e abre igual
        self.assertEqual(self.mundo(SESSAO.caminho_slot(2)), self.mundo(caminho))
        with open(SESSAO.caminho_slot(2), "rb") as f:
            self.assertEqual(f.read(1), b"x")

    def test_exportar_save_corrompido_da_erro_legivel_e_nao_500(self):
        eng.COMPRIMIR_SAVE = True
        apoio.chamar("POST", "/api/salvar")
        caminho = SESSAO.caminho_slot(1)
        with open(caminho, "rb") as f:
            bom = f.read()
        self.addCleanup(lambda: open(caminho, "wb").write(bom))
        with open(caminho, "wb") as f:
            f.write(bom[:300])
        # o slot aberto e regravado antes de exportar: o corrompido de verdade e o de OUTRO slot
        apoio.chamar("POST", "/api/save/exportar", {"slot": 3}, status=400)
        with open(SESSAO.caminho_slot(3), "wb") as f:
            f.write(bom[:300])
        self.addCleanup(lambda: os.path.exists(SESSAO.caminho_slot(3)) and os.remove(SESSAO.caminho_slot(3)))
        r = apoio.chamar("POST", "/api/save/exportar", {"slot": 3}, status=400)
        self.assertRegex(r["erro"], "corrompido|cortado")      # frase do motor, nao o 500 generico

    def test_importar_aceita_o_zlib_do_navegador_e_recusa_zlib_corrompido(self):
        eng.COMPRIMIR_SAVE = True
        apoio.chamar("POST", "/api/salvar")
        with open(SESSAO.caminho_slot(1), "rb") as f:
            zlib_bruto = f.read()
        antes = _hash(SESSAO.caminho_slot(1))
        apoio.chamar("POST", "/api/save/importar", {"dados": _b64(zlib_bruto), "slot": 2, "confirmar": True})
        self.addCleanup(lambda: os.path.exists(SESSAO.caminho_slot(2)) and SESSAO.apagar_slot(2))
        ruim = zlib_bruto[:500]
        r = apoio.chamar("POST", "/api/save/importar", {"dados": _b64(ruim), "slot": 2, "confirmar": True}, status=400)
        self.assertIn("erro", r)
        self.assertEqual(_hash(SESSAO.caminho_slot(1)), antes)

    # ------------------------------------------------------------- o navegador liga a flag
    def test_navegador_iniciar_liga_a_compressao(self):
        pasta_antes, save_antes, base_antes = nav.PASTA, eng.SAVE, SESSAO._save_base
        self.addCleanup(lambda: (setattr(nav, "PASTA", pasta_antes), setattr(eng, "SAVE", save_antes),
                                 setattr(SESSAO, "_save_base", base_antes)))
        eng.COMPRIMIR_SAVE = False
        nav.iniciar(self.pasta)
        self.assertTrue(eng.COMPRIMIR_SAVE)


if __name__ == "__main__":
    unittest.main()
