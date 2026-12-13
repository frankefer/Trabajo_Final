"""El desarrollo paso a paso debe llegar al mismo resultado que el núcleo."""

from hypothesis import given, strategies as st

from nucleo import combinaciones, pasos, permutaciones
from nucleo.conteo import combinaciones as C, factorial


def test_casos_del_enunciado_paso_a_paso():
    r, filas = pasos.rank_permutacion("CAB")
    assert r == 4
    assert [f["dᵢ (menores sin usar)"] for f in filas] == [2, 0, 0]
    r, filas = pasos.rank_combinacion([2, 4, 5], range(1, 7))
    assert r == 13
    assert [f["valor"] for f in filas] == [10, 3]  # C(5, 2) + C(3, 1)
    assert pasos.unrank_permutacion(4, "ABC")[0] == ("C", "A", "B")
    assert pasos.unrank_combinacion(13, range(1, 7), 3)[0] == (2, 4, 5)


def test_permutaciones_coinciden_con_el_nucleo():
    for n in range(1, 7):
        elementos = list(range(n))
        for r in range(factorial(n)):
            perm, _ = pasos.unrank_permutacion(r, elementos)
            assert perm == permutaciones.unrank(r, elementos)
            assert pasos.rank_permutacion(perm)[0] == r


def test_combinaciones_coinciden_con_el_nucleo():
    for n in range(0, 9):
        for k in range(0, n + 1):
            for r in range(C(n, k)):
                comb, _ = pasos.unrank_combinacion(r, range(n), k)
                assert comb == combinaciones.unrank(r, range(n), k)
                assert pasos.rank_combinacion(comb, range(n))[0] == r


@given(st.integers(1, 20).flatmap(lambda n: st.tuples(st.just(n), st.integers(0, factorial(n) - 1))))
def test_permutaciones_grandes(datos):
    n, r = datos
    perm, filas = pasos.unrank_permutacion(r, range(n))
    assert len(filas) == n
    assert pasos.rank_permutacion(perm)[0] == r


def test_suma_acumulada_es_el_rango():
    r, filas = pasos.rank_permutacion((3, 1, 4, 0, 2))
    assert filas[-1]["suma acumulada"] == r == permutaciones.rank((3, 1, 4, 0, 2))
