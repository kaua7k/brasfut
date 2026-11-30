# -*- coding: utf-8 -*-
"""Classicos nas manchetes e a manchete de abertura do Brasileirao."""

import contextlib
import io
import unittest

import apoio

eng = apoio.eng
from api import dto  # noqa: E402


def por_nome(G, nome):
    return next(c["id"] for c in G["clubes"].values() if c["nome"] == nome)


class TestClassicos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        eng.rng.seed(41)
        with contextlib.redirect_stdout(io.StringIO()):
            cls.G = eng.criar_mundo("T")
        cls.G["clube"] = por_nome(cls.G, "Mirassol")

    def jogo(self, casa, fora, gc, gf):
        return {"casa": por_nome(self.G, casa), "fora": por_nome(self.G, fora),
                "gc": gc, "gf": gf, "comp": "liga"}

    def feed_da_semana(self, jogos):
        self.G["feed"] = []
        eng.manchetes_da_semana(self.G, jogos, {})
        return [f["texto"] for f in self.G["feed"] if f["tipo"] == "resultado"]

    def test_par_e_simetrico(self):
        G = self.G
        self.assertTrue(eng.eh_classico(G, por_nome(G, "Flamengo"), por_nome(G, "Fluminense")))
        self.assertTrue(eng.eh_classico(G, por_nome(G, "Fluminense"), por_nome(G, "Flamengo")))
        self.assertTrue(eng.eh_classico(G, por_nome(G, "Santos"), por_nome(G, "Corinthians")))
        self.assertFalse(eng.eh_classico(G, por_nome(G, "Flamengo"), por_nome(G, "Santos")))

    def test_classico_sem_goleada_entra_no_corte(self):
        goleadas = [self.jogo("Palmeiras", "Juventude", 5, 0), self.jogo("Botafogo", "Mirassol", 4, 0),
                    self.jogo("Cruzeiro", "Ceara", 6, 1), self.jogo("Bahia", "Sport", 4, 0),
                    self.jogo("Fortaleza", "Vitoria", 5, 1)]
        textos = self.feed_da_semana(goleadas + [self.jogo("Gremio", "Internacional", 1, 0)])
        self.assertEqual(len(textos), eng.RESULTADOS_POR_SEMANA)
        self.assertTrue(textos[0].startswith("Gre-Nal: Gremio 1 x 0 Internacional"), textos)
        self.assertTrue(any(t.startswith("Goleada:") for t in textos[1:]))

    def test_goleada_em_classico_vira_sufixo(self):
        textos = self.feed_da_semana([self.jogo("Flamengo", "Fluminense", 4, 0)])
        self.assertEqual(textos, ["Fla-Flu: Flamengo 4 x 0 Fluminense (Serie A). Goleada."])

    def test_goleada_na_liga_de_fora_so_para_quem_treina_la(self):
        # treinando no Brasil, a liga inglesa nao disputa o feed; treinando la, a
        # goleada da minha liga vira manchete (antes nunca virava)
        G = self.G
        ing = [c for c in G["clubes"].values() if c["divisao"] == "ENG"]
        jogo = {"casa": ing[0]["id"], "fora": ing[1]["id"], "gc": 5, "gf": 0, "comp": "liga"}
        self.assertEqual(self.feed_da_semana([jogo]), [])
        meu = G["clube"]
        G["clube"] = ing[2]["id"]
        try:
            textos = self.feed_da_semana([jogo])
        finally:
            G["clube"] = meu
        self.assertEqual(len(textos), 1)
        self.assertTrue(textos[0].startswith("Goleada: %s 5 x 0 %s" % (ing[0]["nome"], ing[1]["nome"])), textos)

    def test_serie_c_so_para_quem_treina_la(self):
        G = self.G
        c = [x for x in G["clubes"].values() if x["divisao"] == "C"]
        jogo = {"casa": c[0]["id"], "fora": c[1]["id"], "gc": 6, "gf": 0, "comp": "liga"}
        self.assertEqual(self.feed_da_semana([jogo]), [])
        meu = G["clube"]
        G["clube"] = c[2]["id"]
        try:
            self.assertEqual(len(self.feed_da_semana([jogo])), 1)
        finally:
            G["clube"] = meu

    def test_classico_sem_apelido(self):
        textos = self.feed_da_semana([self.jogo("Vasco da Gama", "Botafogo", 0, 0)])
        self.assertEqual(textos, ["Classico: Vasco da Gama 0 x 0 Botafogo (Serie A)."])


