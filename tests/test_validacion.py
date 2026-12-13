"""Casos de validación mínima del enunciado (rangos contados desde 0)."""

import pytest

from nucleo import combinaciones, permutaciones, repeticion, restricciones, subconjuntos, gray
from nucleo.conteo import factorial, combinaciones as C


def test_rango_de_CAB_es_4():
    assert permutaciones.rank("CAB") == 4
    assert permutaciones.unrank(4, "ABC") == tuple("CAB")


def test_rango_de_245_es_13():
    assert combinaciones.rank({2, 4, 5}, range(1, 7)) == 13
    assert combinaciones.unrank(13, range(1, 7), 3) == (2, 4, 5)


@pytest.mark.parametrize("n", range(0, 9))
def test_rank_unrank_permutaciones_n_hasta_8(n):
    elementos = list(range(n))
    for r in range(factorial(n)):
        assert permutaciones.rank(permutaciones.unrank(r, elementos)) == r


def test_rank_unrank_permutaciones_n_9():
    elementos = list(range(9))
    for r in range(factorial(9)):
        assert permutaciones.rank(permutaciones.unrank(r, elementos)) == r


def test_rank_unrank_permutaciones_n_10_completo():
    elementos = list(range(10))
    for r in range(factorial(10)):
        assert permutaciones.rank(permutaciones.unrank(r, elementos)) == r


@pytest.mark.parametrize("n", range(0, 11))
def test_rank_unrank_combinaciones_n_hasta_10(n):
    elementos = list(range(n))
    for k in range(n + 1):
        for r in range(C(n, k)):
            assert combinaciones.rank(combinaciones.unrank(r, elementos, k), elementos) == r


@pytest.mark.parametrize("n", range(0, 11))
def test_rank_unrank_subconjuntos_y_gray_n_hasta_10(n):
    elementos = list(range(n))
    for r in range(2 ** n):
        assert subconjuntos.rank(subconjuntos.unrank(r, elementos), elementos) == r
        assert gray.rank(gray.codigo(r)) == r


@pytest.mark.parametrize("n,k", [(n, k) for n in range(1, 6) for k in range(0, 5)])
def test_rank_unrank_con_repeticion(n, k):
    simbolos = list(range(n))
    for r in range(n ** k):
        palabra = repeticion.unrank_permutacion(r, simbolos, k)
        assert repeticion.rank_permutacion(palabra, simbolos) == r
    for r in range(C(n + k - 1, k)):
        multi = repeticion.unrank_combinacion(r, simbolos, k)
        assert repeticion.rank_combinacion(multi, simbolos) == r


def test_listas_ordenadas_coinciden_con_rangos():
    # el objeto de la posición r en la lista generada es exactamente unrank(r)
    assert list(permutaciones.generar("ABC")) == [permutaciones.unrank(r, "ABC") for r in range(6)]
    lista = list(combinaciones.generar(range(1, 7), 3))
    assert lista[13] == (2, 4, 5)
    assert len(lista) == 20


def test_sin_consecutivos_ejemplo_a_mano():
    # {1..5}, k = 2: {1,3} {1,4} {1,5} {2,4} {2,5} {3,5} → C(4, 2) = 6
    lista = list(restricciones.generar_sin_consecutivos(5, 2))
    assert lista == [(1, 3), (1, 4), (1, 5), (2, 4), (2, 5), (3, 5)]
    assert restricciones.total_sin_consecutivos(5, 2) == 6


def test_gray_reflejado_coincide_con_formula():
    for n in range(0, 7):
        assert gray.generar_reflejado(n) == [gray.a_cadena(g, n) for g in gray.generar(n)]


def test_rango_fuera_de_limites():
    with pytest.raises(ValueError):
        permutaciones.unrank(6, "ABC")
    with pytest.raises(ValueError):
        combinaciones.unrank(20, range(1, 7), 3)
    with pytest.raises(ValueError):
        combinaciones.rank({2, 9}, range(1, 7))
