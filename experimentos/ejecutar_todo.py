"""Regenera todos los datos (CSV) y figuras (PNG a 300 dpi) del proyecto.

Uso, desde la carpeta raíz del proyecto:

    python -m experimentos.ejecutar_todo            # completo (unos minutos)
    python -m experimentos.ejecutar_todo --rapido   # versión corta para probar
"""

import argparse
import csv
import math
import time

from scipy import stats

from . import figuras, tiempos, uniformidad, validacion
from .comun import DATOS, FIGURAS, REPETICIONES, MUESTRAS_CHI2, preparar_carpetas


def escribir_csv(nombre: str, filas: list[dict]) -> None:
    columnas: list[str] = []
    for f in filas:
        for c in f:
            if c not in columnas:
                columnas.append(c)
    with open(DATOS / nombre, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=columnas)
        escritor.writeheader()
        escritor.writerows(filas)
    print(f"  datos/{nombre}")


def pendiente_loglog(x: list[float], y: list[float]) -> dict:
    """Pendiente de log(y) frente a log(x) con intervalo de confianza del 95 %."""
    lx = [math.log(v) for v in x]
    ly = [math.log(v) for v in y]
    reg = stats.linregress(lx, ly)
    t = stats.t.ppf(0.975, len(x) - 2)
    return {"pendiente": reg.slope, "ic95_inf": reg.slope - t * reg.stderr,
            "ic95_sup": reg.slope + t * reg.stderr, "r2": reg.rvalue ** 2}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rapido", action="store_true", help="menos repeticiones y tamaños")
    args = parser.parse_args()
    reps = 5 if args.rapido else REPETICIONES
    muestras = 10_000 if args.rapido else MUESTRAS_CHI2
    preparar_carpetas()
    inicio = time.time()

    print("1/4 Validación mínima")
    casos = validacion.casos(n_round_trip=7 if args.rapido else 10)
    escribir_csv("validacion.csv", casos)
    for c in casos:
        print(f"    [{c['coincide']}] {c['caso']}: teórico {c['teorico']}, software {c['software']}")

    print("2/4 Tiempos por consulta (unranking frente a enumeración)")
    filas = tiempos.medir_permutaciones(repeticiones=reps, n_max_enumeracion=8 if args.rapido else 9)
    filas += tiempos.medir_combinaciones(repeticiones=reps, n_max_enumeracion=16 if args.rapido else 20)
    resumen = tiempos.resumir(filas)
    escribir_csv("tiempos_crudos.csv", filas)
    escribir_csv("tiempos_resumen.csv", resumen)

    pendientes = []
    for estructura in ("permutaciones", "combinaciones"):
        fs = [f for f in resumen if f["estructura"] == estructura and f["n"] >= 5]
        p = pendiente_loglog([f["n"] for f in fs], [f["mediana_t_unrank_s"] for f in fs])
        pendientes.append({"estructura": estructura, "medida": "t_unrank frente a n", **p})
        fe = [f for f in fs if "mediana_t_enumeracion_s" in f]
        p = pendiente_loglog([f["total_objetos"] for f in fe], [f["mediana_t_enumeracion_s"] for f in fe])
        pendientes.append({"estructura": estructura, "medida": "t_enumeracion frente a N", **p})
    escribir_csv("pendientes_loglog.csv", pendientes)
    for p in pendientes:
        print(f"    {p['estructura']}, {p['medida']}: pendiente {p['pendiente']:.2f} "
              f"(IC 95 % {p['ic95_inf']:.2f} a {p['ic95_sup']:.2f}), R² = {p['r2']:.3f}")

    print("3/4 Uniformidad del muestreo (χ²)")
    resumenes, detalle = uniformidad.ejecutar(muestras)
    escribir_csv("uniformidad_resumen.csv", resumenes)
    escribir_csv("uniformidad_frecuencias.csv", detalle)
    for r in resumenes:
        print(f"    {r['caso']}: χ² = {r['chi2']:.1f}, p = {r['valor_p']:.3f} → {r['decision']}")

    print("4/4 Figuras")
    salidas = {
        "fig1_gray_hipercubo_Q4.png": figuras.figura_gray_hipercubo(),
        "fig2_codigo_barras_binario_vs_gray.png": figuras.figura_codigo_barras(),
        "fig3_tiempo_por_consulta_permutaciones.png": figuras.figura_tiempos(resumen, "permutaciones"),
        "fig3b_tiempo_por_consulta_combinaciones.png": figuras.figura_tiempos(resumen, "combinaciones"),
        "fig4_uniformidad_chi2.png": figuras.figura_uniformidad(detalle, resumenes[0]),
        "fig0_arquitectura.png": figuras.figura_arquitectura(),
    }
    for nombre, fig in salidas.items():
        figuras.guardar(fig, FIGURAS / nombre)
        print(f"  experimentos/figuras/{nombre}")
    print(f"Listo en {time.time() - inicio:.0f} s.")


if __name__ == "__main__":
    main()
