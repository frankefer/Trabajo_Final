# Ranking, unranking y generación ordenada de objetos combinatorios

Trabajo final de Estructuras Discretas I (proyecto 6).

El sistema calcula la posición (rango) de un objeto combinatorio dentro de su
lista en orden lexicográfico, y el objeto que ocupa una posición dada
(unranking), sin recorrer la lista. Cubre permutaciones, combinaciones,
subconjuntos, permutaciones y combinaciones con repetición, código Gray y
generación con restricciones.

## Estructura

| Carpeta | Contenido |
| --- | --- |
| `nucleo/` | Modelo matemático y algoritmos (solo biblioteca estándar, sin `itertools`) |
| `tests/` | Pruebas con pytest, propiedades con hypothesis y contraste con `itertools` y `sympy` |
| `experimentos/` | Scripts de medición; las figuras PNG (300 dpi) se guardan en `experimentos/figuras/` |
| `datos/` | Resultados en CSV (validación, tiempos, pendientes log-log y uniformidad) |
| `app.py` | Interfaz en Streamlit con 9 secciones |
| `interfaz/` | Estilo visual y gráficos interactivos (árbol de decisiones, hipercubo, triángulo de Pascal) |

## Instalación

Requiere Python 3.11 o superior (las versiones fijadas de pandas y numpy no admiten 3.10).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecución

```bash
streamlit run app.py
```

Se abre en el navegador (http://localhost:8501). Secciones: inicio y validación, permutaciones,
combinaciones, subconjuntos y código Gray, con repetición, con restricciones, muestreo uniforme,
aplicaciones (variantes de examen y contraseñas) y experimentos.

Permutaciones y combinaciones muestran además el desarrollo **paso a paso** del ranking y del
unranking, el árbol de decisiones, el triángulo de Pascal con los coeficientes sumados y una
comparación en vivo del unranking con la enumeración (por ejemplo, con n = 20).

## Experimentos

Un solo comando regenera todas las tablas (CSV en `datos/`) y figuras (PNG en `experimentos/figuras/`):

```bash
python -m experimentos.ejecutar_todo            # completo, menos de 1 minuto
python -m experimentos.ejecutar_todo --rapido   # versión corta para probar
```

Semilla fija 2026, 30 repeticiones por tamaño y 10⁵ muestras para la prueba χ².

| Figura | Archivo |
| --- | --- |
| Código Gray como recorrido del hipercubo Q₄ | `fig1_gray_hipercubo_Q4.png` |
| «Código de barras» de subconjuntos, binario frente a Gray | `fig2_codigo_barras_binario_vs_gray.png` |
| Tiempo por consulta frente a n, con la curva teórica | `fig3_tiempo_por_consulta_permutaciones.png`, `fig3b_…combinaciones.png` |
| Frecuencias del muestreo frente a lo esperado (χ²) | `fig4_uniformidad_chi2.png` |

**Hipótesis:** el unranking responde en tiempo polinomial en n, mientras que la enumeración secuencial crece
con el número de objetos N; y el muestreo por unranking es uniforme. Se evalúa con la pendiente log-log
(intervalo de confianza del 95 %) y la prueba χ² de uniformidad. Líneas base: `itertools` y
`sympy.combinatorics.Permutation`.

## Pruebas

```bash
pytest
```

Incluye los casos de validación mínima del enunciado (rangos desde 0):

| Caso | Valor esperado |
| --- | --- |
| Rango de CAB entre las permutaciones de ABC | 4 |
| Rango de {2, 4, 5} entre las 3-combinaciones de {1, …, 6} | 13 |
| rank(unrank(r)) = r para todo r, con n ≤ 10 | se cumple |

## Módulos del núcleo

| Módulo | Qué hace | Fórmula de conteo |
| --- | --- | --- |
| `conteo.py` | Factorial, C(n, k), P(n, k) y contador de operaciones | n!, C(n, k) |
| `permutaciones.py` | Generación lexicográfica, rank y unrank por sistema factorial | n! |
| `combinaciones.py` | Generación lexicográfica, rank y unrank por sistema combinatorio | C(n, k) |
| `subconjuntos.py` | Subconjuntos en orden binario | 2ⁿ |
| `gray.py` | Código Gray reflejado, su rango y subconjuntos en orden Gray | 2ⁿ |
| `repeticion.py` | Permutaciones y combinaciones con repetición | nᵏ, C(n+k−1, k) |
| `restricciones.py` | Sin consecutivos y mínimos por grupo | C(n−k+1, k) |
| `muestreo.py` | Muestreo uniforme por unranking de un rango al azar | — |
| `aplicaciones.py` | Variantes de examen y contraseñas | Π C(nₜ, kₜ) · K!, A^L |
| `pasos.py` | Desarrollo paso a paso del rank y unrank (para la interfaz) | — |

## Librerías de terceros

- [pytest](https://pytest.org), [hypothesis](https://hypothesis.readthedocs.io): pruebas.
- [sympy](https://www.sympy.org): referencia para el contraste de permutaciones.
- [Streamlit](https://streamlit.io), [Plotly](https://plotly.com/python/), [matplotlib](https://matplotlib.org): interfaz y gráficos.
- [pandas](https://pandas.pydata.org), [NumPy](https://numpy.org), [SciPy](https://scipy.org): tablas y estadística de los experimentos.

## Entregables

| Entregable | Archivo |
| --- | --- |
| Manual de usuario | `entregables/Manual_de_usuario.pdf` |
| Memoria descriptiva | `entregables/Memoria_descriptiva.pdf` |
| Cuaderno de validación y experimentos | `entregables/Cuaderno_de_validacion_y_experimentos.pdf` y `datos/*.csv` |
| Artículo (plantilla IEEE) | `entregables/Articulo_IEEE.docx` y `.pdf` |
| Póster (90 × 120 cm) | `entregables/Poster.pptx` y `.pdf` |
| Software comprimido | `entregables/Software_proyecto6.zip` |
| Fuentes LaTeX de los PDF (manual, memoria, cuaderno y guías) | `docs/latex/*.tex` |
| Video de demostración | [https://youtu.be/x7kKXCts9eo](https://youtu.be/x7kKXCts9eo) |

## Equipo

<!-- Cada integrante agrega su nombre en una línea y hace commit. -->
- Condori Ttacca Franklin
- Chavez Singuña Sarahi
- Chaña Arque Kevin Yampier
- Machaca Ticona Frank Alberth
- Gutierrez Mamani Kevin Daniel

## Uso de IA

Se usó el asistente de IA generativa Claude (Anthropic) como apoyo en la programación y la redacción; el equipo revisó y validó el código y los resultados.
