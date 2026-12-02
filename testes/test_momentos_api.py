# -*- coding: utf-8 -*-
"""Dados dos momentos-chave do front (redesign, fase 4): a carta do reforco que
a mesa devolve ao fechar, os titulos do meu clube que o avanco devolve e a
opcao de ligar ou desligar os momentos nas configuracoes."""

import os
import unittest

import apoio

eng = apoio.eng
from api import avanco, dto  # noqa: E402


class TestMomentosApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(777)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Momentos",
                                                    "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "A"][0]["id"]})
        cls.G = apoio.SESSAO.G

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def meu(self):
        return self.G["clubes"][self.G["clube"]]

    # ------------------------------------------------------------ configuracao
    def test_momentos_ligados_por_padrao_e_gravam(self):
        caminho = os.path.join(os.path.dirname(eng.SAVE), "brasfut_config.json")
        if os.path.exists(caminho):
            os.remove(caminho)
        self.assertIs(apoio.chamar("GET", "/api/config")["config"]["momentos"], True)
        r = apoio.chamar("POST", "/api/config", {"momentos": False})
        self.assertIs(r["config"]["momentos"], False)
        self.assertIs(apoio.chamar("GET", "/api/config")["config"]["momentos"], False)
        r = apoio.chamar("POST", "/api/config", {"momentos": True})
        self.assertIs(r["config"]["momentos"], True)
        os.remove(caminho)

    def test_campo_2d_ligado_por_padrao_e_grava(self):
        """A chave do campo 2D da partida ao vivo: Config.campo_2d, padrao ligado, fora do save."""
        caminho = os.path.join(os.path.dirname(eng.SAVE), "brasfut_config.json")
        if os.path.exists(caminho):
            os.remove(caminho)
        self.assertIs(apoio.chamar("GET", "/api/config")["config"]["campo_2d"], True)
        r = apoio.chamar("POST", "/api/config", {"campo_2d": False})
        self.assertIs(r["config"]["campo_2d"], False)
        self.assertIs(apoio.chamar("GET", "/api/config")["config"]["campo_2d"], False)
        self.assertIs(apoio.chamar("GET", "/api/config")["config"]["momentos"], True)   # uma chave nao mexe na outra
        r = apoio.chamar("POST", "/api/config", {"campo_2d": 0})                        # so aceita o tipo certo (bool)
        self.assertIs(r["config"]["campo_2d"], False)
        r = apoio.chamar("POST", "/api/config", {"campo_2d": True})
        self.assertIs(r["config"]["campo_2d"], True)
        os.remove(caminho)

    # ----------------------------------------------------------------- reforco
    def test_agente_livre_fechado_devolve_a_carta_do_reforco(self):
        G, c = self.G, self.meu()
        livres = sorted((j for j in G["jogadores"].values()
                         if j["clube"] is None and not eng.da_base(j)), key=lambda j: j["id"])
        j = livres[0]
        c["dinheiro"] = max(c["dinheiro"], 50_000_000)
        mesa = apoio.chamar("POST", "/api/mercado/mesa", {"tipo": "compra", "id": j["id"]})["mesa"]
        r = apoio.chamar("POST", "/api/mercado/propor", {
            "tipo": "compra", "id": j["id"],
            "proposta": {"salario": int(mesa["exigencia_num"] * 1.3), "anos": 3}})
        self.assertTrue(r["fechou"], r)
        carta = r["reforco"]["carta"]
        self.assertEqual(r["reforco"]["chegada"], "novo")
        self.assertEqual(carta["nome"], j["nome"])
        self.assertEqual(carta["overall"], j["ovr"])
        self.assertEqual(carta["posicao"], j["pos"])
        self.assertEqual(carta["idade"], j["idade"])
        self.assertEqual(carta["clube"], c["nome"], "a camisa e a do meu clube")
        self.assertIsInstance(carta["pais"], str)
        self.assertTrue(carta["pais"])
        self.assertIsInstance(carta["potencial"], str)
        self.assertEqual(carta["fisico"], int(j["cond"]))

    def test_renovacao_fechada_nao_e_reforco(self):
        G, c = self.G, self.meu()
        j = G["jogadores"][sorted(c["elenco"])[0]]
        j["contrato"] = 1
        c["dinheiro"] = max(c["dinheiro"], 50_000_000)
        mesa = apoio.chamar("POST", "/api/mercado/mesa", {"tipo": "renovacao", "id": j["id"]})["mesa"]
        r = apoio.chamar("POST", "/api/mercado/propor", {
            "tipo": "renovacao", "id": j["id"],
            "proposta": {"salario": int(mesa.get("exigencia_num", j["salario"]) * 1.5) or j["salario"] * 2,
                         "anos": 3}})
        if r["fechou"]:
            self.assertNotIn("reforco", r)

    # ------------------------------------------------------------------ titulos
    def test_titulos_novos_so_do_meu_clube_com_a_chave_da_pele(self):
        G, c = self.G, self.meu()
        antes = avanco.foto(G)
        self.assertEqual(dto.titulos_novos(G, antes), [])

        rival = next(x for x in G["clubes"].values() if x["id"] != c["id"])
        eng.dar_titulo(G, rival, "Copa do Brasil", comp="copa")
        self.assertEqual(dto.titulos_novos(G, antes), [], "titulo de rival nao e meu")

        copa = G["copas"]["copa"]["nome"]
        eng.dar_titulo(G, c, copa, comp="copa")
        liga = eng.nome_da_liga(G, c["divisao"])
        eng.dar_titulo(G, c, liga, comp="liga", sub=c["divisao"])
        eng.dar_titulo(G, c, "Torneio Inventado", comp="copa")
        novos = dto.titulos_novos(G, antes)
        self.assertEqual([t["nome"] for t in novos], [copa, liga, "Torneio Inventado"])
        self.assertEqual(novos[0]["chave"], "copa-do-brasil")
        self.assertEqual(novos[1]["chave"], "serie-a")
        self.assertEqual(novos[2]["chave"], "outra")
        self.assertEqual(novos[0]["temporada"], int(G["temporada"]))

        depois = avanco.foto(G)
        self.assertEqual(dto.titulos_novos(G, depois), [], "so o que veio depois da foto")

    def test_titulos_de_outro_clube_da_foto_nao_contam(self):
        G, c = self.G, self.meu()
        antes = dict(avanco.foto(G), clube=-1)
        eng.dar_titulo(G, c, G["copas"]["copa"]["nome"], comp="copa")
        self.assertEqual(dto.titulos_novos(G, antes), [])

    def test_avancar_devolve_a_lista_de_titulos(self):
        r = apoio.avancar()
        self.assertIsInstance(r["titulos"], list)


if __name__ == "__main__":
    unittest.main()
