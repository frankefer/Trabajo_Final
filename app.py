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
from interfaz import estilo, graficos
from interfaz.estilo import cabecera, cifra, resultado, tarjeta
from nucleo import (aplicaciones, combinaciones, gray, muestreo, pasos, permutaciones, repeticion,
                    restricciones, subconjuntos)
from nucleo.conteo import Contador, combinaciones as C, factorial

st.set_page_config(page_title="RankComb · Ranking y unranking combinatorio", layout="wide",
                   initial_sidebar_state="expanded")
estilo.aplicar()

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


_SUPER = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def notacion(x: float) -> str:
    """Número legible: con espacios hasta 10¹², en notación científica desde ahí."""
    if abs(x) < 1e12:
        return numero(round(x)) if float(x).is_integer() or abs(x) >= 100 else f"{x:.1f}".replace(".", ",")
    mantisa, exponente = f"{x:.2e}".split("e")
    return f"{mantisa.replace('.', ',')} × 10{str(int(exponente)).translate(_SUPER)}"


def entrada_rango(etiqueta: str, total: int, defecto: int = 0, key: str | None = None) -> int:
    """Campo para escribir un rango entre 0 y total − 1.

    El navegador solo maneja enteros exactos hasta 2⁵³ − 1; para listas más
    grandes (por ejemplo 20! permutaciones) se usa un cuadro de texto.
    """
    maximo = max(total - 1, 0)
    defecto = max(0, min(defecto, maximo))
    if maximo < 2 ** 53:
        return int(st.number_input(etiqueta, 0, maximo, defecto, key=key))
    texto = st.text_input(f"{etiqueta} (de 0 a {numero(maximo)})", str(defecto), key=key)
    limpio = texto.replace(" ", "").replace(".", "").replace(",", "")
    if not limpio.isdigit():
        raise ValueError("el rango debe ser un número entero no negativo")
    r = int(limpio)
    if r > maximo:
        raise ValueError(f"el rango debe estar entre 0 y {numero(maximo)}")
    return r


def con_errores(funcion):
    try:
        funcion()
    except ValueError as e:
        st.error(f"Dato no válido: {e}")


def tabla_vecinos(r: int, total: int, f, ancho: int = 3) -> pd.DataFrame:
    """Objetos que rodean al rango r en la lista ordenada."""
    filas = []
    for t in range(max(0, r - ancho), min(total, r + ancho + 1)):
        filas.append({"posición": "este" if t == r else f"{t - r:+d}", "rango": numero(t), "objeto": mostrar(f(t))})
    return pd.DataFrame(filas)


def _medir(funcion, veces: int) -> float:
    """Mejor promedio de 5 lotes, en segundos por llamada."""
    mejor = float("inf")
    for _ in range(5):
        inicio = time.perf_counter()
        for _ in range(veces):
            funcion()
        mejor = min(mejor, (time.perf_counter() - inicio) / veces)
    return mejor


def _tiempo(segundos: float) -> str:
    if segundos < 1e-3:
        return f"{segundos * 1e6:.1f} µs".replace(".", ",")
    if segundos < 1:
        return f"{segundos * 1e3:.1f} ms".replace(".", ",")
    return _duracion(segundos)


# --- páginas -------------------------------------------------------------------

@st.cache_data(show_spinner=False)
def _casos_validacion(n_max: int) -> list[dict]:
    """La validación exhaustiva solo se calcula una vez por cada n."""
    return validacion.casos(n_max)


