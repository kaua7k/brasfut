# -*- coding: utf-8 -*-
"""Socios reagem a resultado e ao preco da mensalidade (contrato socios 1127).

Divisao dos testes: test_socios_preco.py (motor) cobre a regra unitaria
(faixa, saida imediata, limites semanais, IA, eventos, painel); a rota POST e o
painel na tela ficam em test_api_mensalidade.py (web). Aqui ficam so o que os
dois nao cobrem: ida e volta do save, curva monotona, tendencia, IA ao longo de
semanas reais pela API, temporada inteira (acesso/rebaixamento/campeao/piso e
teto) e o POST persistindo no save.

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


def const(nome, padrao=None):
    """Constante do bloco de socios do motor; sem ela, o numero do contrato."""
    return getattr(eng, nome, padrao)


def _num(valor, padrao):
    return valor if isinstance(valor, (int, float)) else padrao


FAIXA_MIN = _num(const("SOCIOS_FAIXA_MIN"), 0.5)
FAIXA_MAX = _num(const("SOCIOS_FAIXA_MAX"), 2.5)
SAIDA_SEMANAL = _num(const("SOCIOS_SAIDA_SEMANA"), 0.03)
ENTRADA_SEMANAL = _num(const("SOCIOS_ENTRADA_SEMANA"), 0.015)
PISO = const("SOCIOS_PISO")    # {divisao: multiplo de demanda_torcida}
TETO = const("SOCIOS_TETO")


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
            lo, hi = eng.limites_base_socios(c)
            self.assertEqual(c["socios_base"], max(lo, min(hi, c["socios"])),
                             "migracao: socios_base = socios, preso entre piso e teto")
            self.assertIsInstance(c["socios_base"], int)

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

    def test_socios_mensal_usa_a_mensalidade_do_clube(self):
        G = mundo_novo(1132)
        c = G["clubes"][G["clube"]]
        c["mensalidade"] = 77
        self.assertEqual(eng.socios_mensal(c), c["socios"] * 77)


class TestSaidaImediataEConvergencia(Base):
    def _equilibrado(self, semente):
        G = mundo_novo(semente)
        c = G["clubes"][G["clube"]]
        c["socios"] = int(eng.socios_painel(G, c)["alvo"])  # parte do equilibrio na referencia
        return G, c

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
        if not isinstance(PISO, dict) or not isinstance(TETO, dict):
            self.skipTest("SOCIOS_PISO / SOCIOS_TETO ainda nao existem no motor")
        for c in clubes_br(self.G):
            d = eng.demanda_torcida(c)
            self.assertGreaterEqual(c["socios_base"], int(PISO[c["divisao"]] * d) - 1, c["nome"])
            self.assertLessEqual(c["socios_base"], int(TETO[c["divisao"]] * d) + 1, c["nome"])


class TestAPI(Base):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.G = mundo_novo(1170)
        cls.c = cls.G["clubes"][cls.G["clube"]]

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
