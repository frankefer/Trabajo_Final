"""Contraste con las librerías de referencia: itertools y sympy.

Estas librerías NO se usan en el núcleo; solo sirven para comprobar que el
núcleo produce exactamente los mismos objetos en el mismo orden.
"""

import itertools
import math

import pytest
from sympy.combinatorics import Permutation

from nucleo import combinaciones, permutaciones, repeticion, subconjuntos
from nucleo import conteo


@pytest.mark.parametrize("n", range(0, 8))
def test_permutaciones_igual_que_itertools(n):
    assert list(permutaciones.generar(range(n))) == list(itertools.permutations(range(n)))


@pytest.mark.parametrize("n,k", [(n, k) for n in range(0, 10) for k in range(0, n + 1)])
def test_combinaciones_igual_que_itertools(n, k):
    assert list(combinaciones.generar(range(n), k)) == list(itertools.combinations(range(n), k))


@pytest.mark.parametrize("n,k", [(n, k) for n in range(1, 6) for k in range(0, 5)])
def test_con_repeticion_igual_que_itertools(n, k):
    assert list(repeticion.generar_permutaciones(range(n), k)) == list(itertools.product(range(n), repeat=k))
    assert list(repeticion.generar_combinaciones(range(n), k)) == \
        list(itertools.combinations_with_replacement(range(n), k))


@pytest.mark.parametrize("n", range(0, 9))
def test_subconjuntos_cuentan_2_a_la_n(n):
    lista = list(subconjuntos.generar(range(n)))
    assert len(lista) == 2 ** n == len(set(lista))


@pytest.mark.parametrize("n", [1, 2, 5, 8, 12, 20])
def test_rank_unrank_igual_que_sympy(n):
    import random
    rng = random.Random(n)
    for _ in range(200):
        r = rng.randrange(math.factorial(n))
        p = permutaciones.unrank(r, range(n))
        assert list(p) == Permutation.unrank_lex(n, r).array_form
        assert permutaciones.rank(p) == Permutation(list(p)).rank()


@pytest.mark.parametrize("n", range(0, 40, 3))
def test_formulas_de_conteo_igual_que_math(n):
    assert conteo.factorial(n) == math.factorial(n)
    for k in range(-1, n + 2):
        assert conteo.combinaciones(n, k) == (math.comb(n, k) if 0 <= k else 0)
        assert conteo.variaciones(n, k) == (math.perm(n, k) if 0 <= k else 0)
