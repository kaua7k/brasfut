# -*- coding: utf-8 -*-
"""Socios reagem a resultado e ao preco da mensalidade (contrato socios 1127).

Escrito contra o contrato, antes do motor: ate a entrega do branch do motor,
varios testes falham de proposito. Nao fixa numero de calibracao (o Design
ainda ajusta): testa direcao e limites, lendo as constantes do motor quando o
bloco existe e caindo nos numeros do contrato quando o nome nao e achado.
"""

import copy
import os
import re
import unittest

import apoio

eng = apoio.eng

CHAVES_PAINEL = ("numero", "variacao_4sem", "mensalidade", "referencia", "min", "max",
                 "receita_mes", "alvo", "tendencia", "causas", "historico", "curva")


def achar_const(*tokens, padrao=None):
    """Acha uma constante do motor cujo nome tem todos os tokens (SOCIOS_..._X).
    Sem achar, devolve `padrao` (o numero do contrato)."""
    for nome in dir(eng):
        if nome.isupper() and all(t in nome for t in tokens):
            return getattr(eng, nome)
    return padrao


FAIXA_MIN = achar_const("SOCIOS", "FAIXA", "MIN", padrao=0.5)
FAIXA_MAX = achar_const("SOCIOS", "FAIXA", "MAX", padrao=2.5)
SAIDA_SEMANAL = achar_const("SOCIOS", "SAIDA", padrao=0.03)
ENTRADA_SEMANAL = achar_const("SOCIOS", "ENTRADA", padrao=0.015)
PISO = achar_const("SOCIOS", "PISO")
TETO = achar_const("SOCIOS", "TETO")
for _v in ("FAIXA_MIN", "FAIXA_MAX", "SAIDA_SEMANAL", "ENTRADA_SEMANAL"):
    if not isinstance(globals()[_v], (int, float)):   # tupla/dict no motor: usa o contrato
        globals()[_v] = {"FAIXA_MIN": 0.5, "FAIXA_MAX": 2.5, "SAIDA_SEMANAL": 0.03,
                         "ENTRADA_SEMANAL": 0.015}[_v]


def mundo_novo(semente, divisao="A"):
    if os.path.exists(apoio.SAVE_TESTE):
        os.remove(apoio.SAVE_TESTE)
    eng.rng.seed(semente)
    clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Socios",
                                                "opcoes": {"sem_demissao": True}})["clubes"]
    apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == divisao][0]["id"]})
    return apoio.SESSAO.G


def referencia(c):
    return eng.MENSALIDADE_SOCIO[c["divisao"]]


def clubes_br(G):
    return [c for c in G["clubes"].values() if eng.brasileiro(c)]


def clube_de_fora(G):
    return next(c for c in G["clubes"].values() if eng.de_liga_ext(c))


def clube_ia(G, divisao=None):
    return next(c for c in clubes_br(G)
                if c["id"] != G["clube"] and (divisao is None or c["divisao"] == divisao))


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"


class TestMigracao(Base):
    def test_save_antigo_sem_mensalidade_nem_socios_base(self):
        G = mundo_novo(1127)
        for c in G["clubes"].values():
            c.pop("mensalidade", None)
            c.pop("socios_base", None)
        caminho = os.path.join(apoio.TMP, "save_antigo_socios.json")
        eng.salvar(G, caminho)
        novo = eng.carregar(caminho)
        for c in clubes_br(novo):
            self.assertEqual(c["mensalidade"], referencia(c), "migracao: referencia da divisao")
            self.assertIsInstance(c["mensalidade"], int)
            self.assertEqual(c["socios_base"], c["socios"], "migracao: socios_base = socios")
            self.assertIsInstance(c["socios_base"], int)

    def test_carreira_nova_ja_nasce_com_os_campos(self):
        G = mundo_novo(1128)
        for c in clubes_br(G):
            self.assertIn("mensalidade", c)
            self.assertIn("socios_base", c)

    def test_salvar_e_carregar_preservam_os_campos(self):
        G = mundo_novo(1129)
        c = G["clubes"][G["clube"]]
        eng.definir_mensalidade(G, c, referencia(c) + 7)
        c["socios_base"] = int(c["socios_base"]) + 123
        c["socios_hist"] = [[i, c["socios"] + i] for i in range(5)]
        ia = clube_ia(G)
        ia["mensalidade"] = referencia(ia) + 3
        caminho = os.path.join(apoio.TMP, "save_roundtrip_socios.json")
        eng.salvar(G, caminho)
        lido = eng.carregar(caminho)
        for cid in (c["id"], ia["id"]):
            for campo in ("mensalidade", "socios_base", "socios"):
                self.assertEqual(lido["clubes"][cid][campo], G["clubes"][cid][campo], campo)
        self.assertEqual(lido["clubes"][c["id"]]["socios_hist"], c["socios_hist"])


