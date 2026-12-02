# -*- coding: utf-8 -*-
"""Abre o motor no navegador (Pyodide): importa a api e aponta o save para a pasta persistente.

O build de celular manda, ao lado de cada .py, o .pyc pre-compilado pelo proprio Pyodide (mesma versao do
Python) em modo CHECKED_HASH: o Python confere o hash do fonte, entao um .pyc velho vira recompilacao e
nunca codigo errado. Importar sem compilar tira ~0,85 s de cada abertura (o brasfut.py tem 770 KB).

Um .pyc que o Python nao consiga ler (corrompido, cortado no download...) NAO pode impedir o jogo de abrir:
se o import falha, apaga os .pyc, esquece os modulos meio importados e abre so pelos .py.

Este arquivo (e api/__init__.py) vai SEM .pyc: ele precisa ler antes de qualquer .pyc.
"""

import importlib
import os
import shutil
import sys

PREFIXOS = ("brasfut", "dados_mundo", "dados_clubes", "api")


def _raiz():
    """A pasta que tem o brasfut.py (a pai de api/)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _esquecer_pyc():
    for pasta, nomes, _ in os.walk(_raiz()):
        if "__pycache__" in nomes:
            shutil.rmtree(os.path.join(pasta, "__pycache__"), ignore_errors=True)
    # o pacote tambem sai: `from . import x` reusaria o atributo do modulo meio importado
    for nome in list(sys.modules):
        if nome.split(".")[0] in PREFIXOS:
            del sys.modules[nome]
    importlib.invalidate_caches()


def abrir(pasta_save):
    """Importa a api (de .pyc se houver, senao dos .py) e aponta o save. Devolve api.navegador."""
    try:
        from api import navegador
    except Exception as e:  # .pyc ruim: EOFError, ValueError, ImportError... o .py cobre
        # o stderr do Pyodide vai para o console do navegador: a medicao de abertura denuncia o .pyc ruim
        print("BRASFUT: .pyc ruim (%s: %s); abrindo so pelos .py" % (type(e).__name__, e), file=sys.stderr)
        _esquecer_pyc()
        from api import navegador
    navegador.iniciar(pasta_save)
    return navegador
