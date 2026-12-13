"""Muestreo uniforme por unranking.

Si U es uniforme en {0, …, N − 1} y unrank es una biyección, unrank(U) es
uniforme sobre los N objetos. Así se obtiene un objeto al azar sin generar
la lista completa.
"""

import random
from typing import Callable, TypeVar

T = TypeVar("T")


def muestrear(total: int, unrank: Callable[[int], T], cantidad: int,
              semilla: int | None = None) -> list[T]:
    """Devuelve `cantidad` objetos al azar (con reemplazo)."""
    if total <= 0:
        raise ValueError("no hay objetos para muestrear")
    generador = random.Random(semilla)
    return [unrank(generador.randrange(total)) for _ in range(cantidad)]


def muestrear_sin_reemplazo(total: int, unrank: Callable[[int], T], cantidad: int,
                            semilla: int | None = None) -> list[T]:
    """Devuelve `cantidad` objetos distintos al azar."""
    if cantidad > total:
        raise ValueError("se piden más objetos de los que existen")
    generador = random.Random(semilla)
    return [unrank(r) for r in generador.sample(range(total), cantidad)]
