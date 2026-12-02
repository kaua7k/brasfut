# -*- coding: utf-8 -*-
"""Partida 2D, PR 1 (motor + API; ata docs/three-amigos/2026-12-01-partida-2d.md): a partida ANOTA as chances que
ja sorteia (r["chances"] = [(minuto, lado, desfecho)], desfecho em gol/defesa/escanteio/fora) sem sortear nada a
mais, so na partida (fora do save). Aceites 1 a 4 da ata: teste de ouro (mesma semente, resultado e save
identicos com e sem o registro), soma por desfecho = stats, cada gol tem evento no mesmo minuto, e a funcao
pura do campo (espelho do que a tela calcula) nunca mostra nada com minuto > M."""

import collections
import contextlib
import copy
import io
import json
import os
import shutil
import tempfile
import unittest

import apoio

eng = apoio.eng
from api import dto  # noqa: E402


def _sem_chances(r):
    return {k: v for k, v in r.items() if k != "chances"}


def _mundo_json(G):
    return json.dumps(G, sort_keys=True, default=str)


class TestChancesDaPartida(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        cls.flag_antes = eng.REGISTRAR_CHANCES
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2026)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "2D", "opcoes": {"sem_demissao": True}})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        for _ in range(4):
            apoio.avancar()
        cls.base = copy.deepcopy(apoio.SESSAO.G)
        times = [c for c in cls.base["ligas"]["A"]["times"]]
        cls.pares = [(times[i], times[i + 1]) for i in range(0, 12, 2)]

    @classmethod
    def tearDownClass(cls):
        eng.REGISTRAR_CHANCES = cls.flag_antes
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def tearDown(self):
        eng.REGISTRAR_CHANCES = True

    def jogar(self, registrar, semente, par):
        G = copy.deepcopy(self.base)
        eng.REGISTRAR_CHANCES = registrar
        eng.rng.seed(semente)
        return G, eng.simular(G, par[0], par[1], "liga")

    # ------------------------------------------------------------- aceite 1: teste de ouro
    def test_de_ouro_uma_partida_mesma_semente_mesmo_resultado(self):
        for semente, par in zip((11, 22, 33), self.pares):
            Gc, com = self.jogar(True, semente, par)
            Gs, sem = self.jogar(False, semente, par)
            self.assertIn("chances", com)
            self.assertNotIn("chances", sem)
            self.assertEqual((com["gc"], com["gf"]), (sem["gc"], sem["gf"]))
            self.assertEqual(com["stats"], sem["stats"])
            self.assertEqual(com["eventos"], sem["eventos"])
            self.assertEqual(_sem_chances(com), sem)
            self.assertEqual(_mundo_json(Gc), _mundo_json(Gs), "o mundo mudou com o registro de chances")
            # e o rng parou no mesmo ponto: o proximo sorteio e igual
            eng.REGISTRAR_CHANCES = True
            eng.rng.seed(semente)
            eng.simular(copy.deepcopy(self.base), par[0], par[1], "liga")
            depois_com = eng.rng.random()
            eng.REGISTRAR_CHANCES = False
            eng.rng.seed(semente)
            eng.simular(copy.deepcopy(self.base), par[0], par[1], "liga")
            self.assertEqual(depois_com, eng.rng.random(), "o registro consumiu rng")

    def test_de_ouro_semanas_e_o_save_sai_identico(self):
        pasta = tempfile.mkdtemp(prefix="brasfut-2d-", dir=apoio.TMP)
        self.addCleanup(shutil.rmtree, pasta, True)
        saidas = {}
        for registrar in (True, False):
            G = copy.deepcopy(self.base)
            eng.REGISTRAR_CHANCES = registrar
            eng.rng.seed(777)
            for _ in range(3):
                with contextlib.redirect_stdout(io.StringIO()):
                    eng.jogar_semana(G)
            if registrar:
                self.assertTrue(any("chances" in r for r in G["ultimos_meus"]),
                                "as chances nao ficaram em memoria na semana")
            caminho = os.path.join(pasta, "save_%s.json" % registrar)
            eng.salvar(G, caminho)
            with open(caminho, "rb") as f:
                saidas[registrar] = f.read()
        self.assertEqual(saidas[True], saidas[False], "o save mudou com o registro de chances")
        self.assertNotIn(b'"chances"', saidas[True], "as chances foram para o save")

    # ------------------------------------------------------------- aceite 2: soma por desfecho
    def test_soma_por_desfecho_bate_com_stats_e_cada_gol_tem_evento(self):
        for semente in range(1, 9):
            G, r = self.jogar(True, semente, self.pares[semente % len(self.pares)])
            cs, st = r["chances"], r["stats"]
            for lado in (0, 1):
                do_lado = [c for c in cs if c[1] == lado]
                cont = collections.Counter(c[2] for c in do_lado)
                self.assertEqual(len(do_lado), st["chutes"][lado], "chutes lado %d" % lado)
                self.assertEqual(cont["gol"] + cont["defesa"], st["no_gol"][lado], "no gol lado %d" % lado)
                self.assertEqual(cont["defesa"], st["defesas"][1 - lado], "defesas do goleiro rival")
                self.assertEqual(cont["escanteio"], st["escanteios"][lado], "escanteios lado %d" % lado)
                self.assertEqual(cont["gol"], (r["gc"], r["gf"])[lado], "gols lado %d" % lado)
            gols_evento = collections.Counter((e[0], e[1]) for e in r["eventos"] if e[2] == "gol")
            gols_chance = collections.Counter((c[0], c[1]) for c in cs if c[2] == "gol")
            self.assertEqual(gols_chance, gols_evento, "gol sem evento no mesmo minuto (ou o contrario)")
            self.assertEqual([c[0] for c in cs], sorted(c[0] for c in cs), "chances fora de ordem")
            for minuto, lado, desfecho in cs:
                self.assertIn(desfecho, dto.DESFECHOS_CHANCE)
                self.assertIn(lado, (0, 1))
                self.assertTrue(1 <= minuto <= 92, minuto)      # 3 periodos: 1-45, 46-70 e 71-92 (acrescimos)

    # ------------------------------------------------------------- intervalo e fim
    def test_foto_do_intervalo_traz_so_o_primeiro_tempo_e_e_prefixo_do_jogo(self):
        G = copy.deepcopy(self.base)
        eng.rng.seed(5)
        a, b = self.pares[0]
        gen = eng.partida(G, a, b, "liga", pausar_lado=0)
        foto = next(gen)
        self.assertTrue(foto["chances"], "o primeiro tempo nao teve chance?")
        self.assertTrue(all(c[0] <= 45 for c in foto["chances"]), "chance do 2o tempo no intervalo")
        try:
            gen.send({})
        except StopIteration as fim:
            r = fim.value
        self.assertEqual(foto["chances"], [c for c in r["chances"] if c[0] <= 45])
        # dto.intervalo leva as chances do 1o tempo
        tela = dto.intervalo(G, a, b, foto)
        self.assertEqual(tela["chances"], [{"minuto": m, "lado": l, "desfecho": d} for m, l, d in foto["chances"]])
        self.assertTrue(all(c["minuto"] <= 45 for c in tela["chances"]))

    def test_dto_partida_leva_as_chances_so_quando_recebe(self):
        G, r = self.jogar(True, 9, self.pares[1])
        reg = eng.registro_partida(G, r)
        com = dto.partida(reg, G, r["chances"])
        self.assertEqual(com["chances"], dto.chances_json(r["chances"]))
        self.assertNotIn("chances", dto.partida(reg, G))
        # o registro guardado no save nao tem chances
        self.assertNotIn("chances", reg)

    def test_a_rota_de_avancar_entrega_chances_em_partidas_e_nao_em_jogos(self):
        apoio.chamar("POST", "/api/novo", {"nome": "2D", "opcoes": {"sem_demissao": True}, "slot": 1})
        eng.rng.seed(2026)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "2D", "opcoes": {"sem_demissao": True}, "slot": 1})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": next(c["id"] for c in clubes if c["divisao"] == "A")})
        achou = False
        for _ in range(8):
            r = apoio.avancar()
            if r.get("partidas"):
                achou = True
                self.assertEqual(len(r["partidas"]), len(r["jogos"]))
                for p, j in zip(r["partidas"], r["jogos"]):
                    self.assertEqual(p["chances"], dto.chances_json(apoio.SESSAO.G["ultimos_meus"][r["jogos"].index(j)]["chances"]))
                    self.assertNotIn("chances", j, "as chances foram duas vezes na resposta")
                break
        self.assertTrue(achou, "nenhuma semana com jogo meu em 8 semanas")

    # ------------------------------------------------------------- aceites 3 e 4: a funcao pura do campo
    def campo(self, r):
        chances = dto.chances_json(r["chances"])
        eventos = [{"minuto": m, "lado": l, "tipo": t} for m, l, t, _p, _x in r["eventos"] if t != "gol"]
        return chances, eventos

    def test_campo_nunca_mostra_nada_depois_do_minuto_M(self):
        for semente in (3, 4, 5):
            _G, r = self.jogar(True, semente, self.pares[semente % len(self.pares)])
            chances, eventos = self.campo(r)
            anterior = [0, 0]
            for M in range(0, 93):
                c = dto.campo_no_minuto(chances, eventos, M)
                self.assertEqual(c["minuto"], M)
                if c["bola"]:
                    # a bola so vai ao gol no minuto de uma chance real, e do lado de quem atacou
                    self.assertTrue(any(x["minuto"] == M and x["lado"] == c["bola"]["lado"]
                                        and x["desfecho"] == c["bola"]["desfecho"] for x in chances))
                else:
                    self.assertFalse(any(x["minuto"] == M for x in chances), "chance do minuto sem bola")
                self.assertTrue(all(M - dto.JANELA_ICONE < e["minuto"] <= M for e in c["icones"]))
                self.assertTrue(all(e["tipo"] in ("amarelo", "vermelho", "lesao", "troca") for e in c["icones"]))
                for lado in (0, 1):
                    esperado = sum(1 for x in chances if M - dto.JANELA_PRESSAO < x["minuto"] <= M and x["lado"] == lado)
                    self.assertEqual(c["pressao"][lado], esperado)
                self.assertEqual(c["truncado"], c["pressao"] == [0, 0])
                # aceite 4: so o gol mexe no placar; defesa, escanteio e fora nao
                novo = c["placar"]
                gols_no_minuto = [sum(1 for x in chances if x["minuto"] == M and x["desfecho"] == "gol" and x["lado"] == lado)
                                  for lado in (0, 1)]
                self.assertEqual([novo[0] - anterior[0], novo[1] - anterior[1]], gols_no_minuto)
                anterior = list(novo)
            self.assertEqual(anterior, [r["gc"], r["gf"]], "o placar da 2D no fim (minuto 92) nao e o do jogo")
            # com M = 0 nada aparece
            zero = dto.campo_no_minuto(chances, eventos, 0)
            self.assertEqual((zero["bola"], zero["pressao"], zero["icones"], zero["placar"]), (None, [0, 0], [], [0, 0]))

    def test_bola_no_minuto_com_duas_chances_mostra_a_mais_importante(self):
        # gol do mandante e chute fora do visitante no mesmo minuto: o placar sobe e a bola tem que mostrar o gol
        # (a lista do motor anota as do mandante primeiro: a ultima seria sempre a do visitante)
        chances = [{"minuto": 30, "lado": 0, "desfecho": "gol"}, {"minuto": 30, "lado": 1, "desfecho": "fora"}]
        c = dto.campo_no_minuto(chances, [], 30)
        self.assertEqual(c["placar"], [1, 0])
        self.assertEqual(c["bola"], {"lado": 0, "desfecho": "gol"})
        # e a ordem das chances na lista nao decide
        c = dto.campo_no_minuto(list(reversed(chances)), [], 30)
        self.assertEqual(c["bola"], {"lado": 0, "desfecho": "gol"})
        # sem gol: defesa > escanteio > fora; empate de prioridade fica com a ultima
        so = [{"minuto": 5, "lado": 0, "desfecho": "escanteio"}, {"minuto": 5, "lado": 1, "desfecho": "defesa"}]
        self.assertEqual(dto.campo_no_minuto(so, [], 5)["bola"], {"lado": 1, "desfecho": "defesa"})
        igual = [{"minuto": 7, "lado": 0, "desfecho": "fora"}, {"minuto": 7, "lado": 1, "desfecho": "fora"}]
        self.assertEqual(dto.campo_no_minuto(igual, [], 7)["bola"], {"lado": 1, "desfecho": "fora"})

    def test_em_todo_gol_do_jogo_a_bola_mostra_o_gol_no_minuto_dele(self):
        for semente in (3, 4, 5, 6):
            _G, r = self.jogar(True, semente, self.pares[semente % len(self.pares)])
            chances, eventos = self.campo(r)
            for x in chances:
                if x["desfecho"] == "gol":
                    bola = dto.campo_no_minuto(chances, eventos, x["minuto"])["bola"]
                    self.assertEqual(bola["desfecho"], "gol", "gol sem lance no minuto dele")

    def test_campo_sem_chance_e_jogo_truncado(self):
        c = dto.campo_no_minuto([], [], 30)
        self.assertEqual((c["bola"], c["pressao"], c["truncado"], c["placar"]), (None, [0, 0], True, [0, 0]))

    def test_campo_ignora_chances_do_futuro_mesmo_fora_de_ordem(self):
        chances = [{"minuto": 80, "lado": 1, "desfecho": "gol"}, {"minuto": 10, "lado": 0, "desfecho": "defesa"}]
        c = dto.campo_no_minuto(chances, [], 20)
        self.assertEqual((c["placar"], c["pressao"]), ([0, 0], [1, 0]))
        self.assertIsNone(c["bola"])


if __name__ == "__main__":
    unittest.main()
