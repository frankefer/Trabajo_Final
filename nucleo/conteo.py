"""Fórmulas de conteo básicas (Unidad II del curso).

Se programan aquí para no depender de math.comb en el núcleo; math.comb y
sympy se usan solo en las pruebas de contraste.
"""


class Contador:
    """Cuenta operaciones elementales para el análisis de complejidad."""

    def __init__(self) -> None:
        self.ops = 0

    def sumar(self, cantidad: int = 1) -> None:
        self.ops += cantidad


def _contar(contador: "Contador | None", cantidad: int = 1) -> None:
    if contador is not None:
        contador.sumar(cantidad)


def factorial(n: int) -> int:
    """n! = 1 · 2 · … · n, con 0! = 1."""
    if n < 0:
        raise ValueError("n debe ser mayor o igual que 0")
    resultado = 1
    for i in range(2, n + 1):
        resultado *= i
    return resultado


def combinaciones(n: int, k: int) -> int:
    """C(n, k) = n! / (k! (n − k)!), por la fórmula multiplicativa.

    Devuelve 0 cuando k < 0 o k > n (no hay forma de elegir).
    """
    if k < 0 or n < 0 or k > n:
        return 0
    k = min(k, n - k)  # simetría C(n, k) = C(n, n − k)
    resultado = 1
    for i in range(1, k + 1):
        resultado = resultado * (n - k + i) // i
    return resultado


def variaciones(n: int, k: int) -> int:
    """P(n, k) = n! / (n − k)!: arreglos ordenados de k elementos distintos."""
    if k < 0 or k > n:
        return 0
    resultado = 1
    for i in range(n - k + 1, n + 1):
        resultado *= i
    return resultado


def permutaciones_con_repeticion(n: int, k: int) -> int:
    """nᵏ: palabras de longitud k sobre un alfabeto de n símbolos."""
    return n ** k


def combinaciones_con_repeticion(n: int, k: int) -> int:
    """C(n + k − 1, k): multiconjuntos de tamaño k tomados de n tipos."""
    if n == 0:
        return 1 if k == 0 else 0
    return combinaciones(n + k - 1, k)


def subconjuntos(n: int) -> int:
    """2ⁿ: subconjuntos de un conjunto de n elementos."""
    return 2 ** n
