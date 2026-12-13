"""Gráficos interactivos de la interfaz (Plotly)."""

from typing import Sequence

import plotly.graph_objects as go

from nucleo import gray, permutaciones
from nucleo.conteo import factorial

from .estilo import BORDE, GRIS, PRIMARIO, SERIES, TINTA, TINTA_2


def arbol_permutaciones(elementos: Sequence, objetivo: Sequence) -> go.Figure:
    """Árbol de decisiones de las permutaciones en orden lexicográfico.

    Cada nivel fija una posición; las hojas son las n! permutaciones en orden.
    Las hojas a la izquierda del camino resaltado son las que se cuentan en el
    rango: en el nivel i se saltan dᵢ subárboles de (n − 1 − i)! hojas.
    """
    base = sorted(elementos)
    n = len(base)
    hojas = list(permutaciones.generar(base))
    r_obj = permutaciones.rank(list(objetivo))
    # posición horizontal de cada prefijo = promedio de sus hojas
    pos: dict[tuple, float] = {}
    for nivel in range(n + 1):
        grupos: dict[tuple, list[int]] = {}
        for r, h in enumerate(hojas):
            grupos.setdefault(h[:nivel], []).append(r)
        for pref, rs in grupos.items():
            pos[pref] = sum(rs) / len(rs)
    camino = {tuple(objetivo[:i]) for i in range(n + 1)}

    fig = go.Figure()
    xs_gris, ys_gris, xs_cam, ys_cam = [], [], [], []
    for pref, x in pos.items():
        if not pref:
            continue
        padre = pref[:-1]
        en_camino = pref in camino
        destino = (xs_cam, ys_cam) if en_camino else (xs_gris, ys_gris)
        destino[0].extend([pos[padre], x, None])
        destino[1].extend([-(len(pref) - 1), -len(pref), None])
    fig.add_trace(go.Scatter(x=xs_gris, y=ys_gris, mode="lines", line=dict(color=BORDE, width=1.5),
                             hoverinfo="skip", showlegend=False))
    fig.add_trace(go.Scatter(x=xs_cam, y=ys_cam, mode="lines", line=dict(color=PRIMARIO, width=3),
                             hoverinfo="skip", showlegend=False))
    # nodos internos
    internos = [p for p in pos if 0 < len(p) < n]
    fig.add_trace(go.Scatter(
        x=[pos[p] for p in internos], y=[-len(p) for p in internos], mode="markers+text",
        text=[str(p[-1]) for p in internos], textposition="middle center",
        textfont=dict(color=[("white" if p in camino else TINTA) for p in internos], size=12),
        marker=dict(size=24, color=[(PRIMARIO if p in camino else "white") for p in internos],
                    line=dict(color=[(PRIMARIO if p in camino else GRIS) for p in internos], width=1.5)),
        hovertext=[f"prefijo {''.join(map(str, p))}: {factorial(n - len(p))} permutaciones" for p in internos],
        hoverinfo="text", showlegend=False))
    # hojas
    colores = [SERIES[1] if r < r_obj else (PRIMARIO if r == r_obj else GRIS) for r in range(len(hojas))]
    fig.add_trace(go.Scatter(
        x=list(range(len(hojas))), y=[-n] * len(hojas), mode="markers",
        marker=dict(size=13, color=colores, line=dict(color="white", width=2)),
        hovertext=[f"rango {r}: {''.join(map(str, h))}" for r, h in enumerate(hojas)],
        hoverinfo="text", showlegend=False))
    # etiquetas de las hojas (permutación y rango)
    for r, h in enumerate(hojas):
        fig.add_annotation(x=r, y=-n - 0.32, text="".join(map(str, h)), showarrow=False, textangle=-90 if n >= 4 else 0,
                           font=dict(size=11 if n >= 4 else 13, color=TINTA if r == r_obj else TINTA_2),
                           yanchor="top")
    # leyenda manual
    for color, nombre in ((SERIES[1], f"saltadas: {r_obj} permutaciones antes"), (PRIMARIO, f"objetivo: rango {r_obj}"),
                          (GRIS, "después")):
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(size=11, color=color), name=nombre))
    fig.add_trace(go.Scatter(x=[pos[()]], y=[0], mode="markers", marker=dict(size=12, color=TINTA),
                             hovertext=["inicio"], hoverinfo="text", showlegend=False))
    fig.update_layout(height=360 + 30 * n, xaxis=dict(visible=False), showlegend=True,
                      yaxis=dict(visible=False, range=[-n - (1.4 if n >= 4 else 0.9), 0.4]),
                      title=f"Árbol de decisiones: cada nivel fija una posición ({len(hojas)} hojas en orden)")
    return fig


_DIRECCIONES = [(2.0, 0.0), (0.0, 2.0), (0.95, 0.75), (4.6, 0.0)]


def _coordenadas(v: int, n: int) -> tuple[float, float]:
    x = sum(_DIRECCIONES[b][0] for b in range(n) if v >> b & 1)
    y = sum(_DIRECCIONES[b][1] for b in range(n) if v >> b & 1)
    return x, y


