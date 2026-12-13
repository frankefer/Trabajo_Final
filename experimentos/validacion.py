"""Cuaderno de validación: los casos mínimos del enunciado, con el valor
teórico (calculado a mano) frente al valor que devuelve el software."""

from nucleo import combinaciones, permutaciones, restricciones
from nucleo.conteo import combinaciones as C, factorial


def _round_trip(n: int) -> bool:
    elementos = list(range(n))
    return all(permutaciones.rank(permutaciones.unrank(r, elementos)) == r
               for r in range(factorial(n)))


def _round_trip_comb(n: int) -> bool:
    elementos = list(range(n))
    return all(combinaciones.rank(combinaciones.unrank(r, elementos, k), elementos) == r
               for k in range(n + 1) for r in range(C(n, k)))


def casos(n_round_trip: int = 10) -> list[dict]:
    filas = [
        {"caso": "Rango de CAB entre las permutaciones de ABC",
         "teorico": "4", "software": str(permutaciones.rank("CAB"))},
        {"caso": "Rango de {2, 4, 5} entre las 3-combinaciones de {1, …, 6}",
         "teorico": "13", "software": str(combinaciones.rank({2, 4, 5}, range(1, 7)))},
        {"caso": "unrank(4) entre las permutaciones de ABC",
         "teorico": "CAB", "software": "".join(permutaciones.unrank(4, "ABC"))},
        {"caso": "unrank(13) entre las 3-combinaciones de {1, …, 6}",
         "teorico": "(2, 4, 5)", "software": str(combinaciones.unrank(13, range(1, 7), 3))},
        {"caso": f"rank(unrank(r)) = r en permutaciones, n ≤ {n_round_trip}",
         "teorico": "se cumple",
         "software": "se cumple" if all(_round_trip(n) for n in range(n_round_trip + 1)) else "falla"},
        {"caso": f"rank(unrank(r)) = r en combinaciones, n ≤ {n_round_trip}",
         "teorico": "se cumple",
         "software": "se cumple" if all(_round_trip_comb(n) for n in range(n_round_trip + 1)) else "falla"},
        {"caso": "Subconjuntos de {1, …, 10} de 3 elementos sin consecutivos: C(8, 3)",
         "teorico": "56", "software": str(len(list(restricciones.generar_sin_consecutivos(10, 3))))},
    ]
    for f in filas:
        f["coincide"] = "Sí" if f["teorico"] == f["software"] else "No"
    return filas