def pagina_inicio():
    cabecera("Ranking, unranking y generación ordenada de objetos combinatorios",
             "Cada objeto de una lista en orden lexicográfico tiene una posición, su <b>rango</b>, contada desde 0. "
             "El sistema calcula el rango de un objeto, el objeto de un rango dado sin recorrer la lista y la "
             "lista completa en orden.")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        cifra("7", "familias de objetos combinatorios")
    with c2:
        cifra("2,4 × 10¹⁸", "permutaciones con n = 20, resueltas en microsegundos")
    with c3:
        cifra("3 / 3", "casos de validación mínima reproducidos")
    with c4:
        cifra("0", "librerías externas en el núcleo matemático")

    st.subheader("Qué puede hacer en cada sección")
    secciones = [
        ("Permutaciones", "Rank y unrank por el sistema factorial, desarrollo paso a paso y árbol de decisiones."),
        ("Combinaciones", "Rank y unrank por el sistema combinatorio, con el triángulo de Pascal resaltado."),
        ("Subconjuntos y código Gray", "Orden binario y Gray, «código de barras» y recorrido del hipercubo."),
        ("Con repetición", "Palabras de longitud k (nᵏ) y multiconjuntos (estrellas y barras)."),
        ("Con restricciones", "Subconjuntos sin números consecutivos y selecciones con mínimo por grupo."),
        ("Muestreo uniforme", "Muestras al azar por unranking y prueba χ² de uniformidad."),
        ("Aplicaciones", "Variantes de examen y espacio de contraseñas frente a la fuerza bruta."),
        ("Experimentos", "Tiempo de unranking frente a enumeración, con líneas base de itertools y SymPy."),
    ]
    for fila in (secciones[:4], secciones[4:]):
        for col, (titulo, texto) in zip(st.columns(4), fila):
            with col:
                tarjeta(titulo, texto)
        st.write("")

    st.subheader("Fundamento matemático")
    f1, f2 = st.columns(2)
    with f1:
        st.markdown("**Permutaciones: sistema factorial.** dᵢ = elementos aún no usados menores que πᵢ.")
        st.latex(r"\operatorname{rank}(\pi)=\sum_{i=0}^{n-1} d_i\,(n-1-i)!")
        st.latex(r"\operatorname{rank}(\text{CAB}) = 2\cdot 2! + 0\cdot 1! + 0\cdot 0! = 4")
    with f2:
        st.markdown("**Combinaciones: sistema combinatorio.** Se suman los bloques que aparecen antes.")
        st.latex(r"\operatorname{rank}(a)=\sum_{i}\sum_{j=a_{i-1}+1}^{a_i-1}\binom{n-1-j}{k-1-i}")
        st.latex(r"\operatorname{rank}(\{2,4,5\}) = \binom{5}{2}+\binom{3}{1} = 13")

    st.subheader("Casos de validación mínima")
    st.caption("Rango de CAB entre las permutaciones de ABC, rango de "
               "{2, 4, 5} entre las 3-combinaciones de {1, …, 6} y rank(unrank(r)) = r para todos los rangos.")
    n_max = st.select_slider("Comprobar rank(unrank(r)) = r hasta n =", [6, 7, 8, 9, 10], 8,
                             help="Con n = 8 la comprobación es inmediata (46 234 permutaciones). Con n = 9 tarda "
                                  "unos 2 segundos y con n = 10 unos 20 (3 628 800 permutaciones). Cada resultado "
                                  "se guarda, así que repetir la misma comprobación es instantáneo.")
    if st.button("Ejecutar validación", type="primary"):
        with st.spinner(f"Comprobando rank(unrank(r)) = r para todos los rangos con n ≤ {n_max}…"):
            inicio = time.time()
            casos = _casos_validacion(n_max)
        v1, v2, v3 = st.columns(3)
        with v1:
            resultado("rank(CAB) entre las permutaciones de ABC", permutaciones.rank("CAB"), "valor teórico: 4")
        with v2:
            resultado("rank({2, 4, 5}) entre las 3-combinaciones", combinaciones.rank([2, 4, 5], range(1, 7)),
                      "valor teórico: 13")
        with v3:
            ok = all(c["coincide"] == "Sí" for c in casos)
            resultado(f"rank(unrank(r)) = r, n ≤ {n_max}", "se cumple" if ok else "falla",
                      "para todos los rangos de permutaciones y combinaciones")
        df = pd.DataFrame(casos).rename(columns={"caso": "Caso", "teorico": "Valor teórico",
                                                 "software": "Valor del software", "coincide": "¿Coincide?"})
        st.dataframe(df, hide_index=True, width="stretch")
        if all(c["coincide"] == "Sí" for c in casos):
            st.success(f"El software reproduce exactamente todos los casos ({time.time() - inicio:.1f} s).")
        else:
            st.error("Algún caso no coincide.")


