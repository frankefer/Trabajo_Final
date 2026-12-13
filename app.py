"""Interfaz del sistema: ranking, unranking y generación ordenada de objetos
combinatorios.

Ejecutar con:  streamlit run app.py
"""

import itertools
import time
from collections import Counter

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

from experimentos import figuras, tiempos, validacion
from nucleo import (aplicaciones, combinaciones, gray, muestreo, permutaciones, repeticion,
                    restricciones, subconjuntos)
from nucleo.conteo import Contador, combinaciones as C, factorial

st.set_page_config(page_title="Ranking y unranking combinatorio", layout="wide")

LIMITE_LISTA = 5000  # máximo de objetos que se listan en pantalla


# --- utilidades ---------------------------------------------------------------

def leer_elementos(texto: str) -> list:
    """Convierte 'A, B, C' o '1 2 3' en una lista sin repetidos."""
    partes = [p.strip() for p in texto.replace(";", ",").replace(" ", ",").split(",") if p.strip()]
    if all(p.lstrip("-").isdigit() for p in partes):
        valores = [int(p) for p in partes]
    else:
        valores = partes
    if len(set(valores)) != len(valores):
        raise ValueError("hay elementos repetidos en el conjunto")
    return sorted(valores)


def mostrar(objeto) -> str:
    if isinstance(objeto, tuple) and all(isinstance(x, str) and len(x) == 1 for x in objeto):
        return "".join(objeto)
    return "{" + ", ".join(map(str, objeto)) + "}" if isinstance(objeto, tuple) else str(objeto)


def tabla_lista(generador, total: int, limite: int = LIMITE_LISTA) -> pd.DataFrame:
    filas = []
    for r, objeto in enumerate(generador):
        if r >= limite:
            break
        filas.append({"rango": r, "objeto": mostrar(objeto)})
    if total > limite:
        st.caption(f"Se muestran los primeros {limite:,} de {total:,} objetos.".replace(",", " "))
    return pd.DataFrame(filas)


def numero(x: int) -> str:
    return f"{x:,}".replace(",", " ")


def con_errores(funcion):
    try:
        funcion()
    except ValueError as e:
        st.error(f"Dato no válido: {e}")


# --- páginas -------------------------------------------------------------------

def pagina_inicio():
    st.header("Ranking, unranking y generación ordenada de objetos combinatorios")
    st.markdown(
        """
Cada objeto combinatorio de una lista en **orden lexicográfico** tiene una posición, su **rango**
(contado desde 0). Este sistema calcula:

* **Ranking**: dado el objeto, su rango.
* **Unranking**: dado el rango, el objeto, sin recorrer la lista.
* **Generación ordenada**: la lista completa, en orden.

Use el menú de la izquierda para elegir la estructura.
"""
    )
    st.latex(r"\mathrm{rank}(\pi)=\sum_{i=0}^{n-1} d_i\,(n-1-i)! \qquad "
             r"\mathrm{rank}(a)=\sum_{i}\sum_{j=a_{i-1}+1}^{a_i-1}\binom{n-1-j}{k-1-i}")
    st.subheader("Casos de validación mínima")
    n_max = st.select_slider("Comprobar rank(unrank(r)) = r hasta n =", [6, 7, 8, 9, 10], 10,
                             help="Con n = 10 se revisan 3 628 800 permutaciones (unos 20 segundos).")
    if st.button("Ejecutar validación", type="primary"):
        with st.spinner(f"Comprobando rank(unrank(r)) = r para todos los rangos con n ≤ {n_max}…"):
            inicio = time.time()
            casos = validacion.casos(n_max)
        df = pd.DataFrame(casos).rename(columns={"caso": "Caso", "teorico": "Valor teórico",
                                                 "software": "Valor del software", "coincide": "¿Coincide?"})
        st.dataframe(df, hide_index=True, width="stretch")
        if all(c["coincide"] == "Sí" for c in casos):
            st.success(f"El software reproduce exactamente todos los casos ({time.time() - inicio:.1f} s).")
        else:
            st.error("Algún caso no coincide.")


