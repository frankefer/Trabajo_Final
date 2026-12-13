"""Experimento 1: tiempo por consulta del unranking directo frente a la
enumeración secuencial, para permutaciones (n = 1 … 20) y combinaciones
C(n, ⌊n/2⌋) (n = 2 … 30).

Hipótesis: el unranking responde en tiempo polinomial en n, mientras que
la enumeración crece con el número de objetos (n! o C(n, k)).

Líneas base: itertools (enumeración) y sympy.combinatorics.Permutation
(unranking lexicográfico de permutaciones).
"""

import itertools
import random
import time
from statistics import median

from sympy.combinatorics import Permutation

from nucleo import combinaciones, permutaciones
from nucleo.conteo import Contador, combinaciones as C, factorial

from .comun import REPETICIONES, SEMILLA


def _cronometrar(funcion, veces: int = 1, lotes: int = 1) -> float:
    """Tiempo de una llamada. Se repite `veces` en cada lote para reducir el
    ruido del reloj y se toma el lote más rápido (como hace timeit), porque los
    lotes lentos se deben a interrupciones del sistema operativo, no al algoritmo."""
    mejor = float("inf")
    for _ in range(lotes):
        inicio = time.perf_counter()
        for _ in range(veces):
            funcion()
        mejor = min(mejor, (time.perf_counter() - inicio) / veces)
    return mejor


VECES_CONSULTA = 50   # llamadas por lote en cada medición de unranking
LOTES = 5            # se toma el lote más rápido


def _enumerar_hasta(generador, r: int):
    """Recorre la lista hasta la posición r y devuelve ese objeto."""
    for i, objeto in enumerate(generador):
        if i == r:
            return objeto
    raise IndexError(r)


def ops_teoricas_unrank_permutacion(n: int) -> float:
    """Operaciones esperadas de unrank con r uniforme: 2n + n(n − 1)/4.

    n divisiones para los dígitos factoriales y Σ (dᵢ + 1) para extraer los
    elementos, con E[dᵢ] = (n − 1 − i)/2.
    """
    return 2 * n + n * (n - 1) / 4


def medir_permutaciones(n_max_unrank: int = 20, n_max_enumeracion: int = 9,
                        repeticiones: int = REPETICIONES, semilla: int = SEMILLA) -> list[dict]:
    rng = random.Random(semilla)
    filas = []
    for n in range(1, n_max_unrank + 1):
        elementos = list(range(n))
        total = factorial(n)
        for rep in range(repeticiones):
            r = rng.randrange(total)
            contador = Contador()
            fila = {
                "estructura": "permutaciones", "n": n, "k": n, "total_objetos": total,
                "repeticion": rep, "rango": r,
                "t_unrank_s": _cronometrar(lambda: permutaciones.unrank(r, elementos), VECES_CONSULTA, LOTES),
                "t_sympy_s": _cronometrar(lambda: Permutation.unrank_lex(n, r), VECES_CONSULTA, LOTES),
            }
            permutaciones.unrank(r, elementos, contador)
            fila["ops_unrank"] = contador.ops
            fila["ops_unrank_teoricas"] = ops_teoricas_unrank_permutacion(n)
            if n <= n_max_enumeracion:
                fila["t_enumeracion_s"] = _cronometrar(
                    lambda: _enumerar_hasta(permutaciones.generar(elementos), r))
                fila["t_itertools_s"] = _cronometrar(
                    lambda: _enumerar_hasta(itertools.permutations(elementos), r))
                fila["ops_enumeracion"] = r + 1
            filas.append(fila)
    return filas


def medir_combinaciones(n_max_unrank: int = 30, n_max_enumeracion: int = 20,
                        repeticiones: int = REPETICIONES, semilla: int = SEMILLA) -> list[dict]:
    rng = random.Random(semilla + 1)
    filas = []
    for n in range(2, n_max_unrank + 1):
        k = n // 2
        elementos = list(range(n))
        total = C(n, k)
        for rep in range(repeticiones):
            r = rng.randrange(total)
            contador = Contador()
            fila = {
                "estructura": "combinaciones", "n": n, "k": k, "total_objetos": total,
                "repeticion": rep, "rango": r,
                "t_unrank_s": _cronometrar(lambda: combinaciones.unrank(r, elementos, k), VECES_CONSULTA, LOTES),
            }
            combinaciones.unrank(r, elementos, k, contador)
            fila["ops_unrank"] = contador.ops
            fila["ops_unrank_teoricas"] = n  # cota: a lo sumo n evaluaciones de C(·,·)
            if n <= n_max_enumeracion:
                fila["t_enumeracion_s"] = _cronometrar(
                    lambda: _enumerar_hasta(combinaciones.generar(elementos, k), r))
                fila["t_itertools_s"] = _cronometrar(
                    lambda: _enumerar_hasta(itertools.combinations(elementos, k), r))
                fila["ops_enumeracion"] = r + 1
            filas.append(fila)
    return filas


def resumir(filas: list[dict]) -> list[dict]:
    """Mediana por (estructura, n) de cada columna medida."""
    grupos: dict[tuple, list[dict]] = {}
    for f in filas:
        grupos.setdefault((f["estructura"], f["n"]), []).append(f)
    resumen = []
    for (estructura, n), fs in sorted(grupos.items()):
        fila = {"estructura": estructura, "n": n, "k": fs[0]["k"],
                "total_objetos": fs[0]["total_objetos"], "repeticiones": len(fs)}
        for col in ("t_unrank_s", "t_sympy_s", "t_enumeracion_s", "t_itertools_s",
                    "ops_unrank", "ops_unrank_teoricas", "ops_enumeracion"):
            valores = [f[col] for f in fs if col in f]
            if valores:
                fila[f"mediana_{col}"] = median(valores)
        resumen.append(fila)
    return resumen