def _leer_permutacion(objeto: str, elementos: list) -> list:
    if all(isinstance(e, str) and len(e) == 1 for e in elementos) and "," not in objeto:
        return [c for c in objeto.replace(" ", "")]
    return [int(p) if isinstance(elementos[0], int) else p for p in objeto.replace(" ", "").split(",") if p]


def pagina_permutaciones():
    cabecera("Permutaciones", "Hay <b>n!</b> permutaciones de n elementos. El rango se obtiene con el "
             "<b>sistema factorial</b> (código de Lehmer): dᵢ es la cantidad de elementos aún no usados que son "
             "menores que el de la posición i.", "Sistema factorial")
    st.session_state.setdefault("perm_elementos", "A, B, C")
    e1, e2, e3 = st.columns([6, 1.3, 1.3], vertical_alignment="bottom")
    texto = e1.text_input("Elementos del conjunto", key="perm_elementos",
                          help="Separe con comas o espacios. Pueden ser letras, palabras o números.")
    e2.button("Ejemplo ABC", on_click=lambda: st.session_state.update(perm_elementos="A, B, C"),
              width="stretch")
    e3.button("Ejemplo n = 20", on_click=lambda: st.session_state.update(
        perm_elementos=", ".join("ABCDEFGHIJKLMNOPQRST")), width="stretch",
        help="20 elementos: 20! ≈ 2,4 × 10¹⁸ permutaciones. Ideal para la pestaña «Rendimiento».")

    def contenido():
        elementos = leer_elementos(texto)
        n = len(elementos)
        if n == 0:
            raise ValueError("escriba al menos un elemento")
        total = factorial(n)
        m1, m2, m3 = st.columns(3)
        m1.metric("Elementos n", n)
        m2.metric("Total de permutaciones n!", notacion(total), help=f"n! = {numero(total)}")
        m3.metric("Cifras de n!", len(str(total)))
        t1, t2, t3, t4, t5 = st.tabs(["Ranking y unranking", "Paso a paso", "Árbol de decisiones",
                                      "Rendimiento", "Lista ordenada"])
        with t1:
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Ranking")
                objeto = st.text_input("Permutación (separe con comas o escriba las letras juntas)",
                                       ", ".join(map(str, permutaciones.unrank(min(4, total - 1), elementos))))
                perm = _leer_permutacion(objeto, elementos)
                if sorted(perm) != elementos:
                    raise ValueError("la permutación debe usar exactamente los elementos del conjunto")
                contador = Contador()
                r_perm = permutaciones.rank(perm, contador)
                d = permutaciones.codigo_lehmer(perm)
                resultado(f"rank({mostrar(tuple(perm))})", numero(r_perm),
                          f"código de Lehmer {d} · {contador.ops} operaciones contadas")
            with col2:
                st.subheader("Unranking")
                r = entrada_rango("Rango", total, 4)
                contador = Contador()
                obj = permutaciones.unrank(r, elementos, contador)
                resultado(f"unrank({numero(r)})", mostrar(obj), f"{contador.ops} operaciones contadas")
            st.markdown("**Ubicación del rango en la lista completa**")
            st.plotly_chart(graficos.posicion_en_lista(r, total), width="stretch",
                            config={"displayModeBar": False})
            st.markdown("**Vecinos en la lista ordenada** (obtenidos por unranking, sin generar la lista)")
            st.dataframe(tabla_vecinos(r, total, lambda t: permutaciones.unrank(t, elementos)),
                         hide_index=True, width="stretch")
        with t2:
            st.markdown(f"**Ranking de {mostrar(tuple(perm))}**: en cada posición se cuentan los elementos "
                        "aún no usados que son menores.")
            total_r, filas = pasos.rank_permutacion(perm)
            st.dataframe(pd.DataFrame(filas), hide_index=True, width="stretch")
            terminos = " + ".join(f"{f['dᵢ (menores sin usar)']}\\cdot {n - 1 - f['posición i']}!" for f in filas)
            etiqueta = mostrar(tuple(perm)).replace("{", r"\{").replace("}", r"\}")
            st.latex(rf"\operatorname{{rank}}(\text{{{etiqueta}}}) = {terminos} = {total_r}")
            st.markdown(f"**Unranking de {numero(r)}**: divisiones sucesivas entre (n − 1 − i)!; el cociente "
                        "indica qué elemento no usado se elige y el resto pasa a la siguiente posición.")
            _, filas_u = pasos.unrank_permutacion(r, elementos)
            st.dataframe(pd.DataFrame(filas_u), hide_index=True, width="stretch")
        with t3:
            if n <= 4:
                st.plotly_chart(graficos.arbol_permutaciones(elementos, perm), width="stretch")
                st.caption(f"Las hojas en naranja son las permutaciones anteriores a {mostrar(tuple(perm))}. "
                           f"En el nivel i se saltan dᵢ subárboles completos de (n − 1 − i)! hojas: por eso el "
                           f"rango es {r_perm}.")
            else:
                st.info(f"El árbol se dibuja para n ≤ 4. Con n = {n} tendría {numero(total)} hojas; "
                        "use la pestaña «Paso a paso».")
        with t4:
            st.markdown("Compara el **unranking directo** con la **enumeración** (generar la lista en orden hasta "
                        "llegar al rango). Si el rango es muy grande, el tiempo de enumerar se estima con la "
                        "velocidad medida de generación.")
            if st.button("Comparar tiempos", type="primary"):
                t_unrank = _medir(lambda: permutaciones.unrank(r, elementos), 200)
                muestra = min(r + 1, 100_000)
                inicio = time.perf_counter()
                for _ in itertools.islice(permutaciones.generar(elementos), muestra):
                    pass
                t_obj = (time.perf_counter() - inicio) / muestra
                t_enum = t_obj * (r + 1)
                c1, c2, c3 = st.columns(3)
                with c1:
                    resultado("Unranking directo", _tiempo(t_unrank), "medido")
                with c2:
                    resultado("Enumerar hasta el rango", _tiempo(t_enum),
                              "medido" if muestra == r + 1 else f"estimado con {numero(muestra)} objetos generados")
                with c3:
                    resultado("Ventaja del unranking", f"{notacion(t_enum / t_unrank)} veces"
                              if t_enum > t_unrank else "similar", "enumerar / unranking")
            st.caption("Sugerencia: escriba los elementos A, B, C, …, T (n = 20) y un rango grande.")
        with t5:
            df = tabla_lista(permutaciones.generar(elementos), total)
            st.dataframe(df, hide_index=True, width="stretch", height=320)
            st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), "permutaciones.csv")

    con_errores(contenido)


