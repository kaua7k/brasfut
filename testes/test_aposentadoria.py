# -*- coding: utf-8 -*-
"""Aposentadoria visivel (pedido do Kaua, 2026-12-03: "como eu vou saber se o
Neymar aposentou? ele so some").

- nos ultimos meses da liga (semana 30) sai o sorteio de quem pendura as
  chuteiras ao fim do ano, e os veteranos conhecidos ganham o anuncio;
- na virada, quem estava decidido se aposenta, os do meu clube sempre viram
  noticia e os conhecidos dos outros clubes tambem, com clube e carreira;
- a lista "Aposentados da temporada" chega as telas (Noticias e Resumo);
- a busca por nome acha quem ja parou, em vez de ele sumir.
"""

import os
import unittest

import apoio
from api import dto

eng = apoio.eng
SESSAO = apoio.SESSAO


class TestAposentadoria(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.hash_antes = apoio.hash_do_save_real()
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(2027)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Aposentadoria"})["clubes"]
        apoio.chamar("POST", "/api/clube", {"id": [c for c in clubes if c["divisao"] == "A"][0]["id"]})

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def setUp(self):
        self.G = SESSAO.G
        G = self.G
        G["feed"], G["noticias"], G["noticias_comp"] = [], [], []
        G["aposentados"] = []
        G.pop("aposent_decidido", None)
        for j in G["jogadores"].values():
            for k in ("pendura", "pendura_anunciada", "_visto", "premios"):
                j.pop(k, None)
            if j["idade"] >= 32:        # o mundo tem veteranos de verdade: o teste so quer os dele
                j["idade"] = 28
            j["pico"] = 0
        self.meu = G["clubes"][G["clube"]]
        self.outro = G["clubes"][next(c for c in G["clubes"] if c != G["clube"]
                                       and G["clubes"][c]["divisao"] == "A")]

    def veterano(self, clube, idade=40, ovr=80, pico=80, nome=None):
        """Um jogador do clube, forcado a ser veterano de fim de carreira."""
        j = next(G_j for G_j in (self.G["jogadores"][p] for p in clube["elenco"])
                 if not eng.da_base(G_j) and "pendura" not in G_j and G_j["idade"] < 40
                 and not G_j.get("_visto"))
        j["_visto"] = True
        j.update(idade=idade, ovr=ovr, pico=pico, car_j=214, car_g=98)
        if nome:
            j["nome"] = nome
        return j

    def anuncios(self):
        return [f for f in self.G["feed"] if f["tipo"] == "aposentadoria"]

    # ------------------------------------------------------------ (a) anuncio
    def test_anuncio_dos_conhecidos_e_dos_do_meu_clube(self):
        famoso = self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Famoso")
        anonimo = self.veterano(self.outro, idade=40, ovr=40, pico=45, nome="Zé Ninguém")
        meu = self.veterano(self.meu, idade=40, ovr=45, pico=50, nome="Meu Veterano")
        eng.anunciar_aposentadorias(self.G)
        textos = " | ".join(f["texto"] for f in self.anuncios())
        self.assertIn("Craque Famoso", textos)
        self.assertIn("vai pendurar as chuteiras ao fim da temporada", textos)
        self.assertIn("Meu Veterano", textos)           # do meu clube, sempre
        self.assertNotIn("Zé Ninguém", textos)          # decidido, mas sem anuncio
        self.assertEqual(anonimo["pendura"], self.G["temporada"])
        self.assertFalse(anonimo.get("pendura_anunciada"))
        self.assertTrue(famoso["pendura_anunciada"])
        self.assertTrue(any("Meu Veterano" in n for n in self.G["noticias"]))
        self.assertFalse(any("Craque Famoso" in n for n in self.G["noticias"]))
        self.assertTrue(meu["pendura_anunciada"])

    def test_anuncia_uma_vez_por_temporada(self):
        self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Unico")
        eng.anunciar_aposentadorias(self.G)
        n = len(self.anuncios())
        self.assertGreater(n, 0)
        eng.anunciar_aposentadorias(self.G)
        self.assertEqual(len(self.anuncios()), n)

    def test_novo_jogador_novato_nao_e_marcado(self):
        novato = self.veterano(self.outro, idade=24, ovr=70, pico=70, nome="Garoto")
        eng.anunciar_aposentadorias(self.G)
        self.assertNotIn("pendura", novato)

    def test_a_semana_30_dispara_o_anuncio(self):
        chamadas = []
        original = eng.anunciar_aposentadorias
        eng.anunciar_aposentadorias = lambda G: chamadas.append(G["semana"]) or []
        G = self.G
        fase, semana = G["fase"], G["semana"]
        try:
            G["fase"], G["semana"] = "liga", eng.SEMANA_ANUNCIO_APOSENT
            eng.avancar_semana(G)
        finally:
            eng.anunciar_aposentadorias = original
            G["fase"], G["semana"] = fase, semana
        self.assertEqual(chamadas, [eng.SEMANA_ANUNCIO_APOSENT])

    # ------------------------------------------------------------- (b) virada
    def test_virada_cumpre_o_decidido_e_deixa_registro(self):
        G = self.G
        famoso = self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Famoso")
        meu = self.veterano(self.meu, idade=40, ovr=45, pico=50, nome="Meu Veterano")
        meu["premios"] = [{"nome": "Melhor jogador", "temporada": G["temporada"]}]
        poupado = self.veterano(self.outro, idade=34, ovr=90, pico=90, nome="Poupado")
        eng.anunciar_aposentadorias(G)
        poupado.pop("pendura", None)                    # sorteado para continuar
        poupado.pop("pendura_anunciada", None)
        G["feed"], G["noticias"] = [], []
        ano = G["temporada"]
        clube_famoso = self.outro["nome"]
        eng.evoluir_jogadores(G)
        self.assertNotIn(famoso["id"], G["jogadores"])
        self.assertNotIn(meu["id"], G["jogadores"])
        self.assertIn(poupado["id"], G["jogadores"])
        regs = {r["nome"]: r for r in G["aposentados"]}
        self.assertEqual(set(regs), {"Craque Famoso", "Meu Veterano"})
        r = regs["Craque Famoso"]
        self.assertEqual((r["clube"], r["t"], r["pico"], r["jogos"], r["gols"], r["meu"]),
                         (clube_famoso, ano, 84, 214, 98, False))
        self.assertTrue(regs["Meu Veterano"]["meu"])
        self.assertTrue(regs["Meu Veterano"]["premios"])
        texto = " | ".join(f["texto"] for f in self.anuncios())
        self.assertIn("Craque Famoso", texto)
        self.assertIn("pendurou as chuteiras", texto)
        self.assertIn(clube_famoso, texto)
        self.assertIn("214 jogos", texto)
        self.assertTrue(any("Meu Veterano" in n and "pendurou" in n for n in G["noticias"]))

    def test_sem_decisao_previa_o_sorteio_sai_na_virada(self):
        G = self.G
        velho = self.veterano(self.outro, idade=39, ovr=78, pico=84, nome="Velhinho")   # 40 na virada
        eng.evoluir_jogadores(G)
        self.assertNotIn(velho["id"], G["jogadores"])
        self.assertEqual([r["nome"] for r in G["aposentados"]], ["Velhinho"])

    def test_anonimo_some_sem_registro(self):
        G = self.G
        anonimo = self.veterano(self.outro, idade=40, ovr=40, pico=45, nome="Zé Ninguém")
        eng.anunciar_aposentadorias(G)
        eng.evoluir_jogadores(G)
        self.assertNotIn(anonimo["id"], G["jogadores"])
        self.assertEqual(G["aposentados"], [])

    def test_famosos_dos_outros_clubes_tem_teto_por_ano(self):
        G = self.G
        for i in range(eng.FAMOSOS_POR_ANO + 5):
            clube = self.outro if i % 2 else G["clubes"][next(c for c in G["clubes"]
                                                                if c not in (G["clube"], self.outro["id"])
                                                                and G["clubes"][c]["divisao"] == "A")]
            self.veterano(clube, idade=40, ovr=60, pico=70 + (i % 5), nome="Famoso %d" % i)
        eng.anunciar_aposentadorias(G)
        self.assertEqual(len(self.anuncios()), eng.FAMOSOS_POR_ANO)
        G["feed"] = []
        eng.evoluir_jogadores(G)
        self.assertEqual(len(G["aposentados"]), eng.FAMOSOS_POR_ANO)

    def test_no_teto_do_ano_o_do_brasil_vem_antes_do_europeu(self):
        G = self.G
        fora = next(c for c in G["clubes"].values() if c["divisao"] not in eng.DIVISOES_BR)
        for i in range(eng.FAMOSOS_POR_ANO):
            self.veterano(fora, idade=40, ovr=70, pico=79, nome="Europeu %d" % i)
        for i in range(3):
            self.veterano(self.outro, idade=40, ovr=60, pico=75, nome="Brasileiro %d" % i)
        eng.anunciar_aposentadorias(G)
        textos = " | ".join(f["texto"] for f in self.anuncios())
        for i in range(3):
            self.assertIn("Brasileiro %d" % i, textos)
        self.assertEqual(len(self.anuncios()), eng.FAMOSOS_POR_ANO)
        G["feed"] = []
        eng.evoluir_jogadores(G)
        nomes = [r["nome"] for r in G["aposentados"]]
        self.assertEqual(nomes[:3], ["Brasileiro 0", "Brasileiro 1", "Brasileiro 2"])
        self.assertEqual(len(nomes), eng.FAMOSOS_POR_ANO)

    def test_astro_de_auge_alto_fica_fora_do_teto(self):
        G = self.G
        fora = next(c for c in G["clubes"].values() if c["divisao"] not in eng.DIVISOES_BR)
        for i in range(eng.FAMOSOS_POR_ANO + 3):
            self.veterano(self.outro, idade=40, ovr=60, pico=75, nome="Brasileiro %d" % i)
        for i in range(3):
            self.veterano(fora, idade=40, ovr=80, pico=eng.PICO_ASTRO + i, nome="Astro %d" % i)
        eng.anunciar_aposentadorias(G)
        textos = " | ".join(f["texto"] for f in self.anuncios())
        for i in range(3):
            self.assertIn("Astro %d" % i, textos)
        self.assertEqual(len(self.anuncios()), eng.FAMOSOS_POR_ANO + 3)
        G["feed"] = []
        eng.evoluir_jogadores(G)
        nomes = [r["nome"] for r in G["aposentados"]]
        for i in range(3):
            self.assertIn("Astro %d" % i, nomes)
        self.assertEqual(len(nomes), eng.FAMOSOS_POR_ANO + 3)

    def test_registros_tem_limite_e_os_meus_ficam(self):
        G = self.G
        meu = {"nome": "Meu", "t": 2027, "meu": True, "pico": 70}
        G["aposentados"] = [meu] + [{"nome": "o%d" % i, "t": 2027, "meu": False, "pico": 70}
                                    for i in range(eng.LIMITE_APOSENTADOS)]
        eng._guardar_aposentado(G, {"nome": "novo", "t": 2028, "meu": False, "pico": 70})
        self.assertEqual(len(G["aposentados"]), eng.LIMITE_APOSENTADOS)
        self.assertIn(meu, G["aposentados"])
        self.assertEqual(G["aposentados"][-1]["nome"], "novo")

    # --------------------------------------------------- (c) lista nas telas
    def test_noticias_traz_anunciados_e_aposentados(self):
        G = self.G
        self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Famoso")
        eng.anunciar_aposentadorias(G)
        a = dto.noticias()["aposentadoria"]
        self.assertEqual([x["nome"] for x in a["anunciados"]], ["Craque Famoso"])
        self.assertIsNone(a["temporada"])
        eng.evoluir_jogadores(G)
        G["temporada"] += 1                             # a virada de verdade passa o ano
        try:
            a = dto.noticias()["aposentadoria"]
        finally:
            G["temporada"] -= 1
        self.assertEqual(a["anunciados"], [])
        self.assertEqual(a["temporada"], G["temporada"])
        linha = a["aposentados"][0]
        self.assertEqual((linha["nome"], linha["clube"], linha["jogos"], linha["gols"]),
                         ("Craque Famoso", self.outro["nome"], 214, 98))
        self.assertIn("pendurou as chuteiras", linha["texto"])

    def test_resumo_da_temporada_lista_os_aposentados(self):
        G = self.G
        self.veterano(self.meu, idade=40, ovr=45, pico=50, nome="Meu Veterano")
        self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Famoso")
        eng.anunciar_aposentadorias(G)
        r = eng.apurar_temporada(G)
        eng.evoluir_jogadores(G)
        r["aposentados_lista"] = [x for x in G["aposentados"] if x["t"] == r["temporada"]]
        secoes = {s["titulo"]: s["itens"] for s in dto.resumo(r)["secoes"]}
        meus = [i["texto"] for i in secoes["Despedidas no seu clube"]]
        self.assertEqual(len(meus), 1)
        self.assertIn("Meu Veterano", meus[0])
        titulos = [s["titulo"] for s in dto.resumo(r)["secoes"]]
        self.assertLess(titulos.index("Despedidas no seu clube"), titulos.index("Destaques do elenco"))
        itens = [i["texto"] for i in secoes["Aposentados da temporada"]]
        self.assertEqual(len(itens), 1)                  # os dos outros clubes
        self.assertIn("Craque Famoso", itens[0])
        self.assertTrue(any("Aposentado:" in l and "Craque Famoso" in l for l in eng.texto_resumo(G, r)))

    # ---------------------------------------------------------- (d) a busca
    def test_busca_acha_o_aposentado(self):
        G = self.G
        self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Nêymar Júnior")
        eng.anunciar_aposentadorias(G)
        eng.evoluir_jogadores(G)
        achados = dto.buscar_aposentados("neymar")
        self.assertEqual([a["nome"] for a in achados], ["Nêymar Júnior"])
        self.assertEqual(achados[0]["clube"], self.outro["nome"])
        self.assertEqual(dto.buscar_aposentados("n"), [])           # curto demais
        self.assertEqual(dto.buscar_aposentados("zzzz"), [])
        via_rota = apoio.chamar("POST", "/api/aposentados", {"q": "NEYMAR"})
        self.assertEqual([a["nome"] for a in via_rota["aposentados"]], ["Nêymar Júnior"])

    def test_mercado_e_ficha_marcam_quem_vai_parar(self):
        G = self.G
        j = self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque Famoso")
        eng.anunciar_aposentadorias(G)
        ficha = dto.ficha(j["id"])
        self.assertTrue(any("pendurar as chuteiras" in n for n in ficha["notas"]))
        from api import mercado
        linha = mercado._linha_busca(G, self.meu, j, "compra")
        self.assertTrue(linha["pendura"])

    # --------------------------------------- o jogador do MEU clube e avisado
    def _meus_tres(self):
        """Um veterano comum (contrato longo), um emprestado a outro clube (dono: eu) e um
        emprestado a mim (dono: outro): nenhum famoso, o aviso vale so por ser meu."""
        G = self.G
        comum = self.veterano(self.meu, idade=38, ovr=55, pico=60, nome="Veterano Comum")
        comum["contrato"] = 5
        cedido = self.veterano(self.meu, idade=39, ovr=50, pico=55, nome="Veterano Cedido")
        self.meu["elenco"].remove(cedido["id"])
        self.outro["elenco"].append(cedido["id"])
        cedido.update(clube=self.outro["id"], dono=self.meu["id"])
        # emprestado a mim: ja esta no meu elenco; so troca o dono (sai do mundo na virada)
        chegado = self.veterano(self.meu, idade=39, ovr=52, pico=57, nome="Veterano Chegado")
        chegado["dono"] = self.outro["id"]
        return comum, cedido, chegado

    def test_meu_veterano_e_avisado_na_central_e_no_elenco(self):
        G = self.G
        comum, cedido, chegado = self._meus_tres()
        eng.anunciar_aposentadorias(G)
        painel = dto.painel()
        faixa = painel["aposentadoria"]
        self.assertIsNotNone(faixa)
        self.assertEqual(sorted(j["nome"] for j in faixa["jogadores"]),
                         ["Veterano Cedido", "Veterano Chegado", "Veterano Comum"])
        self.assertIn("3 jogadores seus", faixa["texto"])
        onde = {j["nome"]: j["onde"] for j in faixa["jogadores"]}
        self.assertTrue(onde["Veterano Cedido"].startswith("emprestado a "))
        self.assertEqual(onde["Veterano Comum"], "")
        linhas = {l["nome"]: l for l in dto.elenco()["jogadores"]}
        self.assertTrue(linhas["Veterano Comum"]["pendura"])
        self.assertTrue(linhas["Veterano Chegado"]["pendura"])
        # a faixa fica a temporada inteira (nao some quando a noticia sai do feed)
        G["noticias"].clear()
        G["semana"] = 36
        self.assertIsNotNone(dto.painel()["aposentadoria"])
        # quem nao e meu nao entra na faixa
        outro = self.veterano(self.outro, idade=40, ovr=78, pico=84, nome="Craque De Fora")
        eng.anunciar_aposentadorias(G) if G.get("aposent_decidido") != G["temporada"] else None
        self.assertNotIn("Craque De Fora", [j["nome"] for j in dto.painel()["aposentadoria"]["jogadores"]])

    def test_depois_da_virada_a_central_avisa_quem_pendurou(self):
        G = self.G
        comum, cedido, chegado = self._meus_tres()
        eng.anunciar_aposentadorias(G)
        eng.evoluir_jogadores(G)
        self.assertIsNone(dto.painel()["aposentadoria"])           # o ano nao virou ainda
        G["temporada"] += 1
        fase = G["fase"]
        G["fase"] = "entretemporada"
        try:
            faixa = dto.painel()["aposentadoria"]
            self.assertEqual(faixa["tipo"], "pararam")
            self.assertEqual(sorted(j["nome"] for j in faixa["jogadores"]),
                             ["Veterano Cedido", "Veterano Chegado", "Veterano Comum"])
            G["fase"] = "liga"
            self.assertIsNone(dto.painel()["aposentadoria"])       # com a liga andando, some
        finally:
            G["temporada"] -= 1
            G["fase"] = fase

    def test_sem_aviso_a_faixa_nao_aparece(self):
        self.assertIsNone(dto.painel()["aposentadoria"])

    def test_na_virada_meu_veterano_sai_do_elenco_com_registro_e_noticia(self):
        G = self.G
        comum, cedido, chegado = self._meus_tres()
        eng.anunciar_aposentadorias(G)
        G["feed"], G["noticias"] = [], []
        # o emprestado a mim volta ao dono na virada, ANTES do sorteio: o aviso dado ainda vale
        self.meu["elenco"].remove(chegado["id"])
        self.outro["elenco"].append(chegado["id"])
        chegado.update(clube=self.outro["id"], dono=None)
        eng.evoluir_jogadores(G)
        for j in (comum, cedido, chegado):
            self.assertNotIn(j["id"], G["jogadores"])
            self.assertFalse(any(j["id"] in c["elenco"] for c in G["clubes"].values()))
        registros = {r["nome"]: r for r in G["aposentados"]}
        self.assertEqual(set(registros), {"Veterano Comum", "Veterano Cedido", "Veterano Chegado"})
        self.assertTrue(all(r["meu"] for r in registros.values()))
        # a noticia chega ao feed do mundo e as notas do MEU clube, sem abrir nada
        self.assertEqual(len(self.anuncios()), 3)
        for nome in registros:
            self.assertTrue(any(nome in n and "pendurou as chuteiras" in n for n in G["noticias"]), nome)
        self.assertIsNone(dto.painel()["aposentadoria"])
        lista = dto.aposentadoria(G)["aposentados"]
        self.assertEqual(sorted(a["nome"] for a in lista), sorted(registros))

    # ------------------------------------------------------------------ save
    def test_save_antigo_abre_sem_aposentados(self):
        G = self.G
        G.pop("aposentados", None)
        eng.migrar(G)
        self.assertEqual(G["aposentados"], [])


if __name__ == "__main__":
    unittest.main()
