# -*- coding: utf-8 -*-
"""Numeros que chegam do cliente: preco, mensalidade, salario, lugares...

Quem digita 50,9 num campo de preco nao pode ter o valor cortado para 50 em
silencio. A regra do projeto: arredonda (meio para cima, 50,5 vira 51: o
round() do Python faz meio para par, 50,5 viraria 50) e AVISA na resposta.
NaN, Infinity e texto que nao e numero continuam recusados.
"""

import math
from decimal import Decimal, ROUND_HALF_UP


def arredondar(valor):
    """(inteiro, arredondou): o numero inteiro mais perto, meio para cima.

    Aceita int, float e texto numerico ("51", "50.9"). Levanta ValueError,
    TypeError ou OverflowError para None, texto, NaN e Infinity (o chamador
    transforma em erro de uso ou cai no padrao)."""
    if isinstance(valor, int):
        return valor, False
    n = float(valor)
    if not math.isfinite(n):
        raise ValueError("numero nao finito")
    if n == int(n):
        return int(n), False
    return int(Decimal(repr(n)).quantize(Decimal(1), rounding=ROUND_HALF_UP)), True