def pagina_permutaciones():
    st.header("Permutaciones")
    st.markdown("Hay **n!** permutaciones de n elementos. El rango usa el **sistema factorial** "
                "(código de Lehmer): dᵢ = cuántos elementos aún no usados son menores que el de la posición i.")
    texto = st.text_input("Elementos del conjunto", "A, B, C")

    def contenido():
        elementos = leer_elementos(texto)
        n = len(elementos)
        st.metric("Total de permutaciones (n!)", numero(factorial(n)))
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Ranking")
            objeto = st.text_input("Permutación (separe con comas o escriba las letras juntas)",
                                   ", ".join(map(str, permutaciones.unrank(min(4, factorial(n) - 1), elementos)))
                                   if n else "")
            if all(isinstance(e, str) and len(e) == 1 for e in elementos) and "," not in objeto:
                perm = [c for c in objeto.replace(" ", "")]
            else:
                perm = [int(p) if isinstance(elementos[0], int) else p
                        for p in objeto.replace(" ", "").split(",") if p]
            if sorted(perm) != elementos:
                raise ValueError("la permutación debe usar exactamente los elementos del conjunto")
            contador = Contador()
            r = permutaciones.rank(perm, contador)
            st.success(f"rank = **{numero(r)}**")
            d = permutaciones.codigo_lehmer(perm)
            pasos = " + ".join(f"{di}·{n - 1 - i}!" for i, di in enumerate(d))
            st.caption(f"Código de Lehmer {d} → {pasos} = {r}  ·  {contador.ops} operaciones contadas")
        with col2:
            st.subheader("Unranking")
            r = st.number_input("Rango", 0, max(factorial(n) - 1, 0), min(4, factorial(n) - 1))
            contador = Contador()
            st.success(f"unrank = **{mostrar(permutaciones.unrank(int(r), elementos, contador))}**")
            st.caption(f"{contador.ops} operaciones contadas")
        with st.expander("Ver la lista ordenada"):
            st.dataframe(tabla_lista(permutaciones.generar(elementos), factorial(n)), hide_index=True)

    con_errores(contenido)


def pagina_combinaciones():
    st.header("Combinaciones")
    st.markdown("Hay **C(n, k) = n! / (k!(n−k)!)** combinaciones. El rango usa el **sistema combinatorio**.")
    texto = st.text_input("Elementos del conjunto", "1, 2, 3, 4, 5, 6")

    def contenido():
        elementos = leer_elementos(texto)
        n = len(elementos)
        k = st.slider("k (tamaño de cada combinación)", 0, n, min(3, n))
        total = C(n, k)
        st.metric("Total de combinaciones C(n, k)", numero(total))
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Ranking")
            valor_inicial = ", ".join(map(str, elementos[1:2] + elementos[3:5])) if n >= 5 and k == 3 else \
                ", ".join(map(str, elementos[:k]))
            objeto = st.text_input("Combinación (separe con comas)", valor_inicial)
            comb = [int(p) if isinstance(elementos[0], int) else p
                    for p in objeto.replace(" ", "").split(",") if p] if n else []
            if len(comb) != k:
                raise ValueError(f"la combinación debe tener {k} elementos")
            st.success(f"rank = **{numero(combinaciones.rank(comb, elementos))}**")
        with col2:
            st.subheader("Unranking")
            r = st.number_input("Rango", 0, max(total - 1, 0), min(13, total - 1))
            st.success(f"unrank = **{mostrar(combinaciones.unrank(int(r), elementos, k))}**")
        with st.expander("Ver la lista ordenada"):
            st.dataframe(tabla_lista(combinaciones.generar(elementos, k), total), hide_index=True)

    con_errores(contenido)