def pagina_combinaciones():
    cabecera("Combinaciones", "Hay <b>C(n, k) = n! / (k!(n − k)!)</b> combinaciones de k elementos. El rango "
             "se obtiene con el <b>sistema combinatorio</b>: se suman los bloques de combinaciones que aparecen "
             "antes en la lista.", "Sistema combinatorio")
    texto = st.text_input("Elementos del conjunto", "1, 2, 3, 4, 5, 6")

    def contenido():
        elementos = leer_elementos(texto)
        n = len(elementos)
        k = st.slider("k (tamaño de cada combinación)", 0, n, min(3, n))
        total = C(n, k)
        m1, m2, m3 = st.columns(3)
        m1.metric("Elementos n", n)
        m2.metric("Tamaño k", k)
        m3.metric("Total de combinaciones C(n, k)", notacion(total), help=f"C(n, k) = {numero(total)}")
        t1, t2, t3 = st.tabs(["Ranking y unranking", "Paso a paso", "Lista ordenada"])
        with t1:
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
                if any(x not in elementos for x in comb):
                    raise ValueError("la combinación usa elementos que no están en el conjunto")
                r_comb = combinaciones.rank(comb, elementos)
                resultado(f"rank({mostrar(tuple(sorted(comb)))})", numero(r_comb))
            with col2:
                st.subheader("Unranking")
                r = entrada_rango("Rango", total, 13)
                resultado(f"unrank({numero(r)})", mostrar(combinaciones.unrank(r, elementos, k)))
            st.markdown("**Ubicación del rango en la lista completa**")
            st.plotly_chart(graficos.posicion_en_lista(r, total), width="stretch",
                            config={"displayModeBar": False})
            st.markdown("**Vecinos en la lista ordenada**")
            st.dataframe(tabla_vecinos(r, total, lambda t: combinaciones.unrank(t, elementos, k)),
                         hide_index=True, width="stretch")
        with t2:
            st.markdown(f"**Ranking de {mostrar(tuple(sorted(comb)))}**: cada fila es un bloque de combinaciones "
                        "que empiezan igual y van antes en la lista.")
            total_r, filas = pasos.rank_combinacion(comb, elementos)
            if filas:
                df = pd.DataFrame(filas).drop(columns=["valor"])
                st.dataframe(df, hide_index=True, width="stretch")
                st.latex(r"\operatorname{rank}(\{" + ", ".join(map(str, sorted(comb))) + r"\}) = " + " + ".join(
                    r"\binom{%s}{%s}" % tuple(f["cuántas se saltan"].split("=")[0].strip()[2:-1].split(", "))
                    for f in filas) + f" = {total_r}")
            else:
                st.info("Es la primera combinación de la lista: no se salta ningún bloque y el rango es 0.")
            st.markdown(f"**Unranking de {numero(r)}**: en cada posición se prueban los candidatos en orden y se "
                        "salta su bloque mientras el rango no caiga dentro de él.")
            _, filas_u = pasos.unrank_combinacion(r, elementos, k)
            st.dataframe(pd.DataFrame(filas_u), hide_index=True, width="stretch")
            if n <= 14:
                usados = []
                for f in filas:
                    a, b = f["cuántas se saltan"].split("=")[0].strip()[2:-1].split(", ")
                    usados.append((int(a), int(b)))
                st.plotly_chart(graficos.triangulo_pascal(n, usados), width="stretch")
        with t3:
            df = tabla_lista(combinaciones.generar(elementos, k), total)
            st.dataframe(df, hide_index=True, width="stretch", height=320)
            st.download_button("Descargar CSV", df.to_csv(index=False).encode("utf-8"), "combinaciones.csv")

    con_errores(contenido)