class TestPainelEFaixa(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.G = mundo_novo(1130)
        cls.c = cls.G["clubes"][cls.G["clube"]]

    def test_painel_tem_todas_as_chaves_e_curva_de_7_pontos(self):
        p = eng.socios_painel(self.G, self.c)
        for chave in CHAVES_PAINEL:
            self.assertIn(chave, p)
        self.assertEqual(len(p["curva"]), 7)
        for ponto in p["curva"]:
            self.assertEqual(set(ponto), {"mensalidade", "alvo", "receita_mes"})
        self.assertIn(p["tendencia"], ("sobe", "cai", "estavel"))
        self.assertIsInstance(p["causas"], list)
        self.assertEqual(p["referencia"], referencia(self.c))
        self.assertAlmostEqual(p["min"], FAIXA_MIN * p["referencia"], delta=1)
        self.assertAlmostEqual(p["max"], FAIXA_MAX * p["referencia"], delta=1)
        self.assertEqual(p["curva"][0]["mensalidade"], p["min"])
        self.assertEqual(p["curva"][-1]["mensalidade"], p["max"])

    def test_preco_maior_alvo_menor_e_receita_por_socio_maior(self):
        curva = eng.socios_painel(self.G, self.c)["curva"]
        precos = [x["mensalidade"] for x in curva]
        alvos = [x["alvo"] for x in curva]
        self.assertEqual(precos, sorted(set(precos)), "curva em ordem crescente de preco")
        self.assertTrue(all(a >= b for a, b in zip(alvos, alvos[1:])), "alvo nunca sobe com o preco")
        self.assertGreater(alvos[0], alvos[-1])
        # receita por socio = a propria mensalidade, que sobe ao longo da curva
        for x in curva:
            if x["alvo"]:
                self.assertAlmostEqual(x["receita_mes"] / x["alvo"], x["mensalidade"], delta=1)

    def test_definir_mensalidade_prende_na_faixa_e_devolve_int_e_str(self):
        ref = referencia(self.c)
        lo, hi = round(FAIXA_MIN * ref), round(FAIXA_MAX * ref)
        for pedido, esperado in ((10 ** 6, hi), (0, lo), (-50, lo), (ref, ref)):
            G = mundo_novo(1131)
            c = G["clubes"][G["clube"]]
            aplicado, recado = eng.definir_mensalidade(G, c, pedido)
            self.assertIsInstance(aplicado, int)
            self.assertIsInstance(recado, str)
            self.assertAlmostEqual(aplicado, esperado, delta=1, msg="pedido %s" % pedido)
            self.assertEqual(c["mensalidade"], aplicado)

    def test_socios_mensal_usa_a_mensalidade_do_clube(self):
        G = mundo_novo(1132)
        c = G["clubes"][G["clube"]]
        c["mensalidade"] = 77
        self.assertEqual(eng.socios_mensal(c), c["socios"] * 77)

    def test_clube_de_fora_sem_painel_e_sem_mensalidade_de_socio(self):
        G = mundo_novo(1133)
        fora = clube_de_fora(G)
        self.assertIsNone(eng.socios_painel(G, fora))
        self.assertEqual(eng.socios_mensal(fora), 0)


class TestSaidaImediataEConvergencia(Base):
    def _equilibrado(self, semente):
        G = mundo_novo(semente)
        c = G["clubes"][G["clube"]]
        c["socios"] = int(eng.socios_painel(G, c)["alvo"])  # parte do equilibrio na referencia
        return G, c

    def test_subir_o_preco_tira_socios_na_hora(self):
        G, c = self._equilibrado(1140)
        antes = c["socios"]
        eng.definir_mensalidade(G, c, round(FAIXA_MAX * referencia(c)))
        self.assertLess(c["socios"], antes, "subir o preco nao tem saida imediata")
        self.assertGreater(c["socios"], 0)

    def test_descer_o_preco_nao_traz_socios_na_hora(self):
        G, c = self._equilibrado(1141)
        antes = c["socios"]
        eng.definir_mensalidade(G, c, round(FAIXA_MIN * referencia(c)))
        self.assertEqual(c["socios"], antes, "entrada so vem aos poucos, nunca de uma vez")

    def test_anti_ciclo_sobe_embolsa_baixa_nao_devolve_os_socios(self):
        G, c = self._equilibrado(1142)
        antes = c["socios"]
        ref = referencia(c)
        eng.definir_mensalidade(G, c, round(FAIXA_MAX * ref))
        eng.definir_mensalidade(G, c, ref)
        self.assertLess(c["socios"], antes)

    def test_semana_respeita_limite_de_saida(self):
        G, c = self._equilibrado(1143)
        eng.definir_mensalidade(G, c, round(FAIXA_MAX * referencia(c)))
        for _ in range(6):
            antes = c["socios"]
            eng.economia_semanal(G)
            self.assertGreaterEqual(c["socios"], int(antes * (1 - SAIDA_SEMANAL)) - 1,
                                    "saiu mais que o limite semanal")
            self.assertLessEqual(c["socios"], antes, "preco alto demais: ninguem entra")

    def test_semana_respeita_limite_de_entrada(self):
        G, c = self._equilibrado(1144)
        eng.definir_mensalidade(G, c, round(FAIXA_MIN * referencia(c)))
        subiu = False
        for _ in range(6):
            antes = c["socios"]
            eng.economia_semanal(G)
            self.assertLessEqual(c["socios"], int(antes * (1 + ENTRADA_SEMANAL)) + 1,
                                 "entrou mais que o limite semanal")
            self.assertGreaterEqual(c["socios"], antes)
            subiu = subiu or c["socios"] > antes
        self.assertTrue(subiu, "preco baixo e ninguem entrou em 6 semanas")

    def test_historico_so_do_clube_do_jogador_e_com_20_semanas_no_maximo(self):
        G, c = self._equilibrado(1145)
        for _ in range(25):
            eng.economia_semanal(G)
            G["semana_abs"] = G.get("semana_abs", 0) + 1
        self.assertLessEqual(len(c["socios_hist"]), 20)
        self.assertGreater(len(c["socios_hist"]), 0)
        for par in c["socios_hist"]:
            self.assertEqual(len(par), 2)
        ia = clube_ia(G)
        self.assertFalse(ia.get("socios_hist"), "historico e so do clube do jogador")

    def test_painel_fala_a_verdade_da_tendencia(self):
        G, c = self._equilibrado(1146)
        eng.definir_mensalidade(G, c, round(FAIXA_MAX * referencia(c)))
        p = eng.socios_painel(G, c)
        self.assertEqual(p["tendencia"], "cai")
        self.assertTrue(p["causas"], "preco 2,5x sem nenhuma causa listada")
        eng.definir_mensalidade(G, c, round(FAIXA_MIN * referencia(c)))
        c["socios"] = max(1, int(c["socios"] * 0.5))
        self.assertEqual(eng.socios_painel(G, c)["tendencia"], "sobe")


class TestIA(Base):
    def test_ia_aperta_no_vermelho_fica_na_faixa_e_nao_toca_no_jogador(self):
        G = mundo_novo(1150)
        meu = G["clubes"][G["clube"]]
        meu["mensalidade"] = referencia(meu) + 5
        br_ia = [c for c in clubes_br(G) if c["id"] != G["clube"]]
        quebrado = br_ia[0]
        quebrado["dinheiro"] = -50_000_000
        ref_q = referencia(quebrado)
        antes = {c["id"]: c["mensalidade"] for c in G["clubes"].values() if "mensalidade" in c}
        for _ in range(9):   # mais de um mes
            quebrado["dinheiro"] = min(quebrado["dinheiro"], -50_000_000)
            apoio.avancar({"leve": True})
        self.assertEqual(meu["mensalidade"], antes[meu["id"]], "a IA mexeu no preco do jogador")
        self.assertGreater(quebrado["mensalidade"], ref_q, "caixa negativo: IA devia subir o preco")
        for c in clubes_br(G):
            ref = referencia(c)
            self.assertGreaterEqual(c["mensalidade"], round(0.8 * ref) - 1, c["nome"])
            self.assertLessEqual(c["mensalidade"], round(FAIXA_MAX * ref) + 1, c["nome"])
            if c["id"] != G["clube"]:
                self.assertLessEqual(c["mensalidade"], round(1.4 * ref) + 1,
                                     "IA passou de 1,4x a referencia: " + c["nome"])
        for c in G["clubes"].values():
            if not eng.brasileiro(c):
                self.assertEqual(eng.socios_mensal(c), 0)
                self.assertNotIn("mensalidade", c, "clube de fora ganhou mensalidade")


class TestTemporada(Base):
    """Uma temporada inteira; compara socios_base antes e depois da virada."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.G = G = mundo_novo(1160)
        for _ in range(80):
            if eng.temporada_encerrada(G):
                break
            apoio.avancar({"leve": True})
        assert eng.temporada_encerrada(G), "a temporada nao encerrou"
        cls.antes = {c["id"]: (c["divisao"], int(c["socios_base"])) for c in clubes_br(G)}
        cls.ordem = {d: list(eng.classificacao(G, G["ligas"][d])) for d in "ABCD"}
        apoio.avancar()   # a virada

    def test_acesso_nao_derruba_e_rebaixamento_nao_levanta_a_base(self):
        G = self.G
        sobem = descem = 0
        for cid, (div, base) in self.antes.items():
            c = G["clubes"][cid]
            if "ABCD".index(c["divisao"]) < "ABCD".index(div):
                sobem += 1
                self.assertGreaterEqual(c["socios_base"], base, "acesso derrubou a base: " + c["nome"])
            elif "ABCD".index(c["divisao"]) > "ABCD".index(div):
                descem += 1
                self.assertLessEqual(c["socios_base"], base, "rebaixamento levantou a base: " + c["nome"])
        self.assertGreater(sobem, 0)
        self.assertGreater(descem, 0)

    def test_campeoes_das_series_nao_perdem_base(self):
        for d in "ABCD":
            cid = self.ordem[d][0]
            if cid not in self.antes:
                continue
            c = self.G["clubes"][cid]
            if c["divisao"] != self.antes[cid][0]:
                continue   # campeao que mudou de serie e outro caso
            self.assertGreaterEqual(c["socios_base"], self.antes[cid][1], "campeao da Serie " + d)

    def test_base_dentro_do_piso_e_do_teto_da_demanda(self):
        if not isinstance(PISO, (int, float)) or not isinstance(TETO, (int, float)):
            self.skipTest("constantes de piso/teto (SOCIOS_*PISO*/*TETO*) nao achadas no motor")
        for c in clubes_br(self.G):
            d = eng.demanda_torcida(c)
            self.assertGreaterEqual(c["socios_base"], int(PISO * d) - 1, c["nome"])
            self.assertLessEqual(c["socios_base"], int(TETO * d) + 1, c["nome"])


class TestAPI(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.G = mundo_novo(1170)
        cls.c = cls.G["clubes"][cls.G["clube"]]

    def test_get_financas_traz_socios(self):
        tela = apoio.chamar("GET", "/api/financas")["tela"]
        self.assertIn("socios", tela)
        for chave in CHAVES_PAINEL:
            self.assertIn(chave, tela["socios"])
        self.assertEqual(len(tela["socios"]["curva"]), 7)

    def test_post_mensalidade_aplica_e_devolve_recado_e_tela(self):
        ref = referencia(self.c)
        alvo = ref + 4
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": alvo})
        self.assertIsInstance(r["recado"], str)
        self.assertTrue(r["recado"])
        self.assertEqual(self.c["mensalidade"], alvo)
        self.assertEqual(r["tela"]["socios"]["mensalidade"], alvo)

    def test_post_mensalidade_prende_na_faixa(self):
        ref = referencia(self.c)
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": 10 ** 6})
        self.assertAlmostEqual(r["tela"]["socios"]["mensalidade"], FAIXA_MAX * ref, delta=1)
        r = apoio.chamar("POST", "/api/financas/mensalidade", {"valor": 1})
        self.assertAlmostEqual(r["tela"]["socios"]["mensalidade"], FAIXA_MIN * ref, delta=1)

    def test_post_mensalidade_valida_inteiro(self):
        for corpo in ({}, {"valor": "abc"}, {"valor": None}, {"valor": [1]}, {"valor": {}}):
            apoio.chamar("POST", "/api/financas/mensalidade", corpo, status=400)

    def test_post_mensalidade_persiste_no_save(self):
        apoio.chamar("POST", "/api/financas/mensalidade", {"valor": referencia(self.c) + 2})
        lido = eng.carregar(apoio.SAVE_TESTE)
        self.assertEqual(lido["clubes"][self.c["id"]]["mensalidade"], referencia(self.c) + 2)


# --- testes que ja existiam antes do contrato 1127 (mantidos como estavam) ---


class TestSociosEconomia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(29)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Socios"})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "B"][0]["id"]})
        cls.G = apoio.SESSAO.G

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_mensalidade_por_divisao(self):
        for c in self.G["clubes"].values():
            if c["divisao"] in eng.MENSALIDADE_SOCIO:
                self.assertEqual(eng.socios_mensal(c), c["socios"] * eng.MENSALIDADE_SOCIO[c["divisao"]])
            else:
                self.assertEqual(eng.socios_mensal(c), 0, c["nome"])

    def test_peso_na_receita(self):
        # perto de 6% da receita do mes em cada serie: nem enfeite, nem fortuna
        for div in "ABCD":
            cls = [c for c in self.G["clubes"].values() if c["divisao"] == div]
            socios = sum(eng.socios_mensal(c) for c in cls)
            receita = sum(eng.receita_mensal(self.G, c) for c in cls)
            self.assertTrue(0.02 < socios / receita < 0.12, "%s: %.3f" % (div, socios / receita))

    def test_semana_lanca_no_extrato(self):
        G = self.G
        c = G["clubes"][G["clube"]]
        antes = int(eng.stats_ano(G).get("extrato", {}).get("socios", 0))
        eng.economia_semanal(G)
        depois = int(eng.stats_ano(G).get("extrato", {}).get("socios", 0))
        self.assertEqual(depois - antes, eng.socios_mensal(c) // 4)
        self.assertGreater(depois, antes)

    def test_financas_mostra(self):
        fin = apoio.chamar("GET", "/api/financas")
        texto = repr(fin)
        self.assertIn("Socios", texto)
        orc = eng.orcamento_mensal(self.G, self.G["clubes"][self.G["clube"]])
        self.assertEqual(orc["saldo"], orc["tv"] + orc["bilheteria"] + orc["socios"]
                         - orc["folha"] - orc["estrutura"])


if __name__ == "__main__":
    unittest.main()
