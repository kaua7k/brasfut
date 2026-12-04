# -*- coding: utf-8 -*-
"""Texto corrido sem acento (api/exibicao.py + web/src): uma lista curta de palavras que nao pode chegar sem acento."""

import os
import re
import unittest

import apoio

eng = apoio.eng
from api import exibicao  # noqa: E402  (depois do apoio, que aponta o motor para a copia do save)


def setUpModule():
    exibicao.ATIVO = True


def tearDownModule():
    exibicao.ATIVO = False      # o apoio deixa desligado para os outros testes


def textos(obj):
    """Todo texto (valor) de um objeto JSON."""
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from textos(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from textos(v)


# palavras que nao podem aparecer sem acento em FRASE (id e palavra solta minuscula, como "estadio", sao outra coisa)
CURTA = ("patrocinio", "tres", "series", "mes", "nao", "voce", "ate", "ja", "ha", "sao", "tambem", "proximo", "ultimo",
         "preco", "salario", "titulo", "titulos", "emprestimo", "posicao", "historico", "vitoria", "numero", "tecnico",
         "minimo", "maximo", "opcao", "espaco", "formacao", "escalacao", "demissao", "lesao", "classico", "estadio")
PALAVRA_CURTA = re.compile(r"(?<![\w\-:/])(?:%s)(?![\w\-:/])" % "|".join(CURTA), re.IGNORECASE)


class TestFuncaoTexto(unittest.TestCase):
    def test_exemplos_do_pedido(self):
        T = exibicao.texto
        self.assertEqual(T("PATROCINIO A ESCOLHER: PATROCINIO MASTER"), "PATROCÍNIO A ESCOLHER: PATROCÍNIO MASTER")
        self.assertEqual(T("Tres propostas por espaco"), "Três propostas por espaço")
        self.assertEqual(T("as quatro series e os 0 estaduais do ano"), "as quatro séries e os 0 estaduais do ano")
        self.assertEqual(T("marque um jogador * nao quer vender"), "marque um jogador * não quer vender")
        self.assertEqual(T("por mes"), "por mês")

    def test_id_e_palavra_solta_minuscula_nao_mudam(self):
        for t in ("patrocinio", "noticias", "estadio", "serie-a", "mes", "nao", "uf:mes", "tela/estadio"):
            self.assertEqual(exibicao.texto(t), t, t)
        self.assertEqual(exibicao.texto("Patrocinio"), "Patrocínio")

    def test_esta_verbo_x_demonstrativo(self):
        T = exibicao.texto
        self.assertEqual(T("o jogo esta no ultimo ano"), "o jogo está no último ano")
        self.assertEqual(T("Esta semana nao vale"), "Esta semana não vale")
        self.assertEqual(T("esta mesa ja fechou"), "esta mesa já fechou")

    def test_idempotente(self):
        t = "Tres propostas: Sao Paulo ate o fim, nao ha vaga"
        self.assertEqual(exibicao.texto(exibicao.texto(t)), exibicao.texto(t))

    def test_so_minuscula_nao_vira_sigla_ou_nome(self):
        self.assertEqual(exibicao.texto("So Mateus"), "So Mateus")
        self.assertEqual(exibicao.texto("ele so quer ir"), "ele só quer ir")


class TestTelaTextoCorrido(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if os.path.exists(apoio.SAVE_TESTE):
            os.remove(apoio.SAVE_TESTE)
        eng.rng.seed(12)
        clubes = apoio.chamar("POST", "/api/novo", {"nome": "Teste Texto", "opcoes": {"sem_demissao": True}})["clubes"]
        sp = next(c for c in clubes if c["nome"] in ("Sao Paulo", "São Paulo"))
        apoio.chamar("POST", "/api/clube", {"id": sp["id"]})
        cls.hash_antes = apoio.hash_do_save_real()

    @classmethod
    def tearDownClass(cls):
        assert apoio.hash_do_save_real() == cls.hash_antes, "teste mexeu no save real"

    def test_nenhuma_resposta_tem_palavra_da_lista_curta_sem_acento_em_frase(self):
        rotas = ("/api/painel", "/api/estatisticas", "/api/ajuda", "/api/elenco", "/api/base", "/api/tabela",
                 "/api/copas", "/api/competicoes", "/api/financas", "/api/infra", "/api/clube/ficha", "/api/carreira",
                 "/api/noticias", "/api/calendario", "/api/escalacao", "/api/treino", "/api/estadio", "/api/mercado",
                 "/api/avanco/opcoes")
        achados = []
        for caminho in rotas:
            for t in textos(apoio.chamar("GET", caminho)):
                if " " in t.strip() and PALAVRA_CURTA.search(t):
                    achados.append((caminho, t[:100]))
        self.assertEqual(achados, [])

    def test_alerta_de_patrocinio_da_central(self):
        todos = list(textos(apoio.chamar("GET", "/api/painel")))
        self.assertFalse([t for t in todos if "Tres propostas" in t or "PATROCINIO A" in t.upper()], "sem acento")


class TestTextoDoFront(unittest.TestCase):
    """O texto fixo das telas (web/src) tambem nao pode ter a lista curta sem acento."""

    LIT = re.compile(r"""'[^'\\\n]*'|"[^"\\\n]*"|`[^`\\\n]*`""")
    JSX = re.compile(r"(</?[A-Za-z][^<>]*>)(?!\()([^<>\n]*)(?=<|$)")

    def test_literais_e_texto_jsx_sem_palavra_da_lista_curta(self):
        raiz = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "web", "src")
        achados = []
        for pasta, _, arquivos in os.walk(raiz):
            for nome in arquivos:
                if not nome.endswith((".ts", ".tsx")) or nome == "tipos.ts" or nome.startswith("vitrine"):
                    continue
                with open(os.path.join(pasta, nome), encoding="utf-8") as f:
                    linhas = f.read().splitlines()
                for n, linha in enumerate(linhas, 1):
                    if linha.strip().startswith(("//", "*", "/*", "import ")):
                        continue
                    trechos = [m.group(0)[1:-1] for m in self.LIT.finditer(linha)]
                    trechos += [m.group(2) for m in self.JSX.finditer(linha)]
                    for t in trechos:
                        t = re.sub(r"\$?\{[^{}]*\}", " ", t)          # so o texto fixo, nao a expressao
                        if " " in t.strip() and PALAVRA_CURTA.search(t) and "className" not in linha[:linha.find(t)][-12:]:
                            achados.append("%s:%d: %s" % (nome, n, t.strip()[:90]))
        self.assertEqual(achados, [], "texto sem acento no front:\n" + "\n".join(achados))


if __name__ == "__main__":
    unittest.main()
