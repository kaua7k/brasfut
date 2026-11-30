# -*- coding: utf-8 -*-
"""Regras de decisao do teste de fumaca das telas (ferramentas/fumaca_telas.py).

O navegador de verdade so roda no CI (job Web, depois do build): aqui ficam
as funcoes puras que dizem se uma tela "desenhou" a partir do DOM e dos
textos que o servidor entregou. O que importa e que ele REPROVE o que tem de
reprovar - chunk que nao carregou, tela em branco, texto que e da casca - sem
isso um verificador que sempre aprova passaria.

Nao importa `apoio`: nao toca no motor nem no save.
"""

import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "ferramentas"))
import fumaca_telas as f  # noqa: E402


def pagina(corpo):
    return ("<!DOCTYPE html><html><head><title>BRASFUT</title>"
            "<script>var x = 'Elenco inteiro';</script><style>.a{}</style></head>"
            "<body><div id=\"raiz\">%s</div></body></html>" % corpo)


CASCA = "<nav><button>Painel</button><button>Elenco</button></nav>"


class TextoDoDom(unittest.TestCase):

    def test_tira_tag_script_estilo_e_atributo(self):
        dom = pagina('<p class="Elenco inteiro" aria-label="Elenco inteiro">Ola   mundo</p>')
        self.assertEqual(f.texto_do_dom(dom), "Ola mundo")

    def test_desfaz_entidade_html(self):
        self.assertEqual(f.texto_do_dom(pagina("<p>Tom &amp; Jerry &#39;99</p>")), "Tom & Jerry '99")

    def test_texto_do_head_nao_conta(self):
        self.assertNotIn("BRASFUT", f.texto_do_dom(pagina("")))


class Avaliar(unittest.TestCase):

    def avaliar(self, doms, textos):
        return f.avaliar({t: (None if d is None else f.texto_do_dom(pagina(d))) for t, d in doms.items()}, textos)

    def test_tela_com_texto_so_dela_passa(self):
        r = self.avaliar({"elenco": CASCA + "<h2>Elenco</h2><p>Duplo clique abre a ficha</p>",
                          "treino": CASCA + "<p>Evoluir quem voce ja tem</p>"},
                         {"elenco": ["Duplo clique abre a ficha"], "treino": ["Evoluir quem voce ja tem"]})
        self.assertEqual(r["elenco"][0], True)
        self.assertEqual(r["treino"][0], True)

    def test_chunk_que_nao_carregou_reprova_mesmo_com_texto(self):
        dom = CASCA + '<div role="alert">%s. Recarregue.</div><p>Duplo clique abre a ficha</p>' % f.ERRO_DE_CHUNK
        r = self.avaliar({"elenco": dom}, {"elenco": ["Duplo clique abre a ficha"]})
        self.assertFalse(r["elenco"][0])
        self.assertIn("chunk", r["elenco"][1])

    def test_tela_em_branco_reprova(self):
        r = self.avaliar({"elenco": CASCA, "treino": CASCA + "<p>Evoluir quem voce ja tem</p>"},
                         {"elenco": ["Duplo clique abre a ficha"], "treino": ["Evoluir quem voce ja tem"]})
        self.assertFalse(r["elenco"][0])
        self.assertTrue(r["treino"][0])

    def test_texto_que_a_casca_tambem_mostra_nao_vale(self):
        # o texto aparece no DOM de todas as telas: nao prova que a tela desenhou
        r = self.avaliar({"elenco": CASCA + "<p>Flamengo Serie A</p>", "treino": CASCA + "<p>Flamengo Serie A</p>"},
                         {"elenco": ["Flamengo Serie A"], "treino": ["Flamengo Serie A"]})
        self.assertFalse(r["elenco"][0])
        self.assertIn("marcador", r["elenco"][1])

    def test_pagina_inteira_em_branco_reprova(self):
        # a arvore do React sumiu (erro ao desenhar): nenhuma tela passa
        r = self.avaliar({"elenco": "", "treino": ""},
                         {"elenco": ["Duplo clique abre a ficha"], "treino": ["Evoluir quem voce ja tem"]})
        self.assertFalse(r["elenco"][0])
        self.assertFalse(r["treino"][0])

    def test_navegador_que_travou_reprova(self):
        r = self.avaliar({"elenco": None}, {"elenco": ["Duplo clique abre a ficha"]})
        self.assertFalse(r["elenco"][0])


class Abertura(unittest.TestCase):

    def conferir(self, corpo):
        return f.conferir_abertura(f.texto_do_dom(pagina(corpo)))

    def test_abertura_desenhada(self):
        self.assertTrue(self.conferir('<h1 class="ab-titulo">BRASFUT</h1><button>Continuar</button>')[0])

    def test_ainda_carregando_reprova(self):
        self.assertFalse(self.conferir("<span>abrindo o jogo…</span>")[0])

    def test_chunk_da_abertura_que_nao_carregou_reprova(self):
        self.assertFalse(self.conferir("<span>abrindo o jogo…</span><span>%s</span>" % f.ERRO_DE_CHUNK)[0])

    def test_pagina_em_branco_reprova(self):
        self.assertFalse(self.conferir("")[0])


class Cobertura(unittest.TestCase):

    def test_as_16_telas_do_jogo_estao_na_lista(self):
        # as 17 telas lazy do front menos a Abertura (que o script confere a parte)
        carregadores = open(os.path.join(RAIZ, "web", "src", "telas", "sobDemanda.ts"), encoding="utf-8").read()
        ids = set()
        for linha in carregadores.split("const carregadores = {", 1)[1].split("}", 1)[0].splitlines():
            if ":" in linha:
                ids.add(linha.split(":", 1)[0].strip())
        ids.discard("abertura")
        self.assertEqual(ids, {t for t, _ in f.ROTAS},
                         "tela nova em sobDemanda.ts sem entrada em ferramentas/fumaca_telas.py (ROTAS)")


if __name__ == "__main__":
    unittest.main()