class TestAberturaBrasileirao(unittest.TestCase):
    def test_uma_manchete_na_virada_do_estadual(self):
        eng.rng.seed(42)
        with contextlib.redirect_stdout(io.StringIO()):
            G = eng.criar_mundo("T")
            G["clube"] = por_nome(G, "Gremio")
            G["auto"] = True
            G["fase"] = "entretemporada"
            G["semana"] = 0
            eng.montar_estaduais(G)
            eng.iniciar_temporada(G)
            for _ in range(40):
                if G["fase"] == "liga":
                    break
                eng.jogar_semana(G)
        self.assertEqual(G["fase"], "liga")
        aberturas = [f["texto"] for f in G["feed"] if f["tipo"] == "abertura"]
        self.assertEqual(len(aberturas), 1, aberturas)
        est = eng.meu_estadual(G)
        self.assertIn(est["nome"], aberturas[0])
        self.assertIn("Gremio", aberturas[0])
        self.assertIn("Serie A", aberturas[0])

    def test_clube_sem_estadual_nao_gera_nada(self):
        eng.rng.seed(43)
        with contextlib.redirect_stdout(io.StringIO()):
            G = eng.criar_mundo("T")
        G["clube"] = next(c["id"] for c in G["clubes"].values() if c["divisao"] == "ENG")
        G["estaduais"] = {}
        self.assertIsNone(eng.manchete_abertura_brasileirao(G))


