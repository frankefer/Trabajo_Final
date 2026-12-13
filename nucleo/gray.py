"""Código Gray binario reflejado.

El código de posición i es g(i) = i ⊕ ⌊i / 2⌋. Dos códigos seguidos difieren
en un solo bit, así que la lista recorre las aristas del hipercubo Qₙ.
El rango se recupera con i = g ⊕ ⌊g/2⌋ ⊕ ⌊g/4⌋ ⊕ …
"""

from typing import Iterator, Sequence

from .subconjuntos import a_bits


def codigo(i: int) -> int:
    """Código Gray (como entero) de la posición i."""
    if i < 0:
        raise ValueError("la posición debe ser mayor o igual que 0")
    return i ^ (i >> 1)


def rank(g: int) -> int:
    """Posición del código Gray g (inverso de codigo)."""
    if g < 0:
        raise ValueError("el código debe ser mayor o igual que 0")
    i = 0
    while g:
        i ^= g
        g >>= 1
    return i


def generar(n: int) -> Iterator[int]:
    """Los 2ⁿ códigos Gray de n bits, en orden."""
    for i in range(1 << n):
        yield codigo(i)


def generar_reflejado(n: int) -> list[str]:
    """Construcción recursiva por reflexión: G(n) = 0·G(n−1), 1·reverso(G(n−1)).

    Sirve para mostrar en clase que coincide con la fórmula i ⊕ ⌊i/2⌋.
    """
    lista = [""]
    for _ in range(n):
        lista = ["0" + c for c in lista] + ["1" + c for c in reversed(lista)]
    return lista


def a_cadena(g: int, n: int) -> str:
    """Código como texto de n bits, con el bit más significativo a la izquierda."""
    return format(g, f"0{n}b") if n > 0 else ""


def subconjuntos_gray(elementos: Sequence) -> Iterator[tuple]:
    """Subconjuntos en orden Gray: cada uno difiere del anterior en un elemento."""
    base = sorted(elementos)
    for g in generar(len(base)):
        yield tuple(x for x, b in zip(base, a_bits(g, len(base))) if b)


def bit_que_cambia(i: int) -> int:
    """Índice del bit que cambia al pasar de la posición i a la i + 1."""
    return ((i + 1) & -(i + 1)).bit_length() - 1