def pagina_subconjuntos_gray():
    st.header("Subconjuntos y código Gray")
    st.markdown("Hay **2ⁿ** subconjuntos. En orden binario el rango es el número cuyos bits marcan los "
                "elementos. En el **código Gray**, g(i) = i ⊕ ⌊i/2⌋, cada subconjunto difiere del anterior "
                "en un solo elemento.")
    n = st.slider("n (elementos del conjunto {1, …, n})", 1, 10, 4)
    elementos = list(range(1, n + 1))
    filas = []
    for i in range(1 << n):
        g = gray.codigo(i)
        filas.append({"posición": i, "binario": gray.a_cadena(i, n),
                      "subconjunto (binario)": mostrar(subconjuntos.unrank(i, elementos)),
                      "código Gray": gray.a_cadena(g, n),
                      "subconjunto (Gray)": mostrar(tuple(x for j, x in enumerate(elementos) if g >> j & 1)),
                      "rank_gray(código)": gray.rank(g)})
    st.dataframe(pd.DataFrame(filas), hide_index=True, height=300)

    st.subheader("«Código de barras»: binario frente a Gray")
    col1, col2 = st.columns(2)
    for col, nombre, codigos in ((col1, "Orden binario", range(1 << n)),
                                 (col2, "Orden Gray", list(gray.generar(n)))):
        matriz = [[(c >> j) & 1 for c in codigos] for j in range(n)]
        cambios = sum(abs(fila[t + 1] - fila[t]) for fila in matriz for t in range(len(fila) - 1))
        fig = go.Figure(go.Heatmap(z=matriz, colorscale=[[0, "white"], [1, "black"]], showscale=False,
                                   y=[f"elemento {j + 1}" for j in range(n)]))
        fig.update_layout(title=f"{nombre}: {cambios} cambios", height=260, margin=dict(l=10, r=10, t=40, b=10),
                          xaxis_title="posición")
        col.plotly_chart(fig, width="stretch")

    st.subheader("Recorrido del hipercubo Q₄")
    st.pyplot(figuras.figura_gray_hipercubo(4))

    st.subheader("Calculadora")
    i = st.number_input("Posición i", 0, (1 << n) - 1, 5)
    g = gray.codigo(int(i))
    st.success(f"g({int(i)}) = {int(i)} ⊕ {int(i) >> 1} = **{gray.a_cadena(g, n)}** (decimal {g}); "
               f"rank_gray({gray.a_cadena(g, n)}) = {gray.rank(g)}")


def pagina_repeticion():
    st.header("Permutaciones y combinaciones con repetición")
    texto = st.text_input("Símbolos o tipos", "A, B, C")

    def contenido():
        simbolos = leer_elementos(texto)
        n = len(simbolos)
        k = st.slider("k (longitud o tamaño)", 0, 8, 2)
        col1, col2 = st.columns(2)
        with col1:
            total = n ** k
            st.subheader("Permutaciones con repetición")
            st.metric("Total nᵏ", numero(total))
            st.caption("El rango es el número escrito en base n.")
            r = st.number_input("Rango", 0, max(total - 1, 0), 0, key="pr")
            palabra = repeticion.unrank_permutacion(int(r), simbolos, k)
            st.success(f"unrank = **{mostrar(palabra)}**  ·  rank de vuelta = "
                       f"{repeticion.rank_permutacion(palabra, simbolos)}")
            with st.expander("Ver la lista"):
                st.dataframe(tabla_lista(repeticion.generar_permutaciones(simbolos, k), total), hide_index=True)
        with col2:
            total = C(n + k - 1, k) if n else 0
            st.subheader("Combinaciones con repetición")
            st.metric("Total C(n + k − 1, k)", numero(total))
            st.caption("Biyección de estrellas y barras: bᵢ = aᵢ + i.")
            if total:
                r = st.number_input("Rango", 0, total - 1, 0, key="cr")
                multi = repeticion.unrank_combinacion(int(r), simbolos, k)
                st.success(f"unrank = **{mostrar(multi)}**  ·  rank de vuelta = "
                           f"{repeticion.rank_combinacion(multi, simbolos)}")
                with st.expander("Ver la lista"):
                    st.dataframe(tabla_lista(repeticion.generar_combinaciones(simbolos, k), total), hide_index=True)

    con_errores(contenido)