def hipercubo_gray(n: int, paso: int) -> go.Figure:
    """Hipercubo Qₙ (n ≤ 4) con el recorrido del código Gray hasta el paso dado."""
    total = 1 << n
    fig = go.Figure()
    xs, ys = [], []
    for v in range(total):
        for b in range(n):
            w = v ^ (1 << b)
            if w > v:
                (x1, y1), (x2, y2) = _coordenadas(v, n), _coordenadas(w, n)
                xs += [x1, x2, None]
                ys += [y1, y2, None]
    fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=BORDE, width=1.5),
                             hoverinfo="skip", showlegend=False))
    codigos = list(gray.generar(n))
    recorrido = codigos[:paso + 1]
    cx = [_coordenadas(c, n)[0] for c in recorrido]
    cy = [_coordenadas(c, n)[1] for c in recorrido]
    fig.add_trace(go.Scatter(x=cx, y=cy, mode="lines", line=dict(color=PRIMARIO, width=3.5),
                             hoverinfo="skip", name="recorrido Gray"))
    visitado = set(recorrido)
    fig.add_trace(go.Scatter(
        x=[_coordenadas(v, n)[0] for v in range(total)], y=[_coordenadas(v, n)[1] for v in range(total)],
        mode="markers+text", text=[gray.a_cadena(v, n) for v in range(total)], textposition="top center",
        textfont=dict(size=11, color=TINTA_2),
        marker=dict(size=14, color=[(SERIES[0] if v in visitado else "white") for v in range(total)],
                    line=dict(color=[(SERIES[0] if v in visitado else GRIS) for v in range(total)], width=1.5)),
        hovertext=[f"{gray.a_cadena(v, n)}: posición {gray.rank(v)} en el orden Gray" for v in range(total)],
        hoverinfo="text", showlegend=False))
    actual = recorrido[-1]
    ax, ay = _coordenadas(actual, n)
    fig.add_trace(go.Scatter(x=[ax], y=[ay], mode="markers", name=f"paso {paso}: {gray.a_cadena(actual, n)}",
                             marker=dict(size=24, color=SERIES[1], line=dict(color="white", width=2.5))))
    fig.update_layout(height=430, xaxis=dict(visible=False), yaxis=dict(visible=False, scaleanchor="x"),
                      title=f"Hipercubo Q{n}: cada arista une dos códigos que difieren en un bit")
    return fig


def codigo_barras(codigos: list[int], n: int, titulo: str) -> go.Figure:
    matriz = [[(c >> j) & 1 for c in codigos] for j in range(n)]
    fig = go.Figure(go.Heatmap(z=matriz, colorscale=[[0, "white"], [1, TINTA]], showscale=False, xgap=1, ygap=2,
                               y=[f"elemento {j + 1}" for j in range(n)],
                               hovertemplate="posición %{x}<br>%{y}: %{z}<extra></extra>"))
    fig.update_layout(title=titulo, height=90 + 26 * n, xaxis_title="posición en la lista",
                      yaxis=dict(autorange="reversed"))
    return fig


def posicion_en_lista(r: int, total: int) -> go.Figure:
    """Barra horizontal que ubica el rango r dentro de los N objetos."""
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[r], y=[""], orientation="h", marker_color=SERIES[1], name=f"{r:,} antes".replace(",", " "),
                         hovertemplate=f"{r} objetos antes<extra></extra>", marker_line_width=0))
    fig.add_trace(go.Bar(x=[max(total - r - 1, 0)], y=[""], orientation="h", marker_color=GRIS,
                         name=f"{total - r - 1:,} después".replace(",", " "), marker_line_width=0,
                         hovertemplate=f"{total - r - 1} objetos después<extra></extra>"))
    fig.add_trace(go.Scatter(x=[r], y=[""], mode="markers", name=f"rango {r:,}".replace(",", " "),
                             marker=dict(symbol="diamond", size=20, color=PRIMARIO, line=dict(color="white", width=2)),
                             hovertemplate=f"rango {r}<extra></extra>"))
    fig.update_layout(barmode="stack", height=130, margin=dict(l=10, r=10, t=34, b=10),
                      xaxis=dict(range=[0, total], showgrid=False), showlegend=True,
                      legend=dict(y=1.08, traceorder="normal"), bargap=0.45)
    return fig


def triangulo_pascal(n: int, usados: list[tuple[int, int]]) -> go.Figure:
    """Triángulo de Pascal hasta la fila n; se resaltan los C(a, b) que suma el ranking."""
    from nucleo.conteo import combinaciones as C
    xs, ys, textos, colores, bordes, hover = [], [], [], [], [], []
    marcados = set(usados)
    for fila in range(n + 1):
        for col in range(fila + 1):
            xs.append(col - fila / 2)
            ys.append(-fila)
            valor = C(fila, col)
            textos.append(str(valor))
            usado = (fila, col) in marcados
            colores.append(SERIES[1] if usado else "white")
            bordes.append(SERIES[1] if usado else BORDE)
            hover.append(f"C({fila}, {col}) = {valor}" + (" · se suma en el rango" if usado else ""))
    tam = 30 if n <= 8 else 24
    fig = go.Figure(go.Scatter(
        x=xs, y=ys, mode="markers+text", text=textos, textposition="middle center",
        textfont=dict(size=11 if n <= 8 else 9, color=TINTA),
        marker=dict(size=tam, color=colores, line=dict(color=bordes, width=1.5), symbol="square"),
        hovertext=hover, hoverinfo="text", showlegend=False))
    fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name="coeficientes sumados en el rango",
                             marker=dict(size=12, color=SERIES[1], symbol="square")))
    fig.update_layout(height=90 + 34 * (n + 1), xaxis=dict(visible=False), yaxis=dict(visible=False),
                      title="Triángulo de Pascal: los bloques saltados son coeficientes binomiales",
                      showlegend=True)
    return fig
