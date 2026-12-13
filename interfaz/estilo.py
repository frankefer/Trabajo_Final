"""Estilo visual común: hoja de estilos, plantilla de Plotly y tarjetas.

La paleta categórica es fija (siempre el mismo orden) y se validó para
daltonismo; el color acompaña a la serie, nunca a su posición.
"""

import html

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

TINTA = "#191919"
TINTA_2 = "#5b6270"
BORDE = "#e3e6eb"
SUPERFICIE_2 = "#f5f7fa"
PRIMARIO = "#1e40af"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # azul, naranja, aguamarina, amarillo
GRIS = "#c4c9d2"

CSS = f"""
<style>
.block-container {{ padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1240px; }}
h1, h2, h3 {{ letter-spacing: -0.01em; }}
.rc-cabecera {{ border-bottom: 1px solid {BORDE}; padding-bottom: .7rem; margin-bottom: 1.1rem; }}
.rc-cabecera .rc-etiqueta {{ font-size: .78rem; font-weight: 600; letter-spacing: .08em;
    text-transform: uppercase; color: {TINTA_2}; }}
.rc-cabecera h1 {{ font-size: 2.05rem; font-weight: 700; margin: .1rem 0 .25rem; padding: 0; color: {TINTA}; }}
.rc-cabecera p {{ color: {TINTA_2}; margin: 0; font-size: 1.02rem; max-width: 60rem; }}
.rc-tarjeta {{ border: 1px solid {BORDE}; border-radius: 10px; padding: .9rem 1.05rem; background: #fff;
    min-height: 8.4rem; }}
.rc-tarjeta .rc-titulo {{ font-weight: 650; color: {TINTA}; margin-bottom: .25rem; }}
.rc-tarjeta .rc-texto {{ color: {TINTA_2}; font-size: .92rem; line-height: 1.4; }}
.rc-resultado {{ border: 1px solid {BORDE}; border-left: 4px solid {PRIMARIO}; border-radius: 8px;
    padding: .7rem 1rem; background: #fff; margin: .35rem 0 .6rem; }}
.rc-resultado .rc-etiqueta {{ font-size: .8rem; color: {TINTA_2}; }}
.rc-resultado .rc-valor {{ font-size: 1.65rem; font-weight: 700; color: {TINTA};
    font-variant-numeric: tabular-nums; word-break: break-all; }}
.rc-resultado .rc-detalle {{ font-size: .85rem; color: {TINTA_2}; margin-top: .15rem; }}
.rc-cifra {{ margin-bottom: .6rem; border: 1px solid {BORDE}; border-radius: 10px; padding: .8rem 1rem; background: #fff; }}
.rc-cifra .rc-valor {{ font-size: 1.9rem; font-weight: 700; color: {TINTA}; line-height: 1.15; }}
.rc-cifra .rc-etiqueta {{ font-size: .86rem; color: {TINTA_2}; }}
.rc-formula {{ border: 1px solid {BORDE}; border-radius: 10px; padding: .3rem .8rem; background: #fff; }}
div[data-testid="stMetric"] {{ border: 1px solid {BORDE}; border-radius: 10px; padding: .6rem .9rem; background: #fff; }}
section[data-testid="stSidebar"] .rc-marca {{ font-weight: 750; font-size: 1.25rem; color: {TINTA}; margin-bottom: 0; }}
section[data-testid="stSidebar"] .rc-sub {{ color: {TINTA_2}; font-size: .85rem; margin-bottom: .6rem; }}
.rc-pie {{ color: {TINTA_2}; font-size: .78rem; border-top: 1px solid {BORDE}; padding-top: .6rem; margin-top: 1rem; }}
</style>
"""


def aplicar() -> None:
    """Inyecta la hoja de estilos y fija la plantilla de los gráficos."""
    st.markdown(CSS, unsafe_allow_html=True)
    plantilla = go.layout.Template(pio.templates["plotly_white"])
    plantilla.layout.update(
        font=dict(family="Source Sans Pro, Source Sans 3, Segoe UI, sans-serif", size=13, color=TINTA),
        colorway=SERIES, paper_bgcolor="white", plot_bgcolor="white",
        title=dict(font=dict(size=15, color=TINTA), x=0, xanchor="left", y=0.98, yanchor="top"),
        margin=dict(l=10, r=10, t=86, b=10),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="left", x=0, font=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor="white", bordercolor=BORDE, font=dict(color=TINTA)),
    )
    plantilla.layout.xaxis.update(gridcolor="#eceff3", linecolor=BORDE, zerolinecolor=BORDE,
                                  tickfont=dict(color=TINTA_2), title=dict(font=dict(color=TINTA_2)))
    plantilla.layout.yaxis.update(gridcolor="#eceff3", linecolor=BORDE, zerolinecolor=BORDE,
                                  tickfont=dict(color=TINTA_2), title=dict(font=dict(color=TINTA_2)))
    pio.templates["rankcomb"] = plantilla
    pio.templates.default = "rankcomb"


def _e(texto) -> str:
    return html.escape(str(texto))


def cabecera(titulo: str, descripcion: str, etiqueta: str = "") -> None:
    st.markdown(f'<div class="rc-cabecera"><div class="rc-etiqueta">{_e(etiqueta)}</div>'
                f'<h1>{_e(titulo)}</h1><p>{descripcion}</p></div>', unsafe_allow_html=True)


def resultado(etiqueta: str, valor, detalle: str = "") -> None:
    """Tarjeta con el resultado principal de un cálculo."""
    extra = f'<div class="rc-detalle">{_e(detalle)}</div>' if detalle else ""
    st.markdown(f'<div class="rc-resultado"><div class="rc-etiqueta">{_e(etiqueta)}</div>'
                f'<div class="rc-valor">{_e(valor)}</div>{extra}</div>', unsafe_allow_html=True)


def tarjeta(titulo: str, texto: str) -> None:
    st.markdown(f'<div class="rc-tarjeta"><div class="rc-titulo">{_e(titulo)}</div>'
                f'<div class="rc-texto">{_e(texto)}</div></div>', unsafe_allow_html=True)


def cifra(valor: str, etiqueta: str) -> None:
    st.markdown(f'<div class="rc-cifra"><div class="rc-valor">{_e(valor)}</div>'
                f'<div class="rc-etiqueta">{_e(etiqueta)}</div></div>', unsafe_allow_html=True)
