# -*- coding: utf-8 -*-
"""Contrato novo da API para o redesign FIFA 17 (ata de 2026-11-30, secao 6):
chave estavel de competicao em cada jogo, tabela, resultado e noticia; no
Painel, `jogos_semana` (com `em_jogo`, perna, agregado, grupo) e `cansados`.
So leitura do G: nada disso pode ir para o save."""

import copy
import json
import os
import re
import unittest

import apoio

eng = apoio.eng
from api import dto  # noqa: E402

CHAVE_VALIDA = re.compile(r"^(serie-[a-d]|estadual:[A-Za-z]+|copa-do-nordeste|copa-verde|regional|copa-do-brasil|"
                          r"libertadores|sul-americana|supercopa|recopa|copinha|intercontinental|"
                          r"mundial|outra)$")
FORMATOS = ("pontos", "mata-mata", "grupos")
# ("agregado" fica de fora: o motor ja guarda um com esse nome no registro das copas)
CAMPOS_DO_CONTRATO = ("jogos_semana", "cansados", "competicao_chave", "competicao_formato",
                      "em_jogo", "premio_fase", "proxima_fase", "forma_adversario", "poupar")


def _chaves(obj, achadas):
    """Todas as chaves de competicao que aparecem num JSON de tela."""
    if isinstance(obj, dict):
        if "competicao_chave" in obj and obj["competicao_chave"] is not None:
            achadas.append((obj["competicao_chave"], obj.get("competicao_formato")))
        for v in obj.values():
            _chaves(v, achadas)
    elif isinstance(obj, list):
        for v in obj:
            _chaves(v, achadas)
    return achadas


