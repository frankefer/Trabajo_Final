"""Experimento 2: uniformidad del muestreo por unranking.

Se sortean 10⁵ rangos con semilla fija, se aplica unrank y se cuenta cuántas
veces sale cada objeto. Con N objetos se espera 10⁵ / N por objeto. El
estadístico χ² = Σ (observado − esperado)² / esperado se compara con la
distribución χ² con N − 1 grados de libertad. Si p > 0,05 no se rechaza
la uniformidad.
"""

from collections import Counter

from scipy import stats

from nucleo import combinaciones, muestreo, permutaciones, restricciones
from nucleo.conteo import combinaciones as C, factorial

from .comun import MUESTRAS_CHI2, SEMILLA


CASOS = {
    "permutaciones n=5": (factorial(5), lambda r: permutaciones.unrank(r, range(5))),
    "combinaciones C(8,3)": (C(8, 3), lambda r: combinaciones.unrank(r, range(8), 3)),
    "sin consecutivos n=10 k=3": (restricciones.total_sin_consecutivos(10, 3),
                                  lambda r: restricciones.unrank_sin_consecutivos(r, 10, 3)),
}


def chi_cuadrado(frecuencias: list[int], esperado: float) -> float:
    return sum((o - esperado) ** 2 / esperado for o in frecuencias)


def probar(nombre: str, total: int, unrank, muestras: int = MUESTRAS_CHI2,
           semilla: int = SEMILLA) -> tuple[dict, list[dict]]:
    objetos = muestreo.muestrear(total, unrank, muestras, semilla)
    conteo = Counter(objetos)
    # todos los objetos posibles, aunque alguno no haya salido
    frecuencias = [conteo.get(unrank(r), 0) for r in range(total)]
    esperado = muestras / total
    chi2 = chi_cuadrado(frecuencias, esperado)
    gl = total - 1
    p = float(stats.chi2.sf(chi2, gl))
    chi2_scipy, p_scipy = stats.chisquare(frecuencias)
    resumen = {
        "caso": nombre, "objetos": total, "muestras": muestras, "esperado_por_objeto": esperado,
        "chi2": chi2, "grados_libertad": gl, "valor_p": p,
        "chi2_scipy": float(chi2_scipy), "valor_p_scipy": float(p_scipy),
        "decision": "no se rechaza la uniformidad" if p > 0.05 else "se rechaza la uniformidad",
    }
    detalle = [{"caso": nombre, "rango": r, "objeto": str(unrank(r)),
                "frecuencia": f, "esperado": esperado} for r, f in enumerate(frecuencias)]
    return resumen, detalle


def ejecutar(muestras: int = MUESTRAS_CHI2) -> tuple[list[dict], list[dict]]:
    resumenes, detalles = [], []
    for i, (nombre, (total, unrank)) in enumerate(CASOS.items()):
        resumen, detalle = probar(nombre, total, unrank, muestras, SEMILLA + i)
        resumenes.append(resumen)
        detalles.extend(detalle)
    return resumenes, detalles