def pagina_restricciones():
    st.header("Generación con restricciones")
    st.subheader("Subconjuntos sin números consecutivos")
    st.markdown("Con bᵢ = aᵢ − (i − 1) cada subconjunto sin consecutivos de {1, …, n} corresponde a una "
                "combinación de {1, …, n − k + 1}. Por eso hay **C(n − k + 1, k)**.")
    col1, col2 = st.columns(2)
    n = col1.slider("n", 1, 25, 10)
    k = col2.slider("k", 0, (n + 1) // 2, min(3, (n + 1) // 2))
    total = restricciones.total_sin_consecutivos(n, k)
    lista = list(itertools.islice(restricciones.generar_sin_consecutivos(n, k), LIMITE_LISTA))
    st.metric("Total C(n − k + 1, k)", numero(total))
    st.caption(f"Contraste por fuerza bruta: de las C({n}, {k}) = {numero(C(n, k))} combinaciones, "
               + (f"{sum(1 for c in combinaciones.generar(range(1, n + 1), k) if all(c[i + 1] - c[i] > 1 for i in range(k - 1)))} "
                  "no tienen consecutivos." if C(n, k) <= 200_000 else "son demasiadas para contarlas aquí."))
    st.dataframe(pd.DataFrame({"rango": range(len(lista)), "subconjunto": [mostrar(s) for s in lista]}),
                 hide_index=True, height=220)

    st.subheader("Selección con mínimo por grupo")
    st.markdown("Ejemplo: elegir k preguntas con al menos un mínimo de cada tema. Se cuenta sumando "
                "Π C(nᵢ, xᵢ) sobre cada reparto con xᵢ ≥ mᵢ (principios de adición y multiplicación).")
    datos = st.data_editor(pd.DataFrame({"grupo": ["Lógica", "Conjuntos", "Conteo"],
                                         "elementos": [4, 3, 5], "mínimo": [1, 1, 2]}),
                           num_rows="dynamic", hide_index=True)
    k2 = st.slider("k (total a elegir)", 0, int(datos["elementos"].sum()), 5)

    def contenido():
        grupos = {str(f.grupo): [f"{str(f.grupo)} {j + 1}" for j in range(int(f.elementos))]
                  for f in datos.itertuples()}
        minimos = {str(f.grupo): int(f[3]) for f in datos.itertuples()}
        total = restricciones.total_con_minimos(grupos, k2, minimos)
        st.metric("Selecciones posibles", numero(total))
        if total:
            r = st.number_input("Rango de la selección", 0, total - 1, 0)
            sel = restricciones.unrank_con_minimos(int(r), grupos, k2, minimos)
            st.success(" · ".join(f"{g}: {', '.join(v) or '—'}" for g, v in sel.items()))

    con_errores(contenido)


def pagina_muestreo():
    st.header("Muestreo uniforme por unranking")
    st.markdown("Se sortea un rango uniforme en {0, …, N − 1} y se aplica unrank. Como unrank es biyectiva, "
                "cada objeto tiene probabilidad 1/N. La **prueba χ²** comprueba si las frecuencias son uniformes.")
    col1, col2, col3 = st.columns(3)
    estructura = col1.selectbox("Estructura", ["Permutaciones de n", "Combinaciones C(n, k)",
                                               "Sin consecutivos (n, k)"])
    n = col2.slider("n", 2, 8, 5)
    k = col3.slider("k", 1, n, min(3, n)) if estructura != "Permutaciones de n" else None
    col4, col5 = st.columns(2)
    muestras = col4.select_slider("Muestras", [1_000, 10_000, 100_000], 100_000)
    semilla = col5.number_input("Semilla", 0, 10**9, 2026)

    def contenido():
        if estructura == "Permutaciones de n":
            total, f = factorial(n), (lambda r: permutaciones.unrank(r, range(1, n + 1)))
        elif estructura == "Combinaciones C(n, k)":
            total, f = C(n, k), (lambda r: combinaciones.unrank(r, range(1, n + 1), k))
        else:
            total = restricciones.total_sin_consecutivos(n, k)
            f = lambda r: restricciones.unrank_sin_consecutivos(r, n, k)
        if total < 2:
            raise ValueError("hay menos de dos objetos; elija otros valores de n y k")
        if st.button("Muestrear", type="primary"):
            objetos = muestreo.muestrear(total, f, muestras, int(semilla))
            conteo = Counter(objetos)
            frec = [conteo.get(f(r), 0) for r in range(total)]
            esperado = muestras / total
            chi2, p = stats.chisquare(frec)
            fig = go.Figure(go.Bar(x=list(range(total)), y=frec, name="observado",
                                   hovertext=[mostrar(f(r)) for r in range(total)]))
            fig.add_hline(y=esperado, line_color="#ea580c", annotation_text=f"esperado = {esperado:.1f}")
            fig.update_layout(xaxis_title="rango", yaxis_title="frecuencia", height=380)
            st.plotly_chart(fig, width="stretch")
            decision = "no se rechaza" if p > 0.05 else "se rechaza"
            st.info(f"χ² = {chi2:.1f} con {total - 1} grados de libertad, p = {p:.3f} → "
                    f"**{decision}** la uniformidad (nivel 0,05).")
            st.caption("Primeros objetos obtenidos: " + ", ".join(mostrar(o) for o in objetos[:10]))

    con_errores(contenido)


def pagina_aplicaciones():
    st.header("Aplicaciones")
    pest1, pest2 = st.tabs(["Variantes de examen", "Contraseñas"])
    with pest1:
        st.markdown("Se eligen kₜ preguntas de cada tema y luego se ordenan: hay **Π C(nₜ, kₜ) · K!** "
                    "variantes. Cada número de variante da un examen distinto (unranking en base mixta).")
        banco = st.data_editor(pd.DataFrame({
            "tema": ["Lógica", "Conjuntos", "Conteo"],
            "preguntas (separadas por ;)": ["L1; L2; L3; L4", "C1; C2; C3", "K1; K2; K3; K4; K5"],
            "elegir": [2, 1, 2]}), num_rows="dynamic", hide_index=True)
        ordenar = st.checkbox("Cambiar también el orden de las preguntas", True)

        def contenido():
            b = {str(f.tema): [q.strip() for q in str(f[2]).split(";") if q.strip()] for f in banco.itertuples()}
            k = {str(f.tema): int(f.elegir) for f in banco.itertuples()}
            for t in b:
                if k[t] > len(b[t]) or k[t] < 0:
                    raise ValueError(f"en «{t}» no se pueden elegir {k[t]} de {len(b[t])} preguntas")
            total = aplicaciones.total_variantes(b, k, ordenar)
            st.metric("Variantes distintas", numero(total))
            cuantas = st.slider("Variantes a generar", 1, min(10, total), min(4, total))
            semilla = st.number_input("Semilla", 0, 10**9, 7, key="sem_exam")
            rangos = muestreo.muestrear_sin_reemplazo(total, lambda r: r, cuantas, int(semilla))
            filas = [{"variante n.º": r, "preguntas": " · ".join(aplicaciones.variante(r, b, k, ordenar))}
                     for r in rangos]
            df = pd.DataFrame(filas)
            st.dataframe(df, hide_index=True, width="stretch")
            st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), "variantes.csv")

        con_errores(contenido)
    with pest2:
        st.markdown("Una contraseña de longitud L sobre A símbolos es una permutación con repetición: "
                    "hay **A^L** posibles.")
        tipos = st.multiselect("Tipos de símbolos", list(aplicaciones.ALFABETOS), ["minúsculas", "dígitos"])
        longitud = st.slider("Longitud", 1, 20, 8)
        velocidad = st.select_slider("Intentos por segundo del atacante",
                                     [1e3, 1e6, 1e9, 1e10, 1e12], 1e10, format_func=lambda v: f"{v:.0e}")
        alfabeto = "".join(sorted(set("".join(aplicaciones.ALFABETOS[t] for t in tipos))))
        if alfabeto:
            espacio = aplicaciones.espacio_contrasenas(len(alfabeto), longitud)
            segundos = aplicaciones.tiempo_fuerza_bruta(espacio, velocidad)
            c1, c2, c3 = st.columns(3)
            c1.metric("Tamaño del alfabeto A", len(alfabeto))
            c2.metric("Espacio A^L", f"{espacio:.3e}")
            c3.metric("Tiempo promedio de fuerza bruta", _duracion(segundos))
            r = st.number_input("Rango de la contraseña", 0, espacio - 1, espacio // 3)
            st.success(f"unrank = `{aplicaciones.contrasena(int(r), alfabeto, longitud)}`")
            fig = go.Figure(go.Scatter(x=list(range(1, 21)),
                                       y=[aplicaciones.tiempo_fuerza_bruta(len(alfabeto) ** L, velocidad) / 31_557_600
                                          for L in range(1, 21)], mode="lines+markers"))
            fig.update_layout(yaxis_type="log", xaxis_title="longitud L", yaxis_title="años (escala log)",
                              title="Tiempo de fuerza bruta según la longitud", height=350)
            st.plotly_chart(fig, width="stretch")
        else:
            st.warning("Elija al menos un tipo de símbolo.")


def _duracion(segundos: float) -> str:
    for nombre, s in (("años", 31_557_600), ("días", 86_400), ("horas", 3_600), ("minutos", 60)):
        if segundos >= s:
            return f"{segundos / s:,.1f} {nombre}".replace(",", " ")
    return f"{segundos:.3f} s"


def pagina_experimentos():
    st.header("Experimento: unranking frente a enumeración")
    st.markdown("**Hipótesis:** el unranking directo responde en tiempo polinomial en n, mientras que la "
                "enumeración secuencial crece con el número de objetos N. Líneas base: `itertools` y `sympy`.")
    col1, col2, col3 = st.columns(3)
    estructura = col1.radio("Estructura", ["permutaciones", "combinaciones"])
    reps = col2.slider("Repeticiones por n", 5, 30, 10)
    n_enum = col3.slider("n máximo para enumerar", 5, 9 if estructura == "permutaciones" else 20,
                         8 if estructura == "permutaciones" else 16)
    if st.button("Ejecutar experimento", type="primary"):
        with st.spinner("Midiendo…"):
            if estructura == "permutaciones":
                filas = tiempos.medir_permutaciones(20, n_enum, reps)
            else:
                filas = tiempos.medir_combinaciones(30, n_enum, reps)
            resumen = tiempos.resumir(filas)
        df = pd.DataFrame(resumen)
        fig = go.Figure()
        series = [("mediana_t_unrank_s", "Unranking propio"), ("mediana_t_sympy_s", "sympy unrank_lex"),
                  ("mediana_t_enumeracion_s", "Enumeración propia"), ("mediana_t_itertools_s", "itertools")]
        for col, nombre in series:
            if col in df:
                d = df.dropna(subset=[col])
                fig.add_trace(go.Scatter(x=d["n"], y=d[col] * 1e6, mode="lines+markers", name=nombre))
        fig.update_layout(yaxis_type="log", xaxis_title="n", yaxis_title="µs por consulta (escala log)",
                          height=450)
        st.plotly_chart(fig, width="stretch")
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=df["n"], y=df["mediana_ops_unrank"], mode="markers", name="operaciones medidas"))
        fig2.add_trace(go.Scatter(x=df["n"], y=df["mediana_ops_unrank_teoricas"], mode="lines",
                                  name="valor teórico" if estructura == "permutaciones" else "cota teórica (n)"))
        fig2.update_layout(title="Conteo de operaciones del unranking", xaxis_title="n", yaxis_title="operaciones",
                           height=350)
        st.plotly_chart(fig2, width="stretch")
        st.download_button("Descargar datos (CSV)", pd.DataFrame(filas).to_csv(index=False).encode("utf-8"),
                           f"tiempos_{estructura}.csv")
    st.divider()
    st.caption("Para regenerar todas las tablas y figuras del artículo y del póster: "
               "`python -m experimentos.ejecutar_todo`")
    carpeta = figuras_carpeta()
    if carpeta:
        st.subheader("Figuras generadas")
        for ruta in carpeta:
            st.image(str(ruta), caption=ruta.name)


def figuras_carpeta():
    from experimentos.comun import FIGURAS
    return sorted(FIGURAS.glob("*.png")) if FIGURAS.exists() else []


PAGINAS = {
    "Inicio y validación": pagina_inicio,
    "Permutaciones": pagina_permutaciones,
    "Combinaciones": pagina_combinaciones,
    "Subconjuntos y código Gray": pagina_subconjuntos_gray,
    "Con repetición": pagina_repeticion,
    "Con restricciones": pagina_restricciones,
    "Muestreo uniforme": pagina_muestreo,
    "Aplicaciones": pagina_aplicaciones,
    "Experimentos": pagina_experimentos,
}

eleccion = st.sidebar.radio("Menú", list(PAGINAS))
PAGINAS[eleccion]()
