"""Pruebas de propiedades con hypothesis: se generan casos al azar y se
comprueba que las propiedades matemáticas se cumplen en todos."""

from hypothesis import given, settings, strategies as st

from nucleo import combinaciones, gray, muestreo, permutaciones, repeticion, restricciones
from nucleo.conteo import combinaciones as C, factorial


@st.composite
def permutacion(draw, max_n=20):
    n = draw(st.integers(0, max_n))
    return draw(st.permutations(list(range(n))))


@given(permutacion())
def test_unrank_de_rank_devuelve_la_permutacion(p):
    assert permutaciones.unrank(permutaciones.rank(p), range(len(p))) == tuple(p)


@given(st.integers(1, 20), st.data())
def test_rank_esta_en_rango_y_es_inverso(n, data):
    r = data.draw(st.integers(0, factorial(n) - 1))
    p = permutaciones.unrank(r, range(n))
    assert permutaciones.rank(p) == r


@given(st.integers(1, 30), st.data())
def test_orden_lexicografico_se_conserva_en_combinaciones(n, data):
    k = data.draw(st.integers(0, n))
    total = C(n, k)
    r1 = data.draw(st.integers(0, total - 1))
    r2 = data.draw(st.integers(0, total - 1))
    a = combinaciones.unrank(r1, range(n), k)
    b = combinaciones.unrank(r2, range(n), k)
    assert (r1 < r2) == (a < b)


@given(st.integers(0, 2 ** 30))
def test_gray_vecinos_difieren_en_un_bit(i):
    diferencia = gray.codigo(i) ^ gray.codigo(i + 1)
    assert diferencia != 0 and diferencia & (diferencia - 1) == 0
    assert diferencia == 1 << gray.bit_que_cambia(i)
    assert gray.rank(gray.codigo(i)) == i


@given(st.integers(1, 8), st.integers(0, 6), st.data())
def test_combinaciones_con_repeticion_son_crecientes(n, k, data):
    r = data.draw(st.integers(0, C(n + k - 1, k) - 1))
    m = repeticion.unrank_combinacion(r, range(n), k)
    assert list(m) == sorted(m)
    assert repeticion.rank_combinacion(m, range(n)) == r


@given(st.integers(1, 25), st.data())
def test_sin_consecutivos_cumple_la_restriccion(n, data):
    k = data.draw(st.integers(0, (n + 1) // 2))
    total = restricciones.total_sin_consecutivos(n, k)
    r = data.draw(st.integers(0, total - 1))
    s = restricciones.unrank_sin_consecutivos(r, n, k)
    assert all(s[i + 1] - s[i] >= 2 for i in range(len(s) - 1))
    assert restricciones.rank_sin_consecutivos(s, n) == r


@settings(max_examples=20)
@given(st.integers(0, 10_000))
def test_muestreo_con_semilla_es_reproducible(semilla):
    f = lambda r: permutaciones.unrank(r, range(6))
    assert muestreo.muestrear(720, f, 5, semilla) == muestreo.muestrear(720, f, 5, semilla)
