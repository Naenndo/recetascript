"""HU-11 · Cálculo del tiempo total de una receta.

El tiempo calculado es la suma de las duraciones de los pasos expresada en
minutos (1 h = 60 min). Las duraciones no válidas se ignoran aquí porque el
validador semántico ya las reporta con SEM-008.
"""
from __future__ import annotations

from .ast import Duracion, Receta

UNIDADES_TIEMPO = {"min": 1.0, "h": 60.0}


def formatear_numero(valor: float) -> str:
    """4.0 -> '4'; 2.5 -> '2.5'; 1.25 -> '1.25'."""
    return str(int(valor)) if float(valor).is_integer() else f"{valor:g}"


def minutos(duracion: Duracion) -> float | None:
    """Minutos de una duración, o None si su unidad no es min ni h."""
    factor = UNIDADES_TIEMPO.get(duracion.unidad)
    return None if factor is None else duracion.valor * factor


def suma_minutos(receta: Receta) -> float:
    """Tiempo calculado: suma de las duraciones válidas de los pasos."""
    total = 0.0
    for paso in receta.pasos:
        if paso.duracion is None:
            continue
        parcial = minutos(paso.duracion)
        if parcial is not None and parcial > 0:
            total += parcial
    return total


def declarado_minutos(receta: Receta) -> float | None:
    """Tiempo total declarado en el encabezado, en minutos, si es válido."""
    if receta.tiempo is None:
        return None
    parcial = minutos(receta.tiempo)
    if parcial is None or parcial <= 0:
        return None
    return parcial


def formatear_minutos(valor: float) -> str:
    return f"{formatear_numero(valor)} min"


def tiempo_mostrado(receta: Receta) -> tuple[str, float]:
    """Devuelve (etiqueta, minutos) para presentar el tiempo de la receta.

    Si hay tiempo declarado se muestra ese; si no, se muestra el calculado
    sin emitir advertencia (HU-11 CA3).
    """
    declarado = declarado_minutos(receta)
    if declarado is not None:
        return "Tiempo total", declarado
    return "Tiempo calculado", suma_minutos(receta)
