# -*- coding: utf-8 -*-
"""Socios reagem a resultado e ao preco da mensalidade (rodada 2026-11-27).

alvo = socios_base x fator_preco x momento; o numero anda ate o alvo toda
semana (sai 3%, entra 1,5%), subir o preco tira metade da perda na hora, a
virada mexe na base e a IA mexe no preco dela uma vez por mes.
"""

import copy
import os
import unittest

import apoio

eng = apoio.eng


class TestSociosPreco(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(41)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Socios Preco"})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "C"][0]["id"]})
        cls.G = apoio.SESSAO.G

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def _ia(self, div="B"):
        """Copia de um clube da IA da divisao (mexer nela nao muda o mundo)."""
        c = next(c for c in self.G["clubes"].values()
                 if c["divisao"] == div and c["id"] != self.G["clube"])
        return copy.deepcopy(c)

    # --- campos e migracao -------------------------------------------------

    def test_clube_novo_nasce_com_os_campos(self):
        for c in self.G["clubes"].values():
            if eng.brasileiro(c):
                self.assertEqual(c["mensalidade"], eng.MENSALIDADE_SOCIO[c["divisao"]], c["nome"])
                self.assertIsInstance(c["socios_base"], int)
            else:
                self.assertNotIn("mensalidade", c, c["nome"])
                self.assertIsNone(eng.socios_painel(self.G, c))

    def test_migracao_de_save_velho(self):
        G = copy.deepcopy(self.G)
        c = next(c for c in G["clubes"].values() if c["divisao"] == "A")
        for k in ("mensalidade", "socios_base", "socios_hist"):
            c.pop(k, None)
        eng.migrar(G)
        self.assertEqual(c["mensalidade"], 50)
        lo, hi = eng.limites_base_socios(c)
        self.assertEqual(c["socios_base"], min(max(c["socios"], lo), hi))

    def test_reabrir_o_save_nao_mexe_na_base(self):
        """A reputacao caiu no meio da temporada (o teto cai junto): reabrir o
        save nao pode prender a base de novo, so a virada prende."""
        G = copy.deepcopy(self.G)
        c = next(c for c in G["clubes"].values() if c["divisao"] == "A")
        c["socios_base"] = eng.limites_base_socios(c)[1]
        antes = c["socios_base"]
        c["reputacao"] = max(1, c["reputacao"] - 30)
        self.assertGreater(antes, eng.limites_base_socios(c)[1])
        eng.migrar(G)
        self.assertEqual(c["socios_base"], antes)

    # --- a cauda da fatia dos socios na receita (E2) --------------------------

    def _fatias(self, div):
        """socios / (receita + socios) de cada clube da IA da divisao, do menor para o maior."""
        fatias = []
        for c in self.G["clubes"].values():
            if c["divisao"] == div and c["id"] != self.G["clube"]:
                socios = eng.socios_mensal(c)
                fatias.append(socios / float(eng.receita_mensal(self.G, c) + socios))
        return sorted(fatias)

    def test_clube_novo_nao_nasce_com_socios_acima_do_teto_da_base(self):
        # o numero nasce de capacidade x sorteio: estadio enorme e torcida pequena (C e D) abriam
        # a serie com socios valendo 15-22% da receita. Vale para o mundo recem-criado do setUpClass:
        # se o setUp passar a avancar semanas, os eventos de socios mudam o numero e o teste deixa de
        # falar de clube novo
        for c in self.G["clubes"].values():
            if eng.brasileiro(c):
                self.assertLessEqual(c["socios"], eng.limites_base_socios(c)[1], c["nome"])

    def test_mundo_novo_sem_cauda_de_socios_na_receita(self):
        # medido em 8 seeds (testes/economia.py): C p90 9,5% e maximo 10,9%; D p90 6,6% e 8,2%. O
        # mundo daqui e o da seed 41 (e o p90 por indice, nao o interpolado do economia.py): mudar a
        # ordem em que novo_clube/criar_mundo consomem o rng desloca os clubes. O limite tem folga
        # (11%) e ainda pega o defeito de antes (C p90 13%, maximo 22%)
        for div in "ABCD":
            fatias = self._fatias(div)
            p90 = fatias[int(0.9 * (len(fatias) - 1))]
            self.assertLessEqual(p90, 0.11, "%s p90 %.3f" % (div, p90))
            self.assertLessEqual(fatias[-1], 0.13, "%s maximo %.3f" % (div, fatias[-1]))

    def test_save_antigo_com_socios_acima_do_teto_nao_muda_ao_reabrir(self):
        # o corte e do clube NOVO: quem salvou antes tem socios e base acima do teto de hoje, e
        # reabrir (migrar) so cria o que falta, nunca prende de novo (fix #57)
        G = copy.deepcopy(self.G)
        c = next(c for c in G["clubes"].values() if c["divisao"] == "C" and c["id"] != G["clube"])
        hi = eng.limites_base_socios(c)[1]
        c["socios"] = c["socios_base"] = hi * 3
        eng.migrar(G)
        self.assertEqual((c["socios"], c["socios_base"]), (hi * 3, hi * 3))
        eng.garantir_socios(c)
        self.assertEqual(c["socios"], hi * 3)

    # --- preco -------------------------------------------------------------

    def test_faixa_relativa_a_divisao(self):
        for div, (lo, hi) in {"A": (25, 125), "B": (15, 75), "C": (10, 50), "D": (6, 30)}.items():
            self.assertEqual(eng.faixa_mensalidade({"divisao": div}), (lo, hi))

    def test_fator_preco_um_na_referencia(self):
        c = self._ia("A")
        self.assertAlmostEqual(eng.fator_preco_socio(c, 50), 1.0)
        self.assertGreater(eng.fator_preco_socio(c, 25), 1.0)
        self.assertLess(eng.fator_preco_socio(c, 100), 1.0)

    def test_definir_prende_na_faixa(self):
        c = self._ia("B")
        self.assertEqual(eng.definir_mensalidade(self.G, c, 9999)[0], 75)
        self.assertEqual(c["mensalidade"], 75)
        self.assertEqual(eng.definir_mensalidade(self.G, c, 1)[0], 15)
        self.assertEqual(eng.definir_mensalidade(self.G, c, -5)[0], 15)

    def test_subir_tira_metade_do_excesso_na_hora(self):
        c = self._ia("B")
        c["socios"] = c["socios_base"]
        n = c["socios"]
        _, recado = eng.definir_mensalidade(self.G, c, 45)
        alvo = eng.socios_alvo(self.G, c, eng.momento_do_clube(self.G, c)[0])
        self.assertLess(alvo, n)
        self.assertEqual(c["socios"], n - round(eng.SOCIOS_SAIDA_IMEDIATA * (n - alvo)))
        self.assertIn("cancelaram", recado)

    def test_baixar_nao_traz_ninguem_na_hora(self):
        c = self._ia("B")
        n = c["socios"]
        eng.definir_mensalidade(self.G, c, 20)
        self.assertEqual(c["socios"], n)

    def test_clube_de_fora_nao_tem_preco(self):
        fora = next(c for c in self.G["clubes"].values() if not eng.brasileiro(c))
        self.assertEqual(eng.definir_mensalidade(self.G, fora, 30)[0], 0)
        self.assertEqual(eng.socios_mensal(fora), 0)

    # --- semana ------------------------------------------------------------

    def test_sai_ate_3_e_entra_ate_1_5_por_semana(self):
        c = {"socios": 10_000}
        eng._passo_socios(c, 0)
        self.assertEqual(c["socios"], 9_700)
        c = {"socios": 10_000}
        eng._passo_socios(c, 50_000)
        self.assertEqual(c["socios"], 10_150)
        c = {"socios": 10_000}
        eng._passo_socios(c, 10_040)
        self.assertEqual(c["socios"], 10_040)       # nao passa do alvo

    def test_ciclo_de_preco_nao_rende_mais_que_preco_fixo(self):
        """Subir, embolsar e baixar perde para o melhor preco fixo."""
        c0 = self._ia("A")
        c0["socios"] = c0["socios_base"]
        lo, hi = eng.faixa_mensalidade(c0)

        def receita(precos):
            c = copy.deepcopy(c0)
            total = 0
            for p in precos:
                if p != eng.mensalidade_de(c):
                    eng._aplicar_mensalidade(self.G, c, p, 1.0)
                eng._passo_socios(c, eng.socios_alvo(self.G, c, 1.0))
                total += eng.socios_mensal(c)
            return total

        semanas = 104
        fixo = max(receita([p] * semanas) for p in range(lo, hi + 1))
        for alto in (60, 75, 100, 125):
            for dur in (2, 4, 8):
                ciclo = ([alto] * dur + [50] * 8) * (semanas // (dur + 8) + 1)
                self.assertLessEqual(receita(ciclo[:semanas]), fixo, (alto, dur))

    def test_semana_mexe_so_o_historico_do_meu(self):
        G = copy.deepcopy(self.G)
        for _ in range(eng.SOCIOS_HIST + 3):
            G["semana_abs"] = eng.semana_absoluta(G) + 1
            eng.socios_semana(G)
        meu = G["clubes"][G["clube"]]
        self.assertEqual(len(meu["socios_hist"]), eng.SOCIOS_HIST)
        self.assertEqual(meu["socios_hist"][-1], [eng.semana_absoluta(G), meu["socios"]])
        for c in G["clubes"].values():
            if c["id"] != G["clube"]:
                self.assertNotIn("socios_hist", c)

    def test_economia_semanal_paga_pela_mensalidade(self):
        G = copy.deepcopy(self.G)
        c = G["clubes"][G["clube"]]
        eng.definir_mensalidade(G, c, 30)
        antes = int(eng.stats_ano(G).get("extrato", {}).get("socios", 0))
        eng.economia_semanal(G)
        depois = int(eng.stats_ano(G).get("extrato", {}).get("socios", 0))
        self.assertEqual(depois - antes, c["socios"] * 30 // 4)

    # --- IA ----------------------------------------------------------------

    def test_ia_nao_age_na_semana_zero(self):
        G = copy.deepcopy(self.G)
        G["semana_abs"] = 0
        for c in G["clubes"].values():
            if eng.brasileiro(c) and c["id"] != G["clube"]:
                c["dinheiro"] = -1_000_000
        eng.socios_semana(G)
        for c in G["clubes"].values():
            if eng.brasileiro(c):
                self.assertEqual(c["mensalidade"], eng.mensalidade_referencia(c), c["nome"])
        G["semana_abs"] = eng.SEMANAS_POR_MES
        eng.socios_semana(G)
        self.assertTrue(any(c["mensalidade"] > eng.mensalidade_referencia(c)
                            for c in G["clubes"].values() if eng.brasileiro(c)))

    def test_historico_sem_semana_repetida(self):
        G = copy.deepcopy(self.G)
        G["semana_abs"] = eng.semana_absoluta(G) + 1
        eng.socios_semana(G)
        eng.socios_semana(G)
        hist = G["clubes"][G["clube"]]["socios_hist"]
        semanas = [s for s, _ in hist]
        self.assertEqual(len(semanas), len(set(semanas)))
        self.assertEqual(hist[-1][1], G["clubes"][G["clube"]]["socios"])

    def test_ia_no_vermelho_sobe_ate_o_teto(self):
        c = self._ia("A")
        c["dinheiro"] = -1_000_000
        for _ in range(12):
            eng.ia_mensalidade(self.G, c, 1.0)
        self.assertEqual(c["mensalidade"], round(50 * eng.SOCIOS_IA_TETO))

    def test_ia_folgada_e_sem_socio_desce_ate_o_piso(self):
        c = self._ia("A")
        c["dinheiro"] = 10 ** 10
        c["elenco"] = []                 # sem folha: nunca sob pressao
        c["socios"] = int(c["socios_base"] * 0.5)
        for _ in range(12):
            eng.ia_mensalidade(self.G, c, 1.0)
        self.assertEqual(c["mensalidade"], round(50 * eng.SOCIOS_IA_PISO))

    def test_ia_volta_para_a_referencia(self):
        c = self._ia("A")
        c["dinheiro"] = 10 ** 10
        c["elenco"] = []
        c["mensalidade"] = 70
        for _ in range(20):
            eng.ia_mensalidade(self.G, c, 1.0)
        self.assertEqual(c["mensalidade"], 50)

    def test_ia_nunca_mexe_no_preco_do_jogador(self):
        G = copy.deepcopy(self.G)
        meu = G["clubes"][G["clube"]]
        meu["dinheiro"] = -5_000_000
        eng.definir_mensalidade(G, meu, 13)
        for _ in range(3 * eng.SEMANAS_POR_MES):
            G["semana_abs"] = eng.semana_absoluta(G) + 1
            eng.socios_semana(G)
        self.assertEqual(meu["mensalidade"], 13)

    # --- virada ------------------------------------------------------------

    def test_eventos_somam_com_teto_no_ano(self):
        G = self.G
        c = self._ia("B")
        lo, hi = eng.limites_base_socios(c)
        c["socios_base"] = base = (lo + hi) // 3
        t = int(G["temporada"])
        c["titulos_hist"] = [{"nome": "Brasileirao Serie B", "temporada": t},
                             {"nome": "Libertadores", "temporada": t},
                             {"nome": "Paulistao", "temporada": t},
                             {"nome": "Copa do Brasil", "temporada": t - 1},
                             {"nome": eng.COPINHA_NOME, "temporada": t}]
        causas = eng.eventos_socios(G, c, "acesso")
        # 10 + 12 + 4 + 8 = 34%, preso em +20%
        self.assertEqual(c["socios_base"], round(base * (1 + eng.SOCIOS_CAP_EVENTOS_ANO)))
        self.assertEqual(len(causas), 5)
        self.assertEqual(c["socios_eventos"], causas)

    def test_eventos_somam_titulo_e_rebaixamento(self):
        c = self._ia("C")
        lo, hi = eng.limites_base_socios(c)
        c["socios_base"] = base = (lo + hi) // 2
        c["titulos_hist"] = [{"nome": "Paulistao", "temporada": int(self.G["temporada"])}]
        eng.eventos_socios(self.G, c, "rebaixamento")
        self.assertEqual(c["socios_base"], round(base * (1 + 0.04 - 0.12)))

    def test_base_fica_entre_piso_e_teto(self):
        c = self._ia("C")
        c["titulos_hist"] = []
        lo, hi = eng.limites_base_socios(c)
        self.assertEqual((lo, hi), (round(eng.SOCIOS_PISO["C"] * eng.demanda_torcida(c)),
                                    round(eng.SOCIOS_TETO["C"] * eng.demanda_torcida(c))))
        c["socios_base"] = int(lo * 1.05)
        eng.eventos_socios(self.G, c, "rebaixamento")
        self.assertEqual(c["socios_base"], lo)
        c["socios_base"] = hi * 2                   # acima do teto: volta na virada
        eng.eventos_socios(self.G, c)
        self.assertEqual(c["socios_base"], hi)

    def test_alvo_preso_entre_limites(self):
        c = self._ia("A")
        lo, hi = eng.limites_base_socios(c)
        c["socios_base"] = hi
        self.assertEqual(eng.socios_alvo(self.G, c, 1.20, preco=25), round(eng.SOCIOS_ALVO_TETO * hi))
        c["socios_base"] = lo
        self.assertEqual(eng.socios_alvo(self.G, c, 0.80, preco=125), round(eng.SOCIOS_ALVO_PISO * lo))

    def test_mudou_de_divisao_ia_volta_para_a_referencia(self):
        c = self._ia("B")
        c["mensalidade"] = 40
        c["divisao"] = "A"
        self.assertIsNone(eng.mensalidade_nova_divisao(self.G, c))
        self.assertEqual(c["mensalidade"], 50)

    def test_mudou_de_divisao_jogador_mantem_a_proporcao_com_aviso(self):
        G = copy.deepcopy(self.G)
        meu = G["clubes"][G["clube"]]
        meu["mensalidade"] = 50                   # 2,5x da referencia da Serie C
        n = meu["socios"]
        meu["divisao"] = "D"
        aviso = eng.mensalidade_nova_divisao(G, meu, "C")
        self.assertEqual(meu["mensalidade"], 30)  # 2,5x da referencia da D
        self.assertEqual(meu["socios"], n)        # a razao nao mudou: ninguem sai na hora
        self.assertIn("R$ 50 para R$ 30", aviso)
        self.assertIn("mesma proporcao", aviso)
        self.assertIn(aviso, G["noticias"][-1])

    def test_b_c_d_na_referencia_termina_na_referencia_da_d(self):
        G = copy.deepcopy(self.G)
        meu = G["clubes"][G["clube"]]
        meu["divisao"], meu["mensalidade"] = "B", 30
        for de, para in (("B", "C"), ("C", "D")):
            meu["divisao"] = para
            eng.mensalidade_nova_divisao(G, meu, de)
        self.assertEqual(meu["mensalidade"], eng.MENSALIDADE_SOCIO["D"])

    def test_subindo_a_proporcao_acompanha(self):
        G = copy.deepcopy(self.G)
        meu = G["clubes"][G["clube"]]
        meu["divisao"], meu["mensalidade"] = "D", 18      # 1,5x
        meu["divisao"] = "C"
        eng.mensalidade_nova_divisao(G, meu, "D")
        self.assertEqual(meu["mensalidade"], 30)          # 1,5x de 20

    # --- painel ------------------------------------------------------------

    def test_painel_no_formato_do_contrato(self):
        G = copy.deepcopy(self.G)
        meu = G["clubes"][G["clube"]]
        for _ in range(6):
            G["semana_abs"] = eng.semana_absoluta(G) + 1
            eng.socios_semana(G)
        eng.definir_mensalidade(G, meu, 26)
        p = eng.socios_painel(G, meu)
        chaves = {"numero", "variacao_4sem", "mensalidade", "referencia", "min", "max",
                  "receita_mes", "alvo", "tendencia", "causas", "historico", "curva"}
        self.assertEqual(set(p), chaves)
        self.assertEqual(p["numero"], meu["socios"])
        self.assertEqual((p["mensalidade"], p["referencia"], p["min"], p["max"]), (26, 20, 10, 50))
        self.assertEqual(p["receita_mes"], meu["socios"] * 26)
        self.assertIn(p["tendencia"], ("sobe", "cai", "estavel"))
        self.assertTrue(any("acima da referencia" in x for x in p["causas"]), p["causas"])
        self.assertEqual(len(p["curva"]), eng.SOCIOS_CURVA_PONTOS)
        self.assertEqual(p["curva"][0]["mensalidade"], 10)
        self.assertEqual(p["curva"][-1]["mensalidade"], 50)
        for ponto in p["curva"]:
            self.assertEqual(ponto["receita_mes"], ponto["alvo"] * ponto["mensalidade"])
        self.assertEqual(p["historico"], meu["socios_hist"])
        self.assertEqual(p["variacao_4sem"], meu["socios"] - meu["socios_hist"][-5][1])


if __name__ == "__main__":
    unittest.main()