def pagina_subconjuntos_gray():
    cabecera("Subconjuntos y código Gray", "Hay <b>2ⁿ</b> subconjuntos. En orden binario, el rango es el número "
             "cuyos bits marcan los elementos. En el <b>código Gray</b>, g(i) = i XOR ⌊i/2⌋, y cada subconjunto "
             "difiere del anterior en un solo elemento.", "Orden binario y orden Gray")
    n = st.slider("n (elementos del conjunto {1, …, n})", 1, 10, 4)
    elementos = list(range(1, n + 1))
    t1, t2, t3, t4 = st.tabs(["Tabla", "Código de barras", "Hipercubo", "Calculadora"])
    with t1:
        filas = []
        for i in range(1 << n):
            g = gray.codigo(i)
            filas.append({"posición": i, "binario": gray.a_cadena(i, n),
                          "subconjunto (binario)": mostrar(subconjuntos.unrank(i, elementos)),
                          "código Gray": gray.a_cadena(g, n),
                          "subconjunto (Gray)": mostrar(tuple(x for j, x in enumerate(elementos) if g >> j & 1)),
                          "rank_gray(código)": gray.rank(g)})
        st.dataframe(pd.DataFrame(filas), hide_index=True, height=330, width="stretch")
    with t2:
        st.markdown("Cada columna es un subconjunto y cada fila un elemento (negro = el elemento está). "
                    "En orden Gray cambia **un solo cuadro** por paso.")
        for nombre, codigos in (("Orden binario", list(range(1 << n))), ("Orden Gray", list(gray.generar(n)))):
            matriz = [[(c >> j) & 1 for c in codigos] for j in range(n)]
            cambios = sum(abs(fila[t + 1] - fila[t]) for fila in matriz for t in range(len(fila) - 1))
            st.plotly_chart(graficos.codigo_barras(codigos, n, f"{nombre}: {cambios} cambios en total"),
                            width="stretch")
    with t3:
        q = min(n, 4)
        if n > 4:
            st.caption(f"El hipercubo se dibuja hasta n = 4; se muestra Q4.")
        paso = st.slider("Paso del recorrido", 0, (1 << q) - 1, (1 << q) - 1)
        st.plotly_chart(graficos.hipercubo_gray(q, paso), width="stretch")
        actual = list(gray.generar(q))[paso]
        if paso:
            anterior = list(gray.generar(q))[paso - 1]
            bit = (anterior ^ actual).bit_length()
            st.caption(f"Paso {paso}: {gray.a_cadena(anterior, q)} → {gray.a_cadena(actual, q)} "
                       f"(cambia solo el bit {bit}, contado desde la derecha; es decir, el elemento {bit}).")
    with t4:
        i = entrada_rango("Posición i", 1 << n, 5)
        g = gray.codigo(i)
        c1, c2 = st.columns(2)
        with c1:
            resultado(f"g({i}) = {i} ⊕ {i >> 1}", gray.a_cadena(g, n), f"decimal {g}")
        with c2:
            resultado(f"rank_gray({gray.a_cadena(g, n)})", gray.rank(g), "vuelve a la posición i")


