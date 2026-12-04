# -*- coding: utf-8 -*-
"""Carreira nova em 2027 (2026-12-03): composicao A/B/C/D depois do acesso e do descenso de 2026, Libertadores e
Sul-Americana com os classificados reais e reputacao na ordem do Ranking Nacional de Clubes da CBF 2026.

Fontes e decisoes em docs/mundo-2027.md. O que se promete aqui:
- a temporada inicial e 2027 e cada serie tem 20 clubes, sem repetidos;
- A 2027 = A 2026 sem os 4 rebaixados e com os 4 acessos da B (Fortaleza venceu o Criciuma nos play-offs);
- B 2027 = os 4 rebaixados da A + os 12 que ficaram + os 4 acessos da C; C com 20 dos 24 reais (os de melhor ranking CBF);
- Libertadores e Sul-Americana do primeiro ano saem de dados_clubes.CLASSIFICADOS_2027, nao da reputacao;
- reputacao na ordem do ranking CBF (Corinthians, 2o, acima do Palmeiras, 3o) e a escala da economia nao muda.
"""

import unittest

import apoio

eng = apoio.eng

A_2027 = {"Flamengo", "Palmeiras", "Cruzeiro", "Fluminense", "Bahia", "Athletico-PR", "Santos", "Red Bull Bragantino",
          "Vasco da Gama", "Atletico-MG", "Sao Paulo", "Corinthians", "Coritiba", "Vitoria", "Mirassol", "Gremio",
          "Novorizontino", "Juventude", "Vila Nova", "Fortaleza"}
B_2027 = {"Botafogo", "Internacional", "Remo", "Chapecoense", "Ceara", "Sport", "Atletico-GO", "Botafogo-SP", "CRB",
          "Criciuma", "Cuiaba", "Goias", "Nautico", "Operario-PR", "Sao Bernardo", "Athletic", "Maringa", "Ferroviaria",
          "Santa Cruz", "Inter de Limeira"}
NOVOS = {"Inter de Limeira", "ASA", "Barra", "Maranhao"}


def _nomes(G, div):
    return {c["nome"] for c in G["clubes"].values() if c["divisao"] == div}


