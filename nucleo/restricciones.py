"""Generación y conteo con restricciones.

1. k-subconjuntos de {1, …, n} sin dos números consecutivos.
   Si a₁ < a₂ < … < aₖ no tiene consecutivos, bᵢ = aᵢ − (i − 1) es una
   k-combinación de {1, …, n − k + 1}, y la correspondencia es biyectiva.
   Por eso hay C(n − k + 1, k) y el rango es el de b.

2. Selecciones de k elementos de varios grupos con un mínimo por grupo
   (por ejemplo, un examen con al menos 2 preguntas de cada tema).
   Se cuentan sumando, para cada reparto (x₁, …, xₜ) con xᵢ ≥ mᵢ y
   Σ xᵢ = k, el producto Π C(nᵢ, xᵢ) (principios de adición y multiplicación).
"""

from typing import Iterator, Mapping, Sequence

from . import combinaciones as comb
from .conteo import combinaciones


# --- sin consecutivos --------------------------------------------------------

def total_sin_consecutivos(n: int, k: int) -> int:
    return combinaciones(n - k + 1, k)


def generar_sin_consecutivos(n: int, k: int) -> Iterator[tuple]:
    for b in comb.generar(range(1, n - k + 2), k):
        yield tuple(x + i for i, x in enumerate(b))


def rank_sin_consecutivos(subconjunto: Sequence[int], n: int) -> int:
    a = sorted(subconjunto)
    if any(a[i + 1] - a[i] < 2 for i in range(len(a) - 1)):
        raise ValueError("el subconjunto tiene números consecutivos")
    if a and (a[0] < 1 or a[-1] > n):
        raise ValueError(f"los números deben estar entre 1 y {n}")
    k = len(a)
    b = [x - i for i, x in enumerate(a)]
    return comb.rank(b, range(1, n - k + 2))


def unrank_sin_consecutivos(r: int, n: int, k: int) -> tuple:
    b = comb.unrank(r, range(1, n - k + 2), k)
    return tuple(x + i for i, x in enumerate(b))


# --- mínimos por grupo -------------------------------------------------------

def _repartos(tamanos: Sequence[int], minimos: Sequence[int], k: int) -> Iterator[tuple]:
    """Repartos (x₁, …, xₜ) con mᵢ ≤ xᵢ ≤ nᵢ y suma k, en orden lexicográfico."""
    t = len(tamanos)
    if t == 0:
        if k == 0:
            yield ()
        return
    for x in range(minimos[0], min(tamanos[0], k) + 1):
        for resto in _repartos(tamanos[1:], minimos[1:], k - x):
            yield (x,) + resto


def total_con_minimos(grupos: Mapping[str, Sequence], k: int, minimos: Mapping[str, int]) -> int:
    nombres = list(grupos)
    tamanos = [len(grupos[g]) for g in nombres]
    mins = [minimos.get(g, 0) for g in nombres]
    total = 0
    for reparto in _repartos(tamanos, mins, k):
        producto = 1
        for n_i, x_i in zip(tamanos, reparto):
            producto *= combinaciones(n_i, x_i)
        total += producto
    return total


def generar_con_minimos(grupos: Mapping[str, Sequence], k: int,
                        minimos: Mapping[str, int]) -> Iterator[dict]:
    """Genera las selecciones como diccionarios {grupo: tupla elegida}."""
    nombres = list(grupos)
    tamanos = [len(grupos[g]) for g in nombres]
    mins = [minimos.get(g, 0) for g in nombres]

    def producto(i: int, reparto: tuple) -> Iterator[dict]:
        if i == len(nombres):
            yield {}
            return
        for eleccion in comb.generar(grupos[nombres[i]], reparto[i]):
            for resto in producto(i + 1, reparto):
                yield {nombres[i]: eleccion, **resto}

    for reparto in _repartos(tamanos, mins, k):
        yield from producto(0, reparto)


def unrank_con_minimos(r: int, grupos: Mapping[str, Sequence], k: int,
                       minimos: Mapping[str, int]) -> dict:
    """Selección de posición r en el mismo orden que generar_con_minimos."""
    nombres = list(grupos)
    tamanos = [len(grupos[g]) for g in nombres]
    mins = [minimos.get(g, 0) for g in nombres]
    total = total_con_minimos(grupos, k, minimos)
    if not 0 <= r < total:
        raise ValueError(f"el rango debe estar entre 0 y {total - 1}")
    for reparto in _repartos(tamanos, mins, k):
        bloques = [combinaciones(n_i, x_i) for n_i, x_i in zip(tamanos, reparto)]
        tam_bloque = 1
        for b in bloques:
            tam_bloque *= b
        if r >= tam_bloque:
            r -= tam_bloque
            continue
        # sistema de base mixta: el último grupo es el que cambia más rápido
        rangos = []
        for b in reversed(bloques):
            r, d = divmod(r, b)
            rangos.append(d)
        rangos.reverse()
        return {g: comb.unrank(ri, grupos[g], xi)
                for g, ri, xi in zip(nombres, rangos, reparto)}
    raise AssertionError("no se alcanzó el rango")  # no debería ocurrir
