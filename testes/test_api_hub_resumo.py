# -*- coding: utf-8 -*-
"""O resumo de cada torneio do meu clube no hub de Competicoes (/api/competicoes, `lista[].resumo`):
a tabela ao meu redor (pontos corridos e grupos) ou o meu confronto da fase (mata-mata). So leitura
do G: abrir o hub nao pode sortear, gravar nem mexer em nada."""

import json
import os
import unittest

import apoio

eng = apoio.eng
from api import competicoes  # noqa: E402


def linha(pos, eu=False):
    return {"pos": pos, "clube": "C%d" % pos, "p": 0, "j": 0, "sg": 0, "eu": eu, "zona": ""}


class TestJanelaDaTabela(unittest.TestCase):
    """A minha linha com 2 acima e 2 abaixo; a janela encosta na ponta e nunca passa de 5."""

    def janela(self, n, minha):
        return [l["pos"] for l in competicoes._janela_tabela([linha(i, i == minha) for i in range(1, n + 1)])]

    def test_no_meio(self):
        self.assertEqual(self.janela(20, 10), [8, 9, 10, 11, 12])

    def test_no_topo_e_na_base(self):
        self.assertEqual(self.janela(20, 1), [1, 2, 3, 4, 5])
        self.assertEqual(self.janela(20, 2), [1, 2, 3, 4, 5])
        self.assertEqual(self.janela(20, 20), [16, 17, 18, 19, 20])
        self.assertEqual(self.janela(20, 19), [16, 17, 18, 19, 20])

    def test_tabela_curta(self):
        self.assertEqual(self.janela(4, 2), [1, 2, 3, 4])
        self.assertEqual(self.janela(5, 3), [1, 2, 3, 4, 5])

    def test_so_os_campos_do_contrato(self):
        l = competicoes._janela_tabela([dict(linha(1, True), sobra="x")])[0]
        self.assertEqual(set(l), {"pos", "clube", "p", "j", "sg", "eu", "zona"})