class TestMundo2027(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        eng.rng.seed(11)
        cls.G = eng.criar_mundo("Teste 2027")

    def test_comeca_em_2027_com_20_clubes_por_serie(self):
        self.assertEqual(self.G["temporada"], 2027)
        for div in "ABCD":
            self.assertEqual(len(_nomes(self.G, div)), 20, div)
        todos = [c["nome"] for c in self.G["clubes"].values() if c["divisao"] in "ABCD"]
        self.assertEqual(len(todos), len(set(todos)))

    def test_serie_a_e_b_de_2027(self):
        self.assertEqual(_nomes(self.G, "A"), A_2027)
        self.assertEqual(_nomes(self.G, "B"), B_2027)

    def test_rebaixados_e_promovidos_de_2026(self):
        a, b = _nomes(self.G, "A"), _nomes(self.G, "B")
        for rebaixado in ("Botafogo", "Internacional", "Remo", "Chapecoense"):
            self.assertNotIn(rebaixado, a)
            self.assertIn(rebaixado, b)
        for promovido in ("Novorizontino", "Juventude", "Vila Nova", "Fortaleza"):
            self.assertIn(promovido, a)
        self.assertIn("Criciuma", b)                          # perdeu o play-off para o Fortaleza
        for caiu_da_b in ("Avai", "Londrina", "America-MG", "Ponte Preta"):
            self.assertIn(caiu_da_b, _nomes(self.G, "C"))
        for saiu in ("Joinville", "Campinense", "Boavista", "Central"):
            self.assertNotIn(saiu, {c["nome"] for c in self.G["clubes"].values()})

    def test_serie_c_tem_os_20_de_melhor_ranking_dos_24_reais(self):
        c = _nomes(self.G, "C")
        for fora in ("Gama", "Goiatuba", "Nacional-AM", "Uberlandia"):
            self.assertNotIn(fora, c)
        for dentro in ("ABC", "America-MG", "ASA", "Avai", "Londrina", "Ponte Preta", "Barra", "Maranhao", "Paysandu"):
            self.assertIn(dentro, c)

    def test_clubes_novos_entram_com_dados_minimos(self):
        por_nome = {c["nome"]: c for c in self.G["clubes"].values()}
        for nome in NOVOS:
            c = por_nome[nome]
            self.assertTrue(c["uf"] and c["estadio"] and c["capacidade"] > 0, nome)
            self.assertGreaterEqual(len(c["elenco"]), 18, nome)       # elenco gerado, completo

    def test_estadios_conferidos_com_fonte(self):
        """Estadio e capacidade conferidos (docs/estadios-2027.md): nao voltam ao palpite."""
        por_nome = {c["nome"]: c for c in self.G["clubes"].values() if c["divisao"] in "ABCD"}   # "Athletic" e tambem o de Bilbao
        esperado = {
            "Inter de Limeira": ("Major Jose Levy Sobrinho", 18000),
            "ASA": ("Coaracy da Mata Fonseca", 12000),
            "Barra": ("Arena Barra FC", 5500),
            "Maranhao": ("Castelao-MA", 40149),
            "Vila Nova": ("OBA", 11788),            # 14525 era o numero do Goias, copiado
            "Floresta": ("Presidente Vargas", 20268),
            "Ypiranga": ("Colosso da Lagoa", 22000),
            "Athletic": ("Joaquim Portugal", 6324),
            "Remo": ("Mangueirao", 53635),
            "Palmeiras": ("Nubank Parque", 43713),
            "Athletico-PR": ("Arena da Baixada", 42372),
        }
        for nome, (estadio, cap) in esperado.items():
            self.assertEqual((por_nome[nome]["estadio"], por_nome[nome]["capacidade"]), (estadio, cap), nome)

    def test_libertadores_e_sul_americana_com_os_classificados_reais(self):
        import dados_clubes
        cl = dados_clubes.CLASSIFICADOS_2027
        por_id = {c["id"]: c["nome"] for c in self.G["clubes"].values()}
        lib = [por_id[i] for i in self.G["copas"]["lib"]["vivos"] if por_id[i] in A_2027 | B_2027]
        sul = [por_id[i] for i in self.G["copas"]["sul"]["vivos"] if por_id[i] in A_2027 | B_2027]
        self.assertEqual(lib, cl["lib"])
        self.assertEqual(sul, cl["sul"])
        self.assertFalse(cl["pendente"])                        # a final de 06/12 da vaga aos dois finalistas: o Gremio entra de qualquer jeito
        self.assertIn(cl["vaga_copa_do_brasil"], cl["lib"])
        self.assertEqual({"Palmeiras", "Flamengo", "Cruzeiro", "Fluminense", "Bahia", "Athletico-PR", "Santos"} - set(cl["lib"]), set())
        for rebaixado in ("Botafogo", "Internacional"):         # nao jogam copa continental so porque a reputacao e alta
            self.assertNotIn(rebaixado, lib + sul)

    def test_reputacao_na_ordem_do_ranking_cbf_2026(self):
        rep = {c["nome"]: c["reputacao"] for c in self.G["clubes"].values() if c["divisao"] in "ABCD"}
        # ordem do ranking (pontos): Flamengo > Corinthians > Palmeiras > Atletico-MG > Sao Paulo > Fluminense > Botafogo > Athletico-PR
        ordem = ["Flamengo", "Corinthians", "Palmeiras", "Atletico-MG", "Sao Paulo", "Fluminense", "Botafogo", "Athletico-PR",
                 "Bahia", "Vasco da Gama", "Cruzeiro", "Gremio", "Fortaleza", "Internacional", "Red Bull Bragantino", "Santos",
                 "Juventude", "Atletico-GO", "America-MG", "Vitoria", "Ceara"]
        for acima, abaixo in zip(ordem, ordem[1:]):
            self.assertGreaterEqual(rep[acima], rep[abaixo], (acima, abaixo))
        self.assertGreater(rep["Corinthians"], rep["Botafogo"])
        self.assertGreater(rep["Athletico-PR"], rep["Santos"])

    def test_escala_da_reputacao_nao_muda(self):
        antigas = sorted([92, 91, 86, 85, 85, 83, 82, 82, 82, 81, 79, 78, 77, 76, 72, 70, 69, 67, 63, 61,
                          72, 66, 62, 61, 60, 58, 56, 55, 54, 54, 53, 52, 52, 51, 48, 47, 46, 46, 44, 43,
                          48, 47, 46, 44, 43, 42, 42, 41, 40, 39, 39, 38, 37, 36, 36, 35, 34, 34, 33, 32,
                          38, 40, 36, 33, 33, 31, 30, 31, 30, 30, 29, 29, 28, 27, 27, 26, 26, 25, 24, 23], reverse=True)
        novas = sorted((c["reputacao"] for c in self.G["clubes"].values() if c["divisao"] in "ABCD"), reverse=True)
        self.assertEqual(novas, antigas)


if __name__ == "__main__":
    unittest.main()