def pagina_repeticion():
    cabecera("Con repetición", "Permutaciones con repetición (palabras de longitud k: <b>nᵏ</b>) y "
             "combinaciones con repetición (multiconjuntos: <b>C(n + k − 1, k)</b>).", "Repetición")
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
            st.caption("El rango es el número escrito en base n: cada símbolo es un dígito.")
            r = entrada_rango("Rango", total, 0, key="pr")
            palabra = repeticion.unrank_permutacion(int(r), simbolos, k)
            resultado(f"unrank({int(r)})", mostrar(palabra),
                      f"rank de vuelta = {repeticion.rank_permutacion(palabra, simbolos)}")
            with st.expander("Ver la lista"):
                st.dataframe(tabla_lista(repeticion.generar_permutaciones(simbolos, k), total), hide_index=True,
                             width="stretch")
        with col2:
            total = C(n + k - 1, k) if n else 0
            st.subheader("Combinaciones con repetición")
            st.metric("Total C(n + k − 1, k)", numero(total))
            st.caption("Biyección de estrellas y barras: bᵢ = aᵢ + i convierte un multiconjunto en una combinación.")
            if total:
                r = entrada_rango("Rango", total, 0, key="cr")
                multi = repeticion.unrank_combinacion(int(r), simbolos, k)
                resultado(f"unrank({int(r)})", mostrar(multi),
                          f"rank de vuelta = {repeticion.rank_combinacion(multi, simbolos)}")
                with st.expander("Ver la lista"):
                    st.dataframe(tabla_lista(repeticion.generar_combinaciones(simbolos, k), total),
                                 hide_index=True, width="stretch")

    con_errores(contenido)


