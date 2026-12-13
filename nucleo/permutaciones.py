"""Permutaciones en orden lexicográfico y su ranking por el sistema factorial.

Si π = (π₀, …, πₙ₋₁) y dᵢ es la cantidad de elementos aún no usados menores
que πᵢ (código de Lehmer), entonces

    rank(π) = Σ dᵢ · (n − 1 − i)!

Ejemplo: entre las permutaciones de ABC, rank(CAB) = 2·2! + 0·1! + 0·0! = 4.
"""

from typing import Iterator, Sequence

from .conteo import Contador, _contar, factorial


def generar(elementos: Sequence) -> Iterator[tuple]:
    """Genera todas las permutaciones en orden lexicográfico.

    Usa el algoritmo de la siguiente permutación: buscar el pivote, cambiarlo
    por el menor sucesor a su derecha e invertir el sufijo.
    """
    actual = sorted(elementos)
    n = len(actual)
    while True:
        yield tuple(actual)
        i = n - 2
        while i >= 0 and actual[i] >= actual[i + 1]:
            i -= 1
        if i < 0:
            return
        j = n - 1
        while actual[j] <= actual[i]:
            j -= 1
        actual[i], actual[j] = actual[j], actual[i]
        actual[i + 1:] = reversed(actual[i + 1:])


def codigo_lehmer(perm: Sequence, contador: Contador | None = None) -> list[int]:
    """Dígitos dᵢ del sistema factorial de una permutación."""
    restantes = sorted(perm)
    digitos = []
    for x in perm:
        d = restantes.index(x)
        _contar(contador, d + 1)
        digitos.append(d)
        restantes.pop(d)
    return digitos


def rank(perm: Sequence, contador: Contador | None = None) -> int:
    """Posición (desde 0) de la permutación entre las de sus elementos."""
    if len(set(perm)) != len(perm):
        raise ValueError("la permutación tiene elementos repetidos")
    n = len(perm)
    digitos = codigo_lehmer(perm, contador)
    r = 0
    for i, d in enumerate(digitos):
        # forma de Horner: r = (…(d₀·(n−1) + d₁)·(n−2) + …)
        r = r * (n - i) + d
        _contar(contador)
    return r


def unrank(r: int, elementos: Sequence, contador: Contador | None = None) -> tuple:
    """Permutación de la posición r (desde 0) en orden lexicográfico."""
    restantes = sorted(elementos)
    n = len(restantes)
    if not 0 <= r < factorial(n):
        raise ValueError(f"el rango debe estar entre 0 y {factorial(n) - 1}")
    # dígitos factoriales de r, del menos significativo al más significativo
    digitos = []
    for base in range(1, n + 1):
        r, d = divmod(r, base)
        digitos.append(d)
        _contar(contador)
    digitos.reverse()
    resultado = []
    for d in digitos:
        resultado.append(restantes.pop(d))
        _contar(contador, d + 1)
    return tuple(resultado)


def total(n: int) -> int:
    return factorial(n)
