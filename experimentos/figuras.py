"""Figuras del proyecto (PNG a 300 dpi para el artículo y el póster).

1. El código Gray como recorrido del hipercubo Q₄.
2. «Código de barras» de los subconjuntos en orden binario y en orden Gray.
3. Tiempo por consulta frente a n, con la curva teórica superpuesta.
4. Frecuencias del muestreo frente al valor esperado (uniformidad, χ²).
"""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection

from nucleo import gray

AZUL = "#2563eb"
NARANJA = "#ea580c"
GRIS = "#9ca3af"
VERDE = "#16a34a"
DPI = 300


def _posicion_q4(v: int) -> tuple[float, float]:
    """Proyección plana de Q₄: dos bits por eje, con un salto mayor para el bit alto."""
    b = [(v >> i) & 1 for i in range(4)]
    return b[0] + 2.6 * b[2] + 0.35 * b[3], b[1] + 2.6 * b[3] + 0.35 * b[2]


def figura_gray_hipercubo(n: int = 4):
    fig, ax = plt.subplots(figsize=(7, 7))
    total = 1 << n
    pos = {v: _posicion_q4(v) for v in range(total)}
    # todas las aristas del hipercubo (vértices que difieren en un bit)
    aristas = [(pos[u], pos[u ^ (1 << i)]) for u in range(total) for i in range(n) if u < u ^ (1 << i)]
    ax.add_collection(LineCollection(aristas, colors=GRIS, linewidths=0.8, alpha=0.5, zorder=1))
    # recorrido del código Gray
    codigos = list(gray.generar(n))
    colores = plt.cm.viridis(np.linspace(0, 1, total - 1))
    for i in range(total - 1):
        (x0, y0), (x1, y1) = pos[codigos[i]], pos[codigos[i + 1]]
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color=colores[i], lw=2.4,
                                    shrinkA=11, shrinkB=11), zorder=2)
    for orden, v in enumerate(codigos):
        x, y = pos[v]
        ax.scatter([x], [y], s=520, color="white", edgecolor="#111827", linewidth=1.4, zorder=3)
        ax.text(x, y + 0.03, gray.a_cadena(v, n), ha="center", va="center", fontsize=7.5,
                family="monospace", zorder=4)
        ax.text(x, y - 0.27, str(orden), ha="center", va="center", fontsize=7, color=NARANJA, zorder=4)
    ax.set_title("Código Gray de 4 bits como recorrido hamiltoniano del hipercubo Q₄\n"
                 "(número naranja = posición en la lista; cada flecha cambia un solo bit)", fontsize=10)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    return fig


def figura_codigo_barras(n: int = 6):
    total = 1 << n
    binario = np.array([[(r >> i) & 1 for r in range(total)] for i in range(n)])
    orden_gray = np.array([[(g >> i) & 1 for g in gray.generar(n)] for i in range(n)])
    cambios_bin = int(np.abs(np.diff(binario, axis=1)).sum())
    cambios_gray = int(np.abs(np.diff(orden_gray, axis=1)).sum())
    fig, ejes = plt.subplots(2, 1, figsize=(10, 4.2), sharex=True)
    for ax, matriz, titulo in (
        (ejes[0], binario, f"Orden binario: {cambios_bin} cambios de elemento en total"),
        (ejes[1], orden_gray, f"Orden Gray: {cambios_gray} cambios (uno por paso)"),
    ):
        ax.imshow(matriz, aspect="auto", cmap="Greys", interpolation="nearest")
        ax.set_yticks(range(n), [f"elemento {i + 1}" for i in range(n)], fontsize=8)
        ax.set_title(titulo, fontsize=10, loc="left")
    ejes[1].set_xlabel(f"Posición del subconjunto en la lista (0 a {total - 1})")
    fig.suptitle(f"«Código de barras» de los {total} subconjuntos de {{1, …, {n}}} "
                 "(negro = el elemento está en el subconjunto)", fontsize=11)
    fig.tight_layout()
    return fig


