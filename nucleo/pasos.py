"""Desarrollo paso a paso del ranking y del unranking.

Estas funciones repiten los cálculos de permutaciones.py y combinaciones.py,
pero guardan cada paso en una lista de diccionarios para mostrarlo en la
interfaz y explicarlo en la sustentación. El resultado final de cada función
coincide con rank/unrank del módulo correspondiente (lo comprueban las pruebas).
"""

from typing import Sequence

from .conteo import combinaciones as C, factorial


def rank_permutacion(perm: Sequence) -> tuple[int, list[dict]]:
    """Pasos del sistema factorial: rank(π) = Σ dᵢ · (n − 1 − i)!"""
    restantes = sorted(perm)
    n = len(perm)
    total, pasos = 0, []
    for i, x in enumerate(perm):
        d = restantes.index(x)
        peso = factorial(n - 1 - i)
        total += d * peso
        pasos.append({"posición i": i, "elemento": x,
                      "aún no usados": ", ".join(map(str, restantes)),
                      "dᵢ (menores sin usar)": d, "(n−1−i)!": peso,
                      "aporte dᵢ·(n−1−i)!": d * peso, "suma acumulada": total})
        restantes.pop(d)
    return total, pasos


def unrank_permutacion(r: int, elementos: Sequence) -> tuple[tuple, list[dict]]:
    """Pasos del unranking: divisiones sucesivas entre (n − 1 − i)!"""
    restantes = sorted(elementos)
    n = len(restantes)
    if not 0 <= r < factorial(n):
        raise ValueError(f"el rango debe estar entre 0 y {factorial(n) - 1}")
    resultado, pasos = [], []
    for i in range(n):
        peso = factorial(n - 1 - i)
        q, resto = divmod(r, peso)
        elegido = restantes[q]
        pasos.append({"posición i": i, "rango actual": r, "(n−1−i)!": peso,
                      "cociente dᵢ": q, "resto": resto,
                      "aún no usados": ", ".join(map(str, restantes)), "se elige": elegido})
        resultado.append(restantes.pop(q))
        r = resto
    return tuple(resultado), pasos


def rank_combinacion(comb: Sequence, elementos: Sequence) -> tuple[int, list[dict]]:
    """Pasos del sistema combinatorio: cada fila es un bloque de combinaciones
    que aparece antes en la lista y se salta de una vez."""
    base = sorted(elementos)
    n, k = len(base), len(comb)
    indices = sorted(base.index(x) for x in comb)
    if len(set(indices)) != k:
        raise ValueError("la combinación tiene elementos repetidos")
    total, pasos, anterior = 0, [], -1
    for i, a in enumerate(indices):
        prefijo = [base[t] for t in indices[:i]]
        for j in range(anterior + 1, a):
            cantidad = C(n - 1 - j, k - 1 - i)
            total += cantidad
            pasos.append({"posición i": i,
                          "empiezan con": "{" + ", ".join(map(str, prefijo + [base[j]])) + ", …}",
                          "cuántas se saltan": f"C({n - 1 - j}, {k - 1 - i}) = {cantidad}",
                          "valor": cantidad, "suma acumulada": total})
        anterior = a
    return total, pasos


def unrank_combinacion(r: int, elementos: Sequence, k: int) -> tuple[tuple, list[dict]]:
    """Pasos del unranking combinatorio: en cada posición se prueban los
    candidatos en orden y se salta el bloque mientras el rango no caiga en él."""
    base = sorted(elementos)
    n = len(base)
    if not 0 <= r < C(n, k):
        raise ValueError(f"el rango debe estar entre 0 y {C(n, k) - 1}")
    elegidos, pasos, j = [], [], 0
    for i in range(k):
        while True:
            cantidad = C(n - 1 - j, k - 1 - i)
            if r < cantidad:
                pasos.append({"posición i": i, "candidato": base[j], "bloque": cantidad,
                              "rango actual": r, "decisión": "se elige"})
                elegidos.append(base[j])
                j += 1
                break
            pasos.append({"posición i": i, "candidato": base[j], "bloque": cantidad,
                          "rango actual": r, "decisión": f"se salta (r = {r} − {cantidad} = {r - cantidad})"})
            r -= cantidad
            j += 1
    return tuple(elegidos), pasos
