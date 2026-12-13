"""Permutaciones y combinaciones con repetición.

* Permutaciones con repetición (palabras de longitud k sobre n símbolos):
  son nᵏ y el rango es el número escrito en base n.
* Combinaciones con repetición (multiconjuntos de tamaño k de n tipos):
  son C(n + k − 1, k). Con índices a₀ ≤ a₁ ≤ … ≤ aₖ₋₁, la función
  bᵢ = aᵢ + i es una biyección con las k-combinaciones sin repetición de
  {0, …, n + k − 2} (estrellas y barras), y conserva el orden lexicográfico.
"""

from typing import Iterator, Sequence

from . import combinaciones as comb
from .conteo import Contador, combinaciones_con_repeticion, permutaciones_con_repeticion


# --- permutaciones con repetición -------------------------------------------

def generar_permutaciones(simbolos: Sequence, k: int) -> Iterator[tuple]:
    base = sorted(set(simbolos))
    n = len(base)
    if n == 0:
        if k == 0:
            yield ()
        return
    indices = [0] * k
    while True:
        yield tuple(base[i] for i in indices)
        i = k - 1
        while i >= 0 and indices[i] == n - 1:
            indices[i] = 0
            i -= 1
        if i < 0:
            return
        indices[i] += 1


def rank_permutacion(palabra: Sequence, simbolos: Sequence) -> int:
    base = sorted(set(simbolos))
    posicion = {x: i for i, x in enumerate(base)}
    r = 0
    for x in palabra:
        if x not in posicion:
            raise ValueError(f"el símbolo {x!r} no está en el alfabeto")
        r = r * len(base) + posicion[x]
    return r


def unrank_permutacion(r: int, simbolos: Sequence, k: int) -> tuple:
    base = sorted(set(simbolos))
    n = len(base)
    if not 0 <= r < permutaciones_con_repeticion(n, k):
        raise ValueError(f"el rango debe estar entre 0 y {permutaciones_con_repeticion(n, k) - 1}")
    digitos = []
    for _ in range(k):
        r, d = divmod(r, n)
        digitos.append(base[d])
    return tuple(reversed(digitos))


# --- combinaciones con repetición -------------------------------------------

def generar_combinaciones(tipos: Sequence, k: int) -> Iterator[tuple]:
    base = sorted(set(tipos))
    n = len(base)
    if n == 0:
        if k == 0:
            yield ()
        return
    indices = [0] * k
    while True:
        yield tuple(base[i] for i in indices)
        i = k - 1
        while i >= 0 and indices[i] == n - 1:
            i -= 1
        if i < 0:
            return
        indices[i] += 1
        for j in range(i + 1, k):
            indices[j] = indices[i]


def rank_combinacion(multiconjunto: Sequence, tipos: Sequence, contador: Contador | None = None) -> int:
    base = sorted(set(tipos))
    posicion = {x: i for i, x in enumerate(base)}
    try:
        a = sorted(posicion[x] for x in multiconjunto)
    except KeyError as e:
        raise ValueError(f"el tipo {e.args[0]!r} no está en la lista") from None
    k = len(a)
    b = [a[i] + i for i in range(k)]
    return comb.rank_indices(b, len(base) + k - 1, contador)


def unrank_combinacion(r: int, tipos: Sequence, k: int, contador: Contador | None = None) -> tuple:
    base = sorted(set(tipos))
    n = len(base)
    if not 0 <= r < combinaciones_con_repeticion(n, k):
        raise ValueError(f"el rango debe estar entre 0 y {combinaciones_con_repeticion(n, k) - 1}")
    b = comb.unrank_indices(r, n + k - 1, k, contador)
    return tuple(base[b[i] - i] for i in range(k))
