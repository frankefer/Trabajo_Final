"""Prueba de humo de la interfaz: cada sección carga sin errores."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parent.parent / "app.py")
SECCIONES = ["Inicio y validación", "Permutaciones", "Combinaciones", "Subconjuntos y código Gray",
             "Con repetición", "Con restricciones", "Muestreo uniforme", "Aplicaciones", "Experimentos"]


@pytest.mark.parametrize("seccion", SECCIONES)
def test_seccion_carga_sin_errores(seccion):
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.sidebar.radio[0].set_value(seccion).run()
    assert not at.exception
    assert not at.error


def test_validacion_en_la_interfaz():
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    at.select_slider[0].set_value(7).run()
    at.button[0].click().run()
    assert any("reproduce exactamente" in s.value for s in at.success)


def test_validacion_por_defecto_es_inmediata():
    import time
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    inicio = time.perf_counter()
    at.button[0].click().run()
    assert any("reproduce exactamente" in s.value for s in at.success)
    assert time.perf_counter() - inicio < 5


def test_sin_textos_del_curso():
    texto = Path(APP).read_text(encoding="utf-8")
    for frase in ("Proyecto 6", "Estructuras Discretas", "enunciado", "2026-2"):
        assert frase not in texto


def _abrir(seccion):
    at = AppTest.from_file(APP, default_timeout=90)
    at.run()
    at.sidebar.radio[0].set_value(seccion).run()
    return at


def test_permutaciones_con_veinte_elementos_y_rango_enorme():
    at = _abrir("Permutaciones")
    next(b for b in at.button if b.label == "Ejemplo n = 20").click().run()
    assert not at.exception and not at.error
    campo = next(t for t in at.text_input if t.label.startswith("Rango (de 0 a"))
    campo.set_value("2432902008176639999").run()  # 20! − 1, mayor que 2⁵³
    assert not at.exception and not at.error
    assert any("TSRQPONMLKJIHGFEDCBA" in m.value for m in at.markdown)


def test_rango_fuera_de_limite_muestra_mensaje():
    at = _abrir("Permutaciones")
    next(b for b in at.button if b.label == "Ejemplo n = 20").click().run()
    next(t for t in at.text_input if t.label.startswith("Rango (de 0 a")).set_value("2432902008176640000").run()
    assert not at.exception
    assert any("el rango debe estar entre 0 y" in e.value for e in at.error)


def test_comparar_tiempos():
    at = _abrir("Permutaciones")
    next(b for b in at.button if b.label == "Comparar tiempos").click().run()
    assert not at.exception and not at.error
    assert any("Ventaja del unranking" in m.value for m in at.markdown)


def test_combinaciones_grandes_no_fallan():
    at = _abrir("Combinaciones")
    at.text_input[0].set_value(", ".join(str(i) for i in range(1, 61))).run()  # C(60, 3) y luego C(60, 30)
    next(s for s in at.slider if s.label.startswith("k")).set_value(30).run()
    assert not at.exception and not at.error


def test_contrasenas_largas_no_fallan():
    at = _abrir("Aplicaciones")
    next(s for s in at.slider if s.label == "Longitud").set_value(20).run()
    assert not at.exception and not at.error
