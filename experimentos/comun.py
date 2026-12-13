"""Configuración común de los experimentos."""

from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
FIGURAS = RAIZ / "experimentos" / "figuras"

SEMILLA = 2026          # semilla fija para que todo sea reproducible
REPETICIONES = 30       # mínimo exigido por el enunciado
MUESTRAS_CHI2 = 100_000  # 10⁵ muestras para la prueba χ²


def preparar_carpetas() -> None:
    DATOS.mkdir(exist_ok=True)
    FIGURAS.mkdir(parents=True, exist_ok=True)
