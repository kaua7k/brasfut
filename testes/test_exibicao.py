# -*- coding: utf-8 -*-
"""Acento so na exibicao (api/exibicao.py): a chave do motor segue ASCII, a tela mostra com acento."""

import json
import os
import unittest

import apoio

eng = apoio.eng
from api import exibicao  # noqa: E402  (depois do apoio, que aponta o motor para a copia do save)
import dados_clubes  # noqa: E402


def setUpModule():
    exibicao.ATIVO = True


def tearDownModule():
    exibicao.ATIVO = False      # o apoio deixa desligado para os outros testes


def textos(obj):
    """Todo texto (valor) de um objeto JSON."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from textos(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from textos(v)


class TestMapa(unittest.TestCase):
    def test_chave_ascii_e_valor_com_acento(self):
        for mapa in (exibicao.CLUBES, exibicao.ESTADIOS, exibicao.COMPETICOES):
            for k, v in mapa.items():
                self.assertTrue(k.isascii(), k)
                self.assertFalse(v.isascii() and v == k, k)

    def test_nome_de_jogador_e_id_nao_mudam(self):
        for intacto in ("Junior", "Brazao", "Willian Arao", "noticias", "estadio", "financas", "serie-a", "uf-SP", "painel"):
            self.assertEqual(exibicao.texto(intacto), intacto)
        self.assertEqual(exibicao.exibir({"id": "noticias", "nome": "Junior", "n": 3, "ok": True, "x": None}),
                         {"id": "noticias", "nome": "Junior", "n": 3, "ok": True, "x": None})

    def test_troca_inteira_e_so_palavra_inteira(self):
        self.assertEqual(exibicao.texto("Sao Paulo 2x1 Gremio"), "São Paulo 2x1 Grêmio")
        self.assertEqual(exibicao.texto("Atletico-MG e Atletico-GO"), "Atlético-MG e Atlético-GO")
        self.assertEqual(exibicao.texto("Atletico Madrid"), "Atletico Madrid")      # estrangeiro fica
        self.assertEqual(exibicao.texto("Brasileirao Serie A"), "Brasileirão Série A")
        self.assertEqual(exibicao.texto("NOTICIAS"), "NOTÍCIAS")
        self.assertEqual(exibicao.texto("Maracana"), "Maracanã")
        self.assertEqual(exibicao.texto("XGoias1"), "XGoias1")

    def test_idempotente(self):
        t = "Sao Paulo, Gremio, Serie A, Noticias, Maracana"
        self.assertEqual(exibicao.texto(exibicao.texto(t)), exibicao.texto(t))

    def test_clubes_brasileiros_do_jogo_com_acento_tem_entrada(self):
        nomes = {c[0] for c in eng.CLUBES_A + eng.CLUBES_B + eng.CLUBES_C + eng.CLUBES_D}
        for n in ("Sao Paulo", "Gremio", "Ceara", "Vitoria", "Goias", "Cuiaba", "Criciuma", "Avai", "Maringa", "Nautico",
                  "Confianca", "Sampaio Correa", "Atletico-MG", "Operario-PR", "Ferroviaria", "Ferroviario", "Nova Iguacu",
                  "Marcilio Dias", "Aguia de Maraba", "Retro", "Sao Bernardo", "Sao Jose-RS", "America-MG", "Anapolis",
                  "Maranhao", "Atletico-GO", "America-RN"):
            self.assertIn(n, nomes, n)
            self.assertIn(n, exibicao.CLUBES, n)

    def test_chave_do_motor_segue_ascii(self):
        for c in eng.CLUBES_A + eng.CLUBES_B + eng.CLUBES_C + eng.CLUBES_D:
            self.assertTrue(c[0].isascii(), c[0])
        for tabela in (dados_clubes.HISTORIA, dados_clubes.ESCUDOS, dados_clubes.SITUACAO_2026):
            for k in tabela:
                self.assertTrue(k.isascii(), k)


class TestTela(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(11)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Acento", "opcoes": {"sem_demissao": True}})["clubes"]
        cls.sp = next(c for c in clubes if c["nome"] == "Sao Paulo" or c["nome"] == "São Paulo")
        apoio.chamar("POST", "/api/clube", {"id": cls.sp["id"]})
        cls.G = apoio.SESSAO.G
        cls.hash_antes = apoio.hash_do_save_real()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_o_motor_segue_ascii_e_a_tela_mostra_com_acento(self):
        self.assertEqual(self.G["clubes"][self.G["clube"]]["nome"], "Sao Paulo")
        painel = apoio.chamar("GET", "/api/painel")
        self.assertEqual(painel["painel"]["cabecalho"]["clube"], "São Paulo")
        self.assertEqual(self.G["clubes"][self.G["clube"]]["nome"], "Sao Paulo")

    def test_ficha_do_clube(self):
        tela = apoio.chamar("GET", "/api/clube/ficha")["tela"]
        self.assertEqual(tela["titulo"], "São Paulo")
        info = {i["nome"]: i["valor"] for i in tela["info"]}
        self.assertEqual(info["Cidade"].split(",")[0], "São Paulo")
        self.assertIn("Estádio", info)
        self.assertIn("Fundação", info)
        self.assertIn("Sócios", info)
        self.assertIn("Reputação", info)
        self.assertEqual(info["Apelido"], "Tricolor")

    def test_tabela_e_mercado_sem_nome_ascii_de_clube_acentuado(self):
        proibidos = set(exibicao.CLUBES) | {"Brasileirao Serie A", "Serie A", "Maracana"}
        for caminho in ("/api/tabela", "/api/elenco", "/api/noticias", "/api/painel", "/api/calendario"):
            corpo = apoio.chamar("GET", caminho)
            for t in textos(corpo):
                self.assertNotIn(t, proibidos, (caminho, t))

    def test_ids_do_menu_nao_mudam_e_os_nomes_ganham_acento(self):
        menu = apoio.chamar("GET", "/api/painel")["painel"]["cabecalho"]["menu"]
        ids = {m["id"]: m["nome"] for m in menu}
        for i in ("noticias", "calendario", "escalacao", "estadio", "financas"):
            self.assertIn(i, ids)
        self.assertEqual(ids["noticias"], "Notícias")
        self.assertEqual(ids["financas"], "Finanças")
        self.assertEqual(ids["estadio"], "Estádio")

    def test_titulos_de_tela(self):
        self.assertEqual(apoio.chamar("GET", "/api/noticias")["tela"]["titulo"], "Notícias")
        self.assertEqual(apoio.chamar("GET", "/api/financas")["tela"]["titulo"], "Finanças")

    def test_noticia_gravada_sem_acento_sai_acentuada(self):
        eng.noticia(self.G, "Sao Paulo vence o Gremio no Morumbi", comp="liga")
        tela = apoio.chamar("GET", "/api/noticias")["tela"]
        achou = [t for t in textos(tela) if "vence o" in t and "Morumbi" in t]
        self.assertTrue(achou)
        self.assertTrue(all("São Paulo" in t and "Grêmio" in t for t in achou), achou)
        self.assertTrue(any("Sao Paulo vence o Gremio" in (n if isinstance(n, str) else json.dumps(n)) for n in self.G["noticias"]))

    def test_save_exportado_nao_e_mexido(self):
        self.assertTrue("/api/save/exportar".startswith(exibicao.SEM_TROCA))
        corpo = apoio.chamar("POST", "/api/save/exportar", {})
        import base64
        import gzip
        bruto = json.loads(gzip.decompress(base64.b64decode(corpo["dados"])))
        nomes = {c["nome"] for c in bruto["clubes"].values()}
        self.assertIn("Sao Paulo", nomes)
        self.assertNotIn("São Paulo", nomes)


if __name__ == "__main__":
    unittest.main()