class TestResumoDoHub(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2611)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Hub", "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c for c in clubes if c["divisao"] == "A")["id"]})
        G = cls.G = apoio.SESSAO.G
        cls.meu = G["clube"]
        G["fase"], G["semana"] = "entretemporada", 0
        eng.iniciar_estaduais(G)
        eng.montar_copinha(G)
        cls.semanas = []
        for _ in range(45):
            lista = apoio.chamar("GET", "/api/competicoes")["tela"]["lista"]
            cls.semanas.append({"fase": G["fase"], "semana": G["semana"], "lista": lista})
            apoio.avancar()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def itens(self, filtro=lambda it: True):
        return [(s, it) for s in self.semanas for it in s["lista"] if filtro(it)]

    def test_so_os_torneios_do_meu_clube_trazem_resumo(self):
        for _s, it in self.itens():
            if it["meu"]:
                self.assertIn("resumo", it, it["id"])
            else:
                self.assertNotIn("resumo", it, it["id"])

    def test_tabela_tem_ate_5_linhas_com_a_minha_uma_vez(self):
        tabelas = self.itens(lambda it: it.get("resumo") and it["resumo"]["tipo"] == "tabela")
        self.assertTrue(tabelas)
        for _s, it in tabelas:
            linhas = it["resumo"]["linhas"]
            self.assertLessEqual(len(linhas), 5, it["id"])
            self.assertEqual(sum(l["eu"] for l in linhas), 1, it["id"])
            pos = [l["pos"] for l in linhas]
            self.assertEqual(pos, list(range(pos[0], pos[0] + len(pos))), "posicoes seguidas")
            for l in linhas:
                self.assertTrue(l["clube"])
                self.assertIn(l["zona"], ("", "alta", "baixa", "media"))

    def test_a_minha_linha_da_liga_bate_com_a_classificacao_do_motor(self):
        lista = apoio.chamar("GET", "/api/competicoes")["tela"]["lista"]      # o G de agora, nao o de uma semana atras
        it = next(i for i in lista if i["id"] == "liga:" + self.G["clubes"][self.meu]["divisao"])
        ordem = eng.classificacao(self.G, self.G["ligas"][self.G["clubes"][self.meu]["divisao"]])
        minha = next(l for l in it["resumo"]["linhas"] if l["eu"])
        self.assertEqual(minha["pos"], ordem.index(self.meu) + 1)
        self.assertEqual(minha["clube"], self.G["clubes"][self.meu]["nome"])
        for l in it["resumo"]["linhas"]:
            self.assertEqual(l["clube"], self.G["clubes"][ordem[l["pos"] - 1]]["nome"])

    def test_confronto_do_mata_mata(self):
        confrontos = self.itens(lambda it: it.get("resumo") and it["resumo"]["tipo"] == "confronto")
        self.assertTrue(confrontos, "nenhum mata-mata com confronto na carreira de teste")
        for _s, it in confrontos:
            r = it["resumo"]
            self.assertTrue(r["fase"])
            self.assertIsInstance(r["jogo_unico"], bool)
            self.assertIn(r["em_casa"], (True, False, None))
            self.assertIsInstance(r["espera"], list)
            if r["adversario"] is None:
                self.assertTrue(r["espera"], "esperando a fase sem dizer quem espera")
            for campo in ("ida", "volta", "agregado"):
                self.assertTrue(r[campo] is None or len(r[campo]) == 2)
            if r["agregado"]:
                self.assertEqual(r["agregado"], [r["ida"][0] + r["volta"][0], r["ida"][1] + r["volta"][1]])

    def test_confronto_da_copa_do_brasil_e_o_sorteio_guardado(self):
        G = self.G
        cp = G["copas"]["copa"]
        it = next(i for i in apoio.chamar("GET", "/api/competicoes")["tela"]["lista"] if i["id"] == "copa:copa")
        par = next((p for p in cp.get("sorteio") or [] if self.meu in p), None)
        if par is None or self.meu not in cp["vivos"]:
            self.assertIsNone(it["resumo"])
            return
        adv = par[1] if par[0] == self.meu else par[0]
        self.assertEqual(it["resumo"]["adversario"], eng.nome_clube(G, adv))
        self.assertEqual(it["resumo"]["fase"], eng.fase_da_copa(cp))

    def test_grupos_da_libertadores_viram_tabela_do_meu_grupo(self):
        vistos = [it for _s, it in self.itens(lambda it: it["id"] == "copa:lib" and it.get("resumo"))
                  if it["resumo"]["tipo"] == "tabela"]
        self.assertTrue(vistos, "a Libertadores nunca teve grupos com o meu clube")
        for it in vistos:
            self.assertTrue(any(l["eu"] for l in it["resumo"]["linhas"]))

    def estadual_em_mata(self, meu_e_a, perna):
        """Uma copia do G com o meu estadual no mata-mata de ida e volta: o meu confronto e a x b."""
        import copy
        G = copy.deepcopy(self.G)
        chave, est = next((k, e) for k, e in eng.estaduais(G).items() if self.meu in e["times"])
        outro = next(c for c in est["times"] if c != self.meu)
        a, b = (self.meu, outro) if meu_e_a else (outro, self.meu)
        est["rodada"] = len(est["rodadas"])
        est["campeao"] = None
        est["mata_fase"], est["perna"] = 0, perna
        est["mata"] = [{"nome": "Semifinal", "ida_volta": True,
                        "jogos": [{"a": a, "b": b, "ida": [2, 1] if perna else None, "volta": None, "venc": None}]}]
        self.assertFalse(eng.estadual_terminado(est))
        return G, "est:" + chave

    def test_estadual_ida_e_volta_trocam_o_mandante(self):
        # est['perna'] 0 = a ida (a em casa); 1 = a volta (b em casa), outra semana
        for meu_e_a in (True, False):
            G, alvo = self.estadual_em_mata(meu_e_a, 0)
            r = competicoes._resumo_pontos(G, alvo, self.meu)
            self.assertEqual((r["tipo"], r["em_casa"], r["ida"], r["jogo_unico"]), ("confronto", meu_e_a, None, False))
            G, alvo = self.estadual_em_mata(meu_e_a, 1)
            r = competicoes._resumo_pontos(G, alvo, self.meu)
            self.assertEqual(r["em_casa"], not meu_e_a, "a volta tem o mandante trocado")
            # a ida [2, 1] e de a: vista do meu lado, inverte quando eu sou b
            self.assertEqual(r["ida"], [2, 1] if meu_e_a else [1, 2])
            self.assertIsNone(r["volta"])

    def test_abrir_o_hub_nao_mexe_no_mundo(self):
        G = self.G
        antes = json.dumps(G, sort_keys=True, default=str)
        for _ in range(3):
            apoio.chamar("GET", "/api/competicoes")
        self.assertEqual(json.dumps(G, sort_keys=True, default=str), antes, "abrir o hub mexeu no G")


if __name__ == "__main__":
    unittest.main()
