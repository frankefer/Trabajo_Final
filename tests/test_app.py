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