class TestCompetirNaManchete(unittest.TestCase):
    """A manchete e a nota do clube guardam a competicao de que falam (campo
    opcional `comp`, e `sub` onde a chave sozinha nao basta); a API usa isso no
    lugar de adivinhar pelo texto, e save antigo, sem o campo, segue abrindo."""

    @classmethod
    def setUpClass(cls):
        eng.rng.seed(44)
        with contextlib.redirect_stdout(io.StringIO()):
            cls.G = eng.criar_mundo("T")
        cls.G["clube"] = por_nome(cls.G, "Flamengo")      # Serie A

    def setUp(self):
        self.G["feed"] = []
        self.G["noticias"] = []
        self.G.pop("noticias_comp", None)

    def chave_do_feed(self):
        return [i["competicao_chave"] for i in dto._mundo(self.G, 50)][::-1]

    def test_manchete_sem_competicao_fica_como_sempre(self):
        eng.manchete(self.G, "mercado", "Fulano assina com o Sicrano.")
        item = self.G["feed"][0]
        self.assertEqual(sorted(item), ["s", "t", "texto", "tipo"])

    def test_o_campo_vale_mais_que_o_nome_no_texto(self):
        G = self.G
        # o texto cita a Serie A, mas quem sabe e o motor: e jogo de copa
        eng.manchete(G, "resultado", "Zebra: A 1 x 0 B (Serie A).", comp="copa")
        eng.manchete(G, "copa", "Fulano cai na fase de grupos.", comp="lib")
        eng.manchete(G, "copa", "Sicrano sem nome de torneio.", comp="sul")
        eng.manchete(G, "titulo", "A e campeao.", comp="copinha")
        eng.manchete(G, "mercado", "Sem competicao nenhuma.")
        self.assertEqual(self.chave_do_feed(),
                         ["copa-do-brasil", "libertadores", "sul-americana", "copinha", None])

    def test_serie_e_estadual_vem_do_sub(self):
        G = self.G
        # meu clube e da A: sem o sub, a B viraria serie-a
        eng.manchete(G, "tabela", "X assume a lideranca.", comp="liga", sub="B")
        eng.manchete(G, "tabela", "Y assume a lideranca.", comp="liga", sub="A")
        eng.manchete(G, "tabela", "Z assume a lideranca.", comp="liga", sub="ARG")
        eng.manchete(G, "titulo", "W e campeao.", comp="estadual", sub="uf-RJ")
        eng.manchete(G, "titulo", "V e campeao.", comp="estadual", sub="reg-Verde")
        self.assertEqual(self.chave_do_feed(),
                         ["serie-b", "serie-a", "outra", "estadual:RJ", "copa-verde"])

    def test_resultado_da_semana_traz_a_competicao_do_jogo(self):
        G = self.G
        b1, b2 = [c["id"] for c in G["clubes"].values() if c["divisao"] == "B"][:2]
        jogo_b = {"casa": b1, "fora": b2, "gc": 5, "gf": 0, "comp": "liga"}
        jogo_copa = {"casa": por_nome(G, "Palmeiras"), "fora": por_nome(G, "Juventude"),
                     "gc": 0, "gf": 6, "comp": "copa"}
        eng.manchetes_da_semana(G, [jogo_b, jogo_copa], {})
        self.assertEqual(sorted((i["comp"], i.get("sub")) for i in G["feed"]),
                         [("copa", None), ("liga", "B")])
        self.assertEqual(sorted(self.chave_do_feed()), ["copa-do-brasil", "serie-b"])

    def test_copa_jogada_pelo_motor_grava_a_chave_dela(self):
        G = self.G
        cp = G["copas"]["copa"]
        with contextlib.redirect_stdout(io.StringIO()):
            while len(cp["vivos"]) > 1:
                eng.jogar_fase_copa(G, "copa")
        for f in G["feed"]:
            self.assertEqual(f.get("comp"), "copa", f)
        self.assertTrue(any(f["tipo"] == "titulo" for f in G["feed"]))
        self.assertEqual(set(self.chave_do_feed()), {"copa-do-brasil"})

    def test_nota_do_clube_grava_a_competicao(self):
        G = self.G
        eng.noticia(G, "Texto sem nome de torneio.", comp="lib")
        eng.noticia(G, "Nota de mercado.")
        eng.noticia(G, "Serie A: tabela.", comp="copa")
        itens = dto._com_competicao(G, [{"texto": t, "_gravada": g}
                                        for t, g in eng.noticias_com_comp(G, 10)])
        self.assertEqual([i["competicao_chave"] for i in itens],
                         ["libertadores", None, "copa-do-brasil"])
        self.assertEqual(len(G["noticias"]), len(G["noticias_comp"]))

    def test_save_antigo_sem_o_campo_continua_abrindo(self):
        G = self.G
        G["noticias"] = ["S01: Serie A: o time abre a rodada.", "S02: Nota de mercado."]
        G["feed"] = [{"t": 1, "s": 1, "tipo": "copa", "texto": "A elimina B na Libertadores."}]
        self.assertNotIn("noticias_comp", G)
        # sem o campo: cai no palpite pelo nome do texto, como antes
        self.assertEqual([i["competicao_chave"] for i in dto._mundo(G, 5)], ["libertadores"])
        self.assertEqual([t for t, _g in eng.noticias_com_comp(G, 5)], G["noticias"])
        self.assertEqual([g for _t, g in eng.noticias_com_comp(G, 5)], [None, None])
        # a primeira nota nova alinha a lista paralela sem migracao
        eng.noticia(G, "Fim da fase.", comp="copa")
        self.assertEqual([g for _t, g in eng.noticias_com_comp(G, 5)], [None, None, ["copa", None]])
        self.assertEqual(len(G["noticias"]), len(G["noticias_comp"]))

    def test_notas_alem_do_limite_seguem_alinhadas(self):
        G = self.G
        for i in range(eng.LIMITE_NOTICIAS + 7):
            eng.noticia(G, "Nota %d." % i, comp="lib" if i % 2 else None)
        self.assertEqual(len(G["noticias"]), eng.LIMITE_NOTICIAS)
        self.assertEqual(len(G["noticias_comp"]), eng.LIMITE_NOTICIAS)
        for texto, g in eng.noticias_com_comp(G, eng.LIMITE_NOTICIAS):
            n = int(texto.split()[2].rstrip("."))
            self.assertEqual(g, ["lib", None] if n % 2 else None, texto)


if __name__ == "__main__":
    unittest.main()
