"""Aplicaciones: variantes de examen y contraseñas.

* Una variante de examen elige preguntas de cada tema y luego las ordena.
  Si del tema t se eligen kₜ de nₜ preguntas y el total es K = Σ kₜ, hay
  Π C(nₜ, kₜ) · K! variantes (principio de multiplicación). Cada número de
  variante se convierte en un examen por unranking en base mixta.
* Una contraseña de longitud L sobre un alfabeto de A símbolos es una
  permutación con repetición: hay A^L. El espacio de búsqueda dice cuánto
  tardaría un ataque de fuerza bruta.
"""

from typing import Mapping, Sequence

from . import combinaciones as comb
from . import permutaciones as perm
from . import repeticion
from .conteo import combinaciones, factorial, permutaciones_con_repeticion

# --- variantes de examen ----------------------------------------------------


def total_variantes(banco: Mapping[str, Sequence], por_tema: Mapping[str, int],
                    ordenar: bool = True) -> int:
    total = 1
    cantidad = 0
    for tema, preguntas in banco.items():
        k = por_tema.get(tema, 0)
        total *= combinaciones(len(preguntas), k)
        cantidad += k
    return total * (factorial(cantidad) if ordenar else 1)


def variante(r: int, banco: Mapping[str, Sequence], por_tema: Mapping[str, int],
             ordenar: bool = True) -> list:
    """Examen número r: lista de preguntas en el orden en que se presentan."""
    total = total_variantes(banco, por_tema, ordenar)
    if not 0 <= r < total:
        raise ValueError(f"el número de variante debe estar entre 0 y {total - 1}")
    temas = list(banco)
    cantidad = sum(por_tema.get(t, 0) for t in temas)
    if ordenar:
        r, r_orden = divmod(r, factorial(cantidad))
    elegidas = []
    rangos = []
    for t in reversed(temas):
        r, d = divmod(r, combinaciones(len(banco[t]), por_tema.get(t, 0)))
        rangos.append(d)
    rangos.reverse()
    for t, rt in zip(temas, rangos):
        indices = comb.unrank(rt, range(len(banco[t])), por_tema.get(t, 0))
        elegidas.extend(banco[t][i] for i in indices)
    if ordenar and cantidad > 0:
        orden = perm.unrank(r_orden, range(cantidad))
        elegidas = [elegidas[i] for i in orden]
    return elegidas


# --- contraseñas --------------------------------------------------------------

ALFABETOS = {
    "dígitos": "0123456789",
    "minúsculas": "abcdefghijklmnopqrstuvwxyz",
    "mayúsculas": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "símbolos": "!#$%&*+-=?@_",
}


def espacio_contrasenas(tamano_alfabeto: int, longitud: int) -> int:
    return permutaciones_con_repeticion(tamano_alfabeto, longitud)


def contrasena(r: int, alfabeto: Sequence[str], longitud: int) -> str:
    return "".join(repeticion.unrank_permutacion(r, alfabeto, longitud))


def tiempo_fuerza_bruta(espacio: int, intentos_por_segundo: float = 1e10) -> float:
    """Segundos para probar, en promedio, la mitad del espacio."""
    return espacio / 2 / intentos_por_segundo