def pagina_restricciones():
    cabecera("Con restricciones", "Generación ordenada cuando no todas las selecciones son válidas: "
             "subconjuntos sin números consecutivos y selecciones con un mínimo por grupo.", "Restricciones")
    st.subheader("Subconjuntos sin números consecutivos")
    st.markdown("Con bᵢ = aᵢ − (i − 1), cada subconjunto sin consecutivos de {1, …, n} corresponde a una "
                "combinación de {1, …, n − k + 1}. Por eso hay **C(n − k + 1, k)**.")
    col1, col2 = st.columns(2)
    n = col1.slider("n", 1, 25, 10)
    k = col2.slider("k", 0, (n + 1) // 2, min(3, (n + 1) // 2))
    total = restricciones.total_sin_consecutivos(n, k)
    lista = list(itertools.islice(restricciones.generar_sin_consecutivos(n, k), LIMITE_LISTA))
    m1, m2 = st.columns(2)
    m1.metric("Total C(n − k + 1, k)", numero(total))
    if C(n, k) <= 200_000:
        bruta = sum(1 for c in combinaciones.generar(range(1, n + 1), k)
                    if all(c[i + 1] - c[i] > 1 for i in range(k - 1)))
        m2.metric(f"Contraste por fuerza bruta (de {numero(C(n, k))})", numero(bruta),
                  "coincide" if bruta == total else "no coincide",
                  delta_color="normal" if bruta == total else "inverse")
    else:
        m2.metric("Contraste por fuerza bruta", "—", "demasiadas combinaciones", delta_color="off")
    st.dataframe(pd.DataFrame({"rango": range(len(lista)), "subconjunto": [mostrar(s) for s in lista],
                               "combinación asociada (bᵢ = aᵢ − (i − 1))":
                               [mostrar(tuple(a - i for i, a in enumerate(s))) for s in lista]}),
                 hide_index=True, height=240, width="stretch")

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
            r = entrada_rango("Rango de la selección", total, 0)
            sel = restricciones.unrank_con_minimos(int(r), grupos, k2, minimos)
            resultado(f"unrank({int(r)})", " · ".join(f"{g}: {', '.join(v) or '—'}" for g, v in sel.items()))

    con_errores(contenido)


def pagina_muestreo():
    cabecera("Muestreo uniforme por unranking", "Se sortea un rango uniforme en {0, …, N − 1} y se aplica unrank. "
             "Como unrank es biyectiva, cada objeto tiene probabilidad 1/N. La <b>prueba χ²</b> comprueba si las "
             "frecuencias observadas son compatibles con la uniformidad.", "Muestreo")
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
            c1, c2, c3 = st.columns(3)
            with c1:
                resultado("Estadístico χ²", f"{chi2:.1f}".replace(".", ","), f"{total - 1} grados de libertad")
            with c2:
                resultado("Valor p", f"{p:.3f}".replace(".", ","), "nivel de significación 0,05")
            with c3:
                resultado("Decisión", "no se rechaza" if p > 0.05 else "se rechaza", "la hipótesis de uniformidad")
            fig = go.Figure(go.Bar(x=list(range(total)), y=frec, name="frecuencia observada",
                                   marker_color=estilo.SERIES[0], marker_line_width=0,
                                   customdata=[mostrar(f(r)) for r in range(total)],
                                   hovertemplate="rango %{x}: %{customdata}<br>%{y} veces<extra></extra>"))
            fig.add_hline(y=esperado, line_color=estilo.TINTA, line_dash="dash",
                          annotation_text=f"esperado = {esperado:.1f}".replace(".", ","),
                          annotation_position="top left")
            fig.update_layout(xaxis_title="rango del objeto", yaxis_title="frecuencia", height=380,
                              title=f"{numero(muestras)} muestras de {numero(total)} objetos", bargap=0.15)
            st.plotly_chart(fig, width="stretch")
            st.caption("Primeros objetos obtenidos: " + ", ".join(mostrar(o) for o in objetos[:10]))

    con_errores(contenido)


def pagina_aplicaciones():
    cabecera("Aplicaciones", "Dos usos prácticos del unranking: generar variantes de examen numeradas y "
             "medir el espacio de contraseñas.", "Aplicaciones")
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
            def unrank_contrasena():
                r = entrada_rango("Rango de la contraseña", espacio, espacio // 3)
                resultado(f"unrank({numero(r)})", aplicaciones.contrasena(r, alfabeto, longitud))

            con_errores(unrank_contrasena)
            longitudes = list(range(1, 21))
            anios = [aplicaciones.tiempo_fuerza_bruta(len(alfabeto) ** L, velocidad) / 31_557_600 for L in longitudes]
            fig = go.Figure(go.Scatter(x=longitudes, y=anios, mode="lines+markers", name="años",
                                       line=dict(color=estilo.SERIES[0], width=2), marker=dict(size=8),
                                       hovertemplate="L = %{x}: %{y:.3g} años<extra></extra>"))
            fig.add_trace(go.Scatter(x=[longitud], y=[anios[longitud - 1]], mode="markers", name="longitud elegida",
                                     marker=dict(size=15, color=estilo.SERIES[1], line=dict(color="white", width=2)),
                                     hovertemplate="L = %{x}: %{y:.3g} años<extra></extra>"))
            fig.add_hline(y=1, line_dash="dot", line_color=estilo.TINTA_2, annotation_text="1 año",
                          annotation_position="bottom right")
            fig.update_layout(yaxis_type="log", xaxis_title="longitud L", yaxis_title="años (escala log)",
                              title="Tiempo promedio de fuerza bruta según la longitud", height=360)
            st.plotly_chart(fig, width="stretch")
        else:
            st.warning("Elija al menos un tipo de símbolo.")


def _duracion(segundos: float) -> str:
    for nombre, s in (("años", 31_557_600), ("días", 86_400), ("horas", 3_600), ("minutos", 60)):
        if segundos >= s:
            if segundos / s >= 1e12:
                return f"{notacion(segundos / s)} {nombre}"
            return f"{segundos / s:,.1f} {nombre}".replace(",", " ").replace(".", ",")
    return f"{segundos:.3f} s".replace(".", ",")


def pagina_experimentos():
    cabecera("Experimento: unranking frente a enumeración", "<b>Hipótesis:</b> el unranking directo responde en "
             "tiempo polinomial en n, mientras que la enumeración secuencial crece con el número de objetos N. "
             "Líneas base: <code>itertools</code> y <code>sympy</code>.", "Experimentos")
    col1, col2, col3 = st.columns(3)
    estructura = col1.radio("Estructura", ["permutaciones", "combinaciones"], horizontal=True)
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
        series = [("mediana_t_unrank_s", "Unranking propio"), ("mediana_t_sympy_s", "SymPy unrank_lex"),
                  ("mediana_t_enumeracion_s", "Enumeración propia"), ("mediana_t_itertools_s", "itertools")]
        for (col, nombre), color in zip(series, estilo.SERIES):
            if col in df:
                d = df.dropna(subset=[col])
                fig.add_trace(go.Scatter(x=d["n"], y=d[col] * 1e6, mode="lines+markers", name=nombre,
                                         line=dict(color=color, width=2), marker=dict(size=8),
                                         hovertemplate=nombre + "<br>n = %{x}: %{y:.3g} µs<extra></extra>"))
        fig.update_layout(yaxis_type="log", xaxis_title="n", yaxis_title="µs por consulta (escala log)",
                          title="Tiempo por consulta (mediana)", height=460, hovermode="x unified")
        st.plotly_chart(fig, width="stretch")
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(x=df["n"], y=df["mediana_ops_unrank"], mode="markers", name="operaciones medidas",
                                  marker=dict(size=9, color=estilo.SERIES[0])))
        fig2.add_trace(go.Scatter(x=df["n"], y=df["mediana_ops_unrank_teoricas"], mode="lines",
                                  line=dict(color=estilo.SERIES[1], width=2),
                                  name="valor teórico" if estructura == "permutaciones" else "cota teórica (n)"))
        fig2.update_layout(title="Conteo de operaciones del unranking", xaxis_title="n",
                           yaxis_title="operaciones", height=360)
        st.plotly_chart(fig2, width="stretch")
        with st.expander("Ver la tabla resumen"):
            st.dataframe(df, hide_index=True, width="stretch")
        st.download_button("Descargar datos (CSV)", pd.DataFrame(filas).to_csv(index=False).encode("utf-8"),
                           f"tiempos_{estructura}.csv")
    st.divider()
    st.caption("Para regenerar todas las tablas y figuras del artículo y del póster: "
               "`python -m experimentos.ejecutar_todo`")
    carpeta = figuras_carpeta()
    if carpeta:
        st.subheader("Figuras generadas")
        columnas = st.columns(2)
        for t, ruta in enumerate(carpeta):
            columnas[t % 2].image(str(ruta), caption=ruta.name)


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

with st.sidebar:
    st.markdown('<div class="rc-marca">RankComb</div>'
                '<div class="rc-sub">Ranking, unranking y generación ordenada de objetos combinatorios</div>',
                unsafe_allow_html=True)
    eleccion = st.radio("Menú", list(PAGINAS))
    st.markdown('<div class="rc-pie">Funciona sin conexión a internet.</div>', unsafe_allow_html=True)
PAGINAS[eleccion]()
