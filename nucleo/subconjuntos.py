"""Subconjuntos en orden binario.

El subconjunto S de {x₀, …, xₙ₋₁} se identifica con el número binario
b = Σ_{xᵢ ∈ S} 2ⁱ. Esa correspondencia es una biyección entre los subconjuntos
y {0, …, 2ⁿ − 1}, así que el rango de S es b.
"""

from typing import Iterator, Sequence

from .conteo import subconjuntos as _total


def a_bits(r: int, n: int) -> tuple[int, ...]:
    """Bits de r, del elemento 0 al n − 1."""
    return tuple((r >> i) & 1 for i in range(n))


def generar(elementos: Sequence) -> Iterator[tuple]:
    base = sorted(elementos)
    for r in range(_total(len(base))):
        yield unrank(r, base)


def rank(subconjunto: Sequence, elementos: Sequence) -> int:
    base = sorted(elementos)
    posicion = {x: i for i, x in enumerate(base)}
    r = 0
    for x in set(subconjunto):
        if x not in posicion:
            raise ValueError(f"el elemento {x!r} no está en el conjunto")
        r |= 1 << posicion[x]
    return r


def unrank(r: int, elementos: Sequence) -> tuple:
    base = sorted(elementos)
    if not 0 <= r < _total(len(base)):
        raise ValueError(f"el rango debe estar entre 0 y {_total(len(base)) - 1}")
    return tuple(x for i, x in enumerate(base) if (r >> i) & 1)


def total(n: int) -> int:
    return _total(n)
