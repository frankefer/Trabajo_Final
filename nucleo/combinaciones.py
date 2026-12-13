"""Combinaciones de k elementos en orden lexicográfico y su ranking por el
sistema combinatorio.

Se trabaja con los índices 0 ≤ a₀ < a₁ < … < aₖ₋₁ ≤ n − 1 de los elementos
elegidos. Antes de una combinación aparecen todas las que coinciden en las
primeras i posiciones y tienen en la posición i un índice menor j, que son
C(n − 1 − j, k − 1 − i). Por eso

    rank(a) = Σᵢ Σ_{j = aᵢ₋₁ + 1}^{aᵢ − 1} C(n − 1 − j, k − 1 − i)

Ejemplo: entre las 3-combinaciones de {1, …, 6}, rank({2, 4, 5}) = 10 + 3 = 13.
"""

from typing import Iterator, Sequence

from .conteo import Contador, _contar, combinaciones


def generar(elementos: Sequence, k: int) -> Iterator[tuple]:
    """Genera las k-combinaciones en orden lexicográfico."""
    base = sorted(elementos)
    n = len(base)
    if k < 0 or k > n:
        return
    indices = list(range(k))
    while True:
        yield tuple(base[i] for i in indices)
        # buscar la posición más a la derecha que todavía puede aumentar
        i = k - 1
        while i >= 0 and indices[i] == n - k + i:
            i -= 1
        if i < 0:
            return
        indices[i] += 1
        for j in range(i + 1, k):
            indices[j] = indices[j - 1] + 1


def _indices(comb: Sequence, elementos: Sequence) -> list[int]:
    base = sorted(elementos)
    posicion = {x: i for i, x in enumerate(base)}
    try:
        indices = sorted(posicion[x] for x in comb)
    except KeyError as e:
        raise ValueError(f"el elemento {e.args[0]!r} no está en el conjunto") from None
    if len(set(indices)) != len(indices):
        raise ValueError("la combinación tiene elementos repetidos")
    return indices


def rank_indices(indices: Sequence[int], n: int, contador: Contador | None = None) -> int:
    """Rango de una combinación dada por índices crecientes en {0, …, n − 1}."""
    k = len(indices)
    r = 0
    anterior = -1
    for i, a in enumerate(indices):
        for j in range(anterior + 1, a):
            r += combinaciones(n - 1 - j, k - 1 - i)
            _contar(contador)
        anterior = a
    return r


def unrank_indices(r: int, n: int, k: int, contador: Contador | None = None) -> list[int]:
    """Índices de la combinación de posición r (inverso de rank_indices)."""
    if not 0 <= r < combinaciones(n, k):
        raise ValueError(f"el rango debe estar entre 0 y {combinaciones(n, k) - 1}")
    indices = []
    j = 0
    for i in range(k):
        # avanzar j mientras el bloque de combinaciones que empiezan en j quede antes de r
        while True:
            bloque = combinaciones(n - 1 - j, k - 1 - i)
            _contar(contador)
            if r < bloque:
                break
            r -= bloque
            j += 1
        indices.append(j)
        j += 1
    return indices


def rank(comb: Sequence, elementos: Sequence, contador: Contador | None = None) -> int:
    """Posición (desde 0) de la combinación entre las k-combinaciones de elementos."""
    return rank_indices(_indices(comb, elementos), len(elementos), contador)


def unrank(r: int, elementos: Sequence, k: int, contador: Contador | None = None) -> tuple:
    """k-combinación de la posición r (desde 0) en orden lexicográfico."""
    base = sorted(elementos)
    return tuple(base[i] for i in unrank_indices(r, len(base), k, contador))


def total(n: int, k: int) -> int:
    return combinaciones(n, k)
