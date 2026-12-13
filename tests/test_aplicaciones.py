"""Pruebas de la generación con mínimos por grupo y de las aplicaciones."""

from nucleo import aplicaciones, restricciones


GRUPOS = {"lógica": ["L1", "L2", "L3"], "conjuntos": ["C1", "C2"], "conteo": ["K1", "K2", "K3", "K4"]}


def test_con_minimos_conteo_igual_a_enumeracion():
    minimos = {"lógica": 1, "conjuntos": 1, "conteo": 1}
    lista = list(restricciones.generar_con_minimos(GRUPOS, 4, minimos))
    assert len(lista) == restricciones.total_con_minimos(GRUPOS, 4, minimos)
    for r, seleccion in enumerate(lista):
        assert restricciones.unrank_con_minimos(r, GRUPOS, 4, minimos) == seleccion
        assert all(len(seleccion[g]) >= m for g, m in minimos.items())
        assert sum(len(v) for v in seleccion.values()) == 4


def test_con_minimos_cero_es_combinacion_simple():
    # sin mínimos, elegir 4 de las 9 preguntas da C(9, 4) = 126
    assert restricciones.total_con_minimos(GRUPOS, 4, {}) == 126


def test_variantes_de_examen_son_todas_distintas():
    banco = {"A": ["a1", "a2", "a3"], "B": ["b1", "b2"]}
    por_tema = {"A": 2, "B": 1}
    total = aplicaciones.total_variantes(banco, por_tema)
    assert total == 3 * 2 * 6  # C(3,2) · C(2,1) · 3!
    variantes = {tuple(aplicaciones.variante(r, banco, por_tema)) for r in range(total)}
    assert len(variantes) == total


def test_contrasenas():
    assert aplicaciones.espacio_contrasenas(10, 4) == 10_000
    assert aplicaciones.contrasena(0, "0123456789", 4) == "0000"
    assert aplicaciones.contrasena(9999, "0123456789", 4) == "9999"
    assert aplicaciones.contrasena(1234, "0123456789", 4) == "1234"