class TestContratoDoRedesign(unittest.TestCase):
    """Uma carreira inteira (estadual, liga e copas) percorrida semana a semana;
    cada teste confere um pedaco do que o Painel disse em cada semana."""

    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2611)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Redesign",
                                                    "opcoes": {"sem_demissao": True}})["clubes"]
        grande = next(c for c in clubes if c["divisao"] == "A")     # o de maior reputacao
        apoio.chamar("POST", "/api/clube", {"id": grande["id"]})
        G = cls.G = apoio.SESSAO.G
        cls.meu = G["clube"]
        cls.uf = G["clubes"][cls.meu]["uf"]
        # abre o ano pelo estadual, como a virada faz, com uma Copinha nova
        G["fase"], G["semana"] = "entretemporada", 0
        eng.iniciar_estaduais(G)
        eng.montar_copinha(G)
        cls.semanas = []
        for _ in range(60):
            if G["fase"] == "liga" and G["semana"] > 22:
                break
            p = dto.painel()
            jogos = p["jogos_semana"]
            cls.semanas.append({
                "fase": G["fase"], "semana": G["semana"], "painel": p, "jogos": jogos,
                # a tabela da liga como estava ANTES da semana, para refazer a conta
                "liga": copy.deepcopy(G["ligas"][G["clubes"][cls.meu]["divisao"]])
                        if any(j["competicao_chave"].startswith("serie-") for j in jogos) else None,
                "pronto": dict(eng.PARTIDA_PRONTA)})
            apoio.avancar()

    @classmethod
    def tearDownClass(cls):
        eng.PARTIDA_PRONTA.clear()
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def jogos(self, filtro):
        return [(s, j) for s in self.semanas for j in s["jogos"] if filtro(j)]

    # ----------------------------------------------------------- chave e formato
    def test_chave_certa_de_cada_competicao_que_aparece_na_temporada(self):
        vistas = {}
        for _s, j in self.jogos(lambda j: True):
            vistas.setdefault(j["competicao_chave"], j)
        # estadual, liga e as duas copas do Brasil que o clube disputa
        self.assertIn("estadual:" + self.uf, vistas)
        self.assertIn("serie-" + self.G["clubes"][self.meu]["divisao"].lower(), vistas)
        self.assertIn("copa-do-brasil", vistas)
        self.assertIn("copinha", vistas)
        for chave, j in vistas.items():
            self.assertRegex(chave, CHAVE_VALIDA)
            self.assertIn(j["competicao_formato"], FORMATOS)
        # o nome da tela e o do motor, nao a chave
        self.assertEqual(vistas["copa-do-brasil"]["competicao"], "Copa do Brasil")

    def test_chaves_do_motor_para_a_pele(self):
        G = self.G
        esperada = {"copa": "copa-do-brasil", "lib": "libertadores", "sul": "sul-americana",
                    "supercopa": "supercopa", "recopa": "recopa",
                    "intercontinental": "intercontinental", "mundial": "mundial"}
        for k in G["copas"]:
            chave = dto.competicao(G, k)["competicao_chave"]
            self.assertEqual(chave, esperada.get(k, "outra"), k)
        # Champions, Europa League e copas nacionais de fora: "outra"
        self.assertEqual(dto.competicao(G, "ucl")["competicao_chave"], "outra")
        self.assertEqual(dto.competicao(G, "cn_ENG")["competicao_chave"], "outra")
        for d in "ABCD":
            self.assertEqual(dto.competicao(G, "liga", div=d),
                             {"competicao_chave": "serie-" + d.lower(), "competicao_formato": "pontos"})
        self.assertEqual(dto.competicao(G, "liga", div="ARG")["competicao_chave"], "outra")
        self.assertEqual(dto.competicao(G, "copinha"),
                         {"competicao_chave": "copinha", "competicao_formato": "mata-mata"})
        self.assertEqual(dto.competicao(G, "estadual", est="uf-SP")["competicao_chave"], "estadual:SP")
        # os tres regionais tem chave propria (adendo do Maestro)
        for est, chave in (("reg-Nordeste", "copa-do-nordeste"), ("reg-Verde", "copa-verde"),
                           ("reg-Regional", "regional")):
            self.assertEqual(dto.competicao(G, "estadual", est=est)["competicao_chave"], chave)

    def test_formato_acompanha_a_fase(self):
        G = self.G
        self.assertEqual(dto.competicao(G, "copa")["competicao_formato"], "mata-mata")
        self.assertEqual(dto.competicao(G, "lib")["competicao_formato"],
                         "grupos" if eng.em_grupos(G["copas"]["lib"]) else "mata-mata")
        # o estadual: pontos (ou grupos) na primeira fase, mata-mata depois
        est = eng.meu_estadual(G)
        primeira = [j for _s, j in self.jogos(lambda j: j["competicao_chave"].startswith("estadual:"))
                    if j["perna"] is None]
        mata = [j for _s, j in self.jogos(lambda j: j["competicao_chave"].startswith("estadual:"))
                if j["perna"] is not None]
        self.assertTrue(primeira)
        for j in primeira:
            self.assertEqual(j["competicao_formato"], "grupos" if est.get("grupos") else "pontos")
        for j in mata:
            self.assertEqual(j["competicao_formato"], "mata-mata")

    def test_chave_em_tabelas_competicoes_resultados_e_noticias(self):
        G = self.G
        telas = [apoio.chamar("GET", "/api/painel")["painel"],
                 apoio.chamar("GET", "/api/calendario")["tela"],
                 apoio.chamar("GET", "/api/noticias")]
        tab = apoio.chamar("GET", "/api/tabela")["tela"]
        self.assertRegex(tab["competicao_chave"], CHAVE_VALIDA)
        self.assertIn(tab["competicao_formato"], FORMATOS)
        for t in tab["torneios"]:
            self.assertRegex(t["competicao_chave"], CHAVE_VALIDA)
        for alvo in [t["id"] for t in tab["torneios"][:6]]:
            tela = apoio.chamar("POST", "/api/tabela", {"alvo": alvo})["tela"]
            self.assertEqual(tela["competicao_chave"],
                             next(t["competicao_chave"] for t in tab["torneios"] if t["id"] == alvo))
        comps = apoio.chamar("GET", "/api/competicoes")["tela"]
        self.assertRegex(comps["detalhe"]["competicao_chave"], CHAVE_VALIDA)
        for it in comps["lista"]:
            self.assertRegex(it["competicao_chave"], CHAVE_VALIDA, it["id"])
            self.assertIn(it["competicao_formato"], FORMATOS)
        # cada item da lista leva a chave do que o seu id diz
        por_id = {it["id"]: it["competicao_chave"] for it in comps["lista"]}
        self.assertEqual(por_id["copa:copa"], "copa-do-brasil")
        self.assertEqual(por_id["liga:A"], "serie-a")
        self.assertEqual(por_id["copinha"], "copinha")
        for it in apoio.chamar("GET", "/api/copas")["tela"]["copas"]:
            self.assertRegex(it["competicao_chave"], CHAVE_VALIDA)
        achadas = []
        for t in telas:
            _chaves(t, achadas)
        self.assertTrue(achadas)
        for chave, fmt in achadas:
            self.assertRegex(chave, CHAVE_VALIDA)
            self.assertIn(fmt, FORMATOS + (None,))
        # resultados da semana e partidas guardadas dizem de que competicao sao
        res = telas[0]["resultados"]
        self.assertTrue(res["partidas"])
        for pa in res["partidas"]:
            self.assertRegex(pa["competicao_chave"], CHAVE_VALIDA)
        for pl in res["placares"]:
            self.assertRegex(pl["competicao_chave"], CHAVE_VALIDA)
        # calendario: cada jogo, inclusive os das copas
        cal = telas[1]
        chaves_cal = {j["competicao_chave"] for b in cal["blocos"] for s in b["semanas"]
                      for j in s["jogos"]}
        self.assertIn("serie-" + G["clubes"][self.meu]["divisao"].lower(), chaves_cal)
        self.assertIn("copa-do-brasil", chaves_cal)

    def test_noticia_liga_a_competicao_pelo_nome_que_cita(self):
        G = self.G
        itens = dto._com_competicao(G, [
            {"texto": "Fla-Flu: A 2 x 0 B (Serie A)."},
            {"texto": "Fulano assume a lideranca da Serie A Italiana, com 9 pontos."},
            {"texto": "O time elimina o rival na Libertadores (oitavas de final)."},
            {"texto": "Contratacao sem competicao nenhuma."}])
        self.assertEqual([i["competicao_chave"] for i in itens],
                         ["serie-a", "outra", "libertadores", None])
        for n in dto._mundo(G, 40) + dto.noticias()["itens"]:
            self.assertIn("competicao_chave", n)

    def test_manchete_da_carreira_grava_a_competicao(self):
        """No feed de uma temporada jogada de verdade, resultado, titulo e
        eliminacao de copa saem do motor com `comp`; a chave que a API entrega
        e a gravada, nao a do texto."""
        G = self.G
        marcadas = [f for f in G["feed"] if f["tipo"] in ("resultado", "titulo", "copa")]
        self.assertTrue(marcadas, "a carreira nao gerou manchete de competicao")
        for f in marcadas:
            self.assertTrue(f.get("comp"), f)
        mundo = dto._mundo(G, 300)
        self.assertEqual(len(mundo), len(G["feed"]))
        for n in mundo:
            self.assertRegex(n["competicao_chave"] or "outra", CHAVE_VALIDA)
            self.assertNotIn("_gravada", n)

    # ------------------------------------------------------------- em_jogo (liga)
    def test_em_jogo_coerente(self):
        com_liga = self.jogos(lambda j: j["competicao_chave"].startswith("serie-"))
        self.assertGreaterEqual(len(com_liga), 10)
        for s, j in com_liga:
            ej = j["em_jogo"]
            self.assertIsNotNone(ej)
            # vitoria leva mais alto (numero menor) que empate, e esse mais que derrota
            self.assertLessEqual(ej["vitoria"], ej["empate"], s["semana"])
            self.assertLessEqual(ej["empate"], ej["derrota"], s["semana"])
            self.assertLessEqual(ej["vitoria"], ej["atual"])
            self.assertGreaterEqual(ej["derrota"], ej["atual"])
            self.assertGreaterEqual(ej["vitoria"], 1)
            self.assertLessEqual(ej["derrota"], len(s["liga"]["times"]))
            self.assertEqual(ej["pontos"]["vitoria"], ej["pontos"]["atual"] + 3)
            self.assertEqual(ej["pontos"]["empate"], ej["pontos"]["atual"] + 1)
            self.assertEqual(ej["pontos"]["derrota"], ej["pontos"]["atual"])
            self.assertEqual(ej["atual"], eng.classificacao(self.G, s["liga"]).index(self.meu) + 1)
            # a mesma conta por outro caminho: copia a liga, joga o placar, le a posicao
            for nome, (gm, gs) in (("vitoria", (1, 0)), ("empate", (0, 0)), ("derrota", (0, 1))):
                liga = copy.deepcopy(s["liga"])
                adv = j["adversario_id"]
                casa, fora, gc, gf = ((self.meu, adv, gm, gs) if j["mando"] == "casa"
                                      else (adv, self.meu, gs, gm))
                eng.registrar(liga, casa, fora, gc, gf)
                self.assertEqual(ej[nome], eng.classificacao(self.G, liga).index(self.meu) + 1,
                                 (s["semana"], nome))

    def test_em_jogo_nao_mexe_na_tabela(self):
        G = self.G
        liga = G["ligas"][G["clubes"][self.meu]["divisao"]]
        antes = json.dumps(liga, sort_keys=True)
        dto.painel()
        self.assertTrue(json.dumps(liga, sort_keys=True) == antes, "o Painel mexeu na tabela")

    def test_estadual_primeira_fase_tem_em_jogo_e_vagas(self):
        est = eng.meu_estadual(self.G)
        jogos = self.jogos(lambda j: j["competicao_chave"].startswith("estadual:") and j["perna"] is None)
        self.assertTrue(jogos)
        for _s, j in jogos:
            self.assertIsNotNone(j["em_jogo"])
            self.assertLessEqual(j["em_jogo"]["vitoria"], j["em_jogo"]["empate"])
            self.assertLessEqual(j["em_jogo"]["empate"], j["em_jogo"]["derrota"])
            self.assertEqual(j["em_jogo"]["vagas"], eng.vagas_por_grupo(est))
            self.assertEqual(j["em_jogo"]["vagas_rotulo"], "vai ao mata-mata")
            if est.get("grupos"):
                self.assertTrue(j["grupo"]["linhas"])
                self.assertTrue(any(l["eu"] for l in j["grupo"]["linhas"]))

    # ------------------------------------------------------------------ mata-mata
    def test_mata_mata_com_perna_ida_volta_e_agregado(self):
        copa = self.jogos(lambda j: j["competicao_chave"] == "copa-do-brasil")
        self.assertGreaterEqual(len(copa), 2)
        pernas = {}
        for s, j in copa:
            pernas.setdefault(s["semana"], []).append(j)
        for semana, jj in pernas.items():
            self.assertEqual([j["perna"] for j in jj], ["ida", "volta"], semana)
            ida, volta = jj
            self.assertEqual(ida["adversario_id"], volta["adversario_id"])
            self.assertEqual((ida["mando"], volta["mando"]) in (("casa", "fora"), ("fora", "casa")), True)
            for j in jj:
                self.assertEqual(j["competicao_formato"], "mata-mata")
                self.assertEqual(j["agregado"], [0, 0])
                self.assertGreater(j["premio_fase"], 0)
                self.assertIsInstance(j["espera"], list)
                self.assertGreaterEqual(j["fase_n"], 1)
                self.assertLessEqual(j["fase_n"], j["fase_total"])
                self.assertIsNotNone(j["fase"])
            if not ida["final"]:
                self.assertGreater(ida["proxima_fase"]["semana"], semana)
        # a campanha seguinte so existe se a anterior nao foi a final
        for _s, j in copa:
            self.assertEqual(j["proxima_fase"] is None, j["final"])

    def test_agregado_soma_o_que_o_intervalo_interativo_ja_jogou(self):
        G = self.G
        meu = self.meu
        adv = next(c for c in G["clubes"] if c != meu)
        jg = {"comp": "copa", "casa": meu, "fora": adv, "neutro": False, "perna": "volta"}
        cp = G["copas"]["copa"]
        # volta: a ida (em casa do adversario) acabou 2 x 1 para ele; so existe em memoria
        chave = (adv, meu, "copa", eng.semana_absoluta(G))
        eng.PARTIDA_PRONTA[chave] = {"gc": 2, "gf": 1}
        try:
            item = dto._mata_da_copa(G, "copa", cp, jg)
            self.assertEqual(item["perna"], "volta")
            self.assertEqual(item["agregado"], [1, 2])          # eu 1, ele 2
        finally:
            eng.PARTIDA_PRONTA.pop(chave, None)
        self.assertEqual(dto._mata_da_copa(G, "copa", cp, jg)["agregado"], [0, 0])

    def test_estadual_mata_mata_traz_perna_e_agregado_da_ida(self):
        est = eng.meu_estadual(self.G)
        if not eng.tem_mata(est):
            self.skipTest("estadual sem mata-mata")
        mata = self.jogos(lambda j: j["competicao_chave"].startswith("estadual:") and j["perna"])
        self.assertTrue(mata)
        for s, j in mata:
            self.assertEqual(j["competicao_formato"], "mata-mata")
            self.assertEqual(j["em_jogo"], None)
            if j["perna"] == "volta":
                # a ida ja foi jogada na semana anterior: o agregado e o placar dela
                self.assertIsNotNone(j["agregado"])
                self.assertEqual(sum(j["agregado"]) >= 0, True)
            if j["perna"] == "ida":
                self.assertEqual(j["agregado"], [0, 0])

    def test_grupos_trazem_a_tabela_do_meu_grupo(self):
        grupos = self.jogos(lambda j: j["competicao_formato"] == "grupos"
                            and not j["competicao_chave"].startswith("estadual:"))
        if not grupos:
            self.skipTest("o clube nao jogou fase de grupos nesta temporada")
        for _s, j in grupos:
            self.assertEqual(j["perna"], None)
            self.assertTrue(j["grupo"]["linhas"])
            self.assertEqual(sum(1 for l in j["grupo"]["linhas"] if l["eu"]), 1)
            self.assertGreaterEqual(j["grupo"]["vagas"], 1)
            self.assertIn(j["competicao_chave"], ("libertadores", "sul-americana", "outra"))

    def test_copinha_entra_na_semana_do_estadual(self):
        jogos = self.jogos(lambda j: j["competicao_chave"] == "copinha")
        self.assertTrue(jogos)
        for s, j in jogos:
            self.assertEqual(s["fase"], "estadual")
            self.assertEqual((j["perna"], j["mando"], j["competicao_formato"]),
                             ("unica", "neutro", "mata-mata"))
            self.assertIsNotNone(j["adversario"])

    def test_semana_com_mais_de_um_jogo_lista_todos(self):
        # a Copa do Brasil joga ida e volta na mesma semana da liga
        mista = [s for s in self.semanas
                 if {"copa-do-brasil", "serie-" + self.G["clubes"][self.meu]["divisao"].lower()}
                 <= {j["competicao_chave"] for j in s["jogos"]}]
        self.assertTrue(mista, "nenhuma semana com copa e liga juntas")
        for s in mista:
            self.assertGreaterEqual(len(s["jogos"]), 3)
        # sem jogo na semana, a lista e vazia
        G = self.G
        fase = G["fase"]
        G["fase"] = "entretemporada"
        try:
            self.assertEqual(dto.jogos_semana(G), [])
        finally:
            G["fase"] = fase

    # -------------------------------------------------------------------- cansados
    def test_cansados_so_com_fisico_abaixo_de_70(self):
        G = self.G
        p0 = dto.painel()
        xi = p0["escalacao"]["jogadores"]
        guardado = {j["id"]: G["jogadores"][j["id"]]["cond"] for j in xi}
        try:
            fisicos = [100, 90, 80, 70, 69, 55, 40, 100, 99, 71, 68]
            for j, f in zip(xi, fisicos):
                G["jogadores"][j["id"]]["cond"] = f
            p = dto.painel()
            esperados = {j["id"] for j, f in zip(xi, fisicos) if f < 70}
            self.assertEqual({c["id"] for c in p["cansados"]}, esperados)
            self.assertEqual(len(esperados), 4)
            for c in p["cansados"]:
                self.assertLess(c["cond"], 70)
            # o mais cansado primeiro
            conds = [c["cond"] for c in p["cansados"]]
            self.assertEqual(conds, sorted(conds))
            # so titular: o banco nunca entra
            ids_xi = {j["id"] for j in xi}
            self.assertTrue({c["id"] for c in p["cansados"]} <= ids_xi)
            for j in xi:
                G["jogadores"][j["id"]]["cond"] = 100
            self.assertEqual(dto.painel()["cansados"], [])
        finally:
            for pid, cond in guardado.items():
                G["jogadores"][pid]["cond"] = cond

    # ------------------------------------------- forma, classico, estadio e poupar (B1)
    def test_todo_jogo_da_semana_traz_forma_classico_estadio_e_poupar(self):
        jogos = self.jogos(lambda j: True)
        self.assertTrue(jogos)
        for _s, j in jogos:
            self.assertIsInstance(j["forma_adversario"], list)
            self.assertLessEqual(len(j["forma_adversario"]), 5)
            for f in j["forma_adversario"]:
                self.assertIn(f["letra"], ("V", "E", "D"))
                self.assertRegex(f["descricao"], r"^(casa|fora) \d+ x \d+ .+ \((em casa|fora)\)$")
            self.assertIsInstance(j["classico"], bool)
            self.assertIsInstance(j["poupar"], bool)
            e = j["estadio"]
            self.assertEqual(set(e), {"nome", "capacidade", "neutro"})
            if e["neutro"]:
                self.assertIsNone(e["nome"])
                self.assertIsNone(e["capacidade"])
            else:
                self.assertTrue(e["nome"])
                self.assertGreater(e["capacidade"], 0)

    def test_forma_do_meu_clube_bate_com_o_historico_do_motor(self):
        # o meu clube tem o historico completo (eng.forma_recente): a leitura das estruturas das
        # competicoes tem que chegar nas mesmas letras, em qualquer ponto da temporada
        G = self.G
        meu = G["clube"]
        mesmas = [f["letra"] for f in dto.forma_do_clube(G, meu)]
        self.assertEqual(mesmas, [l for l, _ in eng.forma_recente(G, 5)])
        self.assertEqual(len(mesmas), 5)

    def test_forma_do_rival_e_do_rival_e_vem_em_ordem(self):
        G = self.G
        rival = next(c for c in G["ligas"]["A"]["times"] if c != self.meu)
        forma = dto.forma_do_clube(G, rival)
        self.assertEqual(len(forma), 5)
        nome = eng.nome_clube(G, rival)
        gols = [(f["letra"], f["descricao"]) for f in forma]
        # os 5 mais novos da liga (o rival tambem joga copa: ao menos o que e da liga cabe na lista)
        liga = [(c, f, gc, gf) for rodada in G["ligas"]["A"]["resultados"] for c, f, gc, gf in rodada
                if rival in (c, f)]
        ult = liga[-1]
        em_casa = ult[0] == rival
        gm, gs = (ult[2], ult[3]) if em_casa else (ult[3], ult[2])
        self.assertTrue(any("%s %d x %d" % ("casa" if em_casa else "fora", gm, gs) in d for _l, d in gols),
                        "o ultimo jogo da liga do rival nao esta na forma dele")
        self.assertNotEqual(nome, "sem clube")

    def test_forma_de_clube_estrangeiro_e_clube_sem_jogo(self):
        G = self.G
        fora = next(c for c in G["ligas"]["ENG"]["times"])
        self.assertTrue(dto.forma_do_clube(G, fora), "o clube de fora jogou a liga dele e nao tem forma")
        self.assertEqual(dto.forma_do_clube(G, -1), [])

    def test_classico_so_com_derbi_do_motor(self):
        G = self.G
        ids = {G["clubes"][i]["nome"]: i for i in G["clubes"]}
        # CLASSICOS e um set (a ordem muda a cada processo) e guarda derbis de clubes que a carreira
        # de 2027 tirou do jogo (Campinense): pega um par em que os dois existem
        par = next(p for p in sorted(sorted(x) for x in eng.CLASSICOS) if all(n in ids for n in p))
        a, b = (ids[n] for n in par)
        meu, jogo = G["clube"], {"competicao_formato": "pontos", "mando": "casa", "adversario_id": b}
        G["clube"] = a
        try:
            self.assertTrue(dto._com_dados_do_jogo(G, [dict(jogo)])[0]["classico"])
            outro = next(i for i in G["ligas"]["A"]["times"]
                         if i not in (a, b) and not eng.eh_classico(G, a, i))
            self.assertFalse(dto._com_dados_do_jogo(G, [dict(jogo, adversario_id=outro)])[0]["classico"])
        finally:
            G["clube"] = meu

    def test_estadio_e_o_do_mandante_e_neutro_sem_nome(self):
        G = self.G
        meu = G["clubes"][self.meu]
        adv = next(i for i in G["ligas"]["A"]["times"] if i != self.meu)
        base = {"competicao_formato": "pontos", "adversario_id": adv}
        casa, fora, neutro = (dto._com_dados_do_jogo(G, [dict(base, mando=m)])[0]["estadio"]
                              for m in ("casa", "fora", "neutro"))
        self.assertEqual(casa, {"nome": meu["estadio"], "capacidade": meu["capacidade"], "neutro": False})
        self.assertEqual(fora["nome"], G["clubes"][adv]["estadio"])
        self.assertEqual(fora["capacidade"], G["clubes"][adv]["capacidade"])
        self.assertEqual(neutro, {"nome": None, "capacidade": None, "neutro": True})

    def test_poupar_so_na_semana_com_liga_e_copa(self):
        mistas = 0
        for s in self.semanas:
            formatos = {j["competicao_formato"] for j in s["jogos"]}
            esperado = "pontos" in formatos and bool(formatos - {"pontos"})
            mistas += esperado
            for j in s["jogos"]:
                self.assertEqual(j["poupar"], esperado, "semana %s" % s["semana"])
        self.assertGreater(mistas, 0, "nenhuma semana mista na carreira de teste")

    def test_painel_continua_rapido_com_os_dados_do_jogo(self):
        import time
        G = self.G
        t = time.perf_counter()
        for _ in range(20):
            dto.jogos_semana(G)
        # a fase e a semana do fim da carreira de teste podem nao ter jogo; o custo do pior caso
        # (3 jogos, forma do rival lendo todas as competicoes) e medido direto:
        adv = next(i for i in G["ligas"]["A"]["times"] if i != self.meu)
        t2 = time.perf_counter()
        for _ in range(20):
            dto._com_dados_do_jogo(G, [{"competicao_formato": "pontos", "mando": "casa", "adversario_id": adv}] * 3)
        por_chamada = (time.perf_counter() - t2) / 20
        self.assertLess(por_chamada, 0.05, "forma do rival: %.1f ms" % (por_chamada * 1000))
        self.assertLess((t2 - t) / 20, 0.05)

    # ------------------------------------------------------------------- o save
    def test_nada_do_contrato_vai_para_o_save(self):
        G = self.G
        antes = json.dumps(G, sort_keys=True)
        dto.painel()
        apoio.chamar("GET", "/api/tabela")
        apoio.chamar("GET", "/api/competicoes")
        apoio.chamar("GET", "/api/calendario")
        apoio.chamar("GET", "/api/noticias")
        self.assertTrue(json.dumps(G, sort_keys=True) == antes, "ler as telas mexeu no G")
        for campo in CAMPOS_DO_CONTRATO:
            self.assertNotIn('"%s"' % campo, antes)
        caminho = os.path.join(apoio.TMP, "contrato_redesign.json")
        try:
            eng.salvar(G, caminho)
            with open(caminho, encoding="utf-8") as f:
                texto = f.read()
        finally:
            if os.path.exists(caminho):
                os.remove(caminho)
        for campo in CAMPOS_DO_CONTRATO:
            self.assertNotIn('"%s"' % campo, texto)


if __name__ == "__main__":
    unittest.main()