def figura_tiempos(resumen: list[dict], estructura: str = "permutaciones"):
    filas = [f for f in resumen if f["estructura"] == estructura]
    n = np.array([f["n"] for f in filas])
    t_unrank = np.array([f["mediana_t_unrank_s"] for f in filas]) * 1e6
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(n, t_unrank, "o-", color=AZUL, label="Unranking propio (medido)")
    if "mediana_t_sympy_s" in filas[0]:
        ax.plot(n, np.array([f["mediana_t_sympy_s"] for f in filas]) * 1e6, "s--", color=VERDE,
                label="sympy Permutation.unrank_lex (referencia)")
    con_enum = [f for f in filas if "mediana_t_enumeracion_s" in f]
    n_e = np.array([f["n"] for f in con_enum])
    t_e = np.array([f["mediana_t_enumeracion_s"] for f in con_enum]) * 1e6
    t_it = np.array([f["mediana_t_itertools_s"] for f in con_enum]) * 1e6
    ax.plot(n_e, t_e, "^-", color=NARANJA, label="Enumeración secuencial propia (medido)")
    ax.plot(n_e, t_it, "v:", color="#a16207", label="Enumeración con itertools (referencia)")
    # curvas teóricas: se ajusta solo la constante c (mínimos cuadrados en escala log)
    ops_unrank = np.array([f["mediana_ops_unrank_teoricas"] for f in filas])
    c_u = math.exp(np.mean(np.log(t_unrank) - np.log(ops_unrank)))
    ax.plot(n, c_u * ops_unrank, color=AZUL, alpha=0.35, lw=6,
            label="Teórico unranking: c·(2n + n(n−1)/4)")
    medio = np.array([f["total_objetos"] for f in con_enum]) / 2
    validos = n_e >= 4
    c_e = math.exp(np.mean(np.log(t_e[validos]) - np.log(medio[validos])))
    n_teo = np.arange(1, n.max() + 1)
    total_teo = np.array([math.factorial(int(m)) if estructura == "permutaciones"
                          else math.comb(int(m), int(m) // 2) for m in n_teo], dtype=float)
    ax.plot(n_teo, c_e * total_teo / 2, color=NARANJA, alpha=0.35, lw=6,
            label="Teórico enumeración: c·N/2 (extrapolado)")
    ax.set_yscale("log")
    ax.set_ylim(top=max(t_e.max(), t_unrank.max()) * 1e4)
    ax.set_xlabel("n (tamaño del conjunto)")
    ax.set_xticks(range(int(n.min()), int(n.max()) + 1, 1 if n.max() <= 20 else 2))
    ax.set_ylabel("Tiempo por consulta (µs, escala log)")
    nombre = "permutaciones (N = n!)" if estructura == "permutaciones" else "combinaciones (N = C(n, ⌊n/2⌋))"
    ax.set_title(f"Tiempo para obtener el objeto de rango r, {nombre}\n"
                 f"mediana de {filas[0]['repeticiones']} rangos al azar por n", fontsize=10)
    ax.grid(True, which="both", alpha=0.3)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    return fig


def figura_uniformidad(detalle: list[dict], resumen: dict):
    filas = [f for f in detalle if f["caso"] == resumen["caso"]]
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar([f["rango"] for f in filas], [f["frecuencia"] for f in filas], color=AZUL, width=0.85,
           label="Frecuencia observada")
    esperado = resumen["esperado_por_objeto"]
    desv = math.sqrt(esperado * (1 - 1 / resumen["objetos"]))
    ax.axhline(esperado, color=NARANJA, lw=2, label=f"Esperado = {esperado:.1f}")
    ax.axhspan(esperado - 2 * desv, esperado + 2 * desv, color=NARANJA, alpha=0.15,
               label="Esperado ± 2 desviaciones")
    ax.set_ylim(esperado * 0.8, esperado * 1.2)
    ax.set_xlabel("Rango del objeto")
    ax.set_ylabel("Veces que salió")
    muestras = f"{resumen['muestras']:,}".replace(",", " ")
    ax.set_title(f"Muestreo por unranking, {resumen['caso']}: {muestras} muestras\n"
                 f"χ² = {resumen['chi2']:.1f} con {resumen['grados_libertad']} g.l., "
                 f"p = {resumen['valor_p']:.3f} → {resumen['decision']}", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    return fig


def guardar(fig, ruta: Path) -> None:
    fig.savefig(ruta, dpi=DPI)
    plt.close(fig)


def figura_arquitectura():
    """Diagrama de módulos: núcleo → experimentos / interfaz, con pruebas."""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")

    def caja(x, y, w, h, titulo, lineas, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.15",
                                    fc=color, ec="#1f2937", lw=1.2))
        ax.text(x + w / 2, y + h - 0.28, titulo, ha="center", va="top", fontsize=10.5, weight="bold")
        ax.text(x + w / 2, y + h - 0.72, "\n".join(lineas), ha="center", va="top", fontsize=7.8,
                family="monospace", linespacing=1.35)

    def flecha(x0, y0, x1, y1, texto=""):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#374151"))
        if texto and x0 == x1:  # flecha vertical: texto a la derecha
            ax.text(x0 + 0.12, (y0 + y1) / 2, texto, ha="left", va="center", fontsize=7.5, color="#374151")
        elif texto:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 0.12, texto, ha="center", fontsize=7.5, color="#374151")

    caja(3.3, 2.2, 3.4, 3.5, "nucleo/  (biblioteca estándar)",
         ["conteo.py", "permutaciones.py", "combinaciones.py", "subconjuntos.py  gray.py",
          "repeticion.py", "restricciones.py", "muestreo.py", "aplicaciones.py", "pasos.py"], "#dbeafe")
    caja(0.1, 3.0, 2.6, 2.2, "app.py · interfaz/", ["Streamlit + Plotly", "9 secciones", "estilo.py", "graficos.py"],
         "#dcfce7")
    caja(7.3, 3.0, 2.6, 2.2, "experimentos/", ["tiempos.py", "uniformidad.py", "figuras.py", "ejecutar_todo.py"],
         "#fef3c7")
    caja(3.3, 0.1, 3.4, 1.5, "tests/  (pytest + hypothesis)",
         ["validación · propiedades", "contraste: itertools, sympy"], "#fce7f3")
    caja(7.3, 0.4, 2.6, 1.6, "datos/  ·  figuras/", ["CSV", "PNG 300 dpi"], "#f3f4f6")
    caja(0.1, 0.4, 2.6, 1.6, "Usuario", ["navegador web", "sin escribir código"], "#f3f4f6")
    flecha(2.7, 4.1, 3.3, 4.1, "usa")
    flecha(7.3, 4.1, 6.7, 4.1, "usa")
    flecha(5.0, 1.6, 5.0, 2.2, "verifica")
    flecha(8.6, 3.0, 8.6, 2.0, "genera")
    flecha(1.4, 2.0, 1.4, 3.0, "interactúa")
    ax.set_title("Arquitectura del sistema", fontsize=12)
    fig.tight_layout()
    return fig
