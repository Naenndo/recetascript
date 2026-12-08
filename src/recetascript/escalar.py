"""HU-08 · Escalado de porciones.

Cada cantidad se multiplica por `nuevas_porciones / porciones_originales` y se
redondea a 2 decimales (HU-08 CA1). Si un ingrediente medido en piezas queda
con una fracción se emite la advertencia SEM-W03 sin detener el procesamiento
(HU-08 CA2). Unas porciones nuevas <= 0 producen SEM-001 (HU-08 CA3).
"""
from __future__ import annotations

from copy import deepcopy

from .ast import Receta, normalizar
from .errors import Diagnostico, advertencia, error
from .tiempo import formatear_numero


def escalar(receta: Receta, nuevas_porciones: float) -> tuple[Receta, list[Diagnostico]]:
    """Devuelve una copia escalada de la receta y sus diagnósticos."""
    diagnosticos: list[Diagnostico] = []

    if nuevas_porciones <= 0:
        diagnosticos.append(error(
            "SEM-001",
            "las porciones deben ser mayores que cero",
            *receta.pos_porciones,
        ))
        return receta, diagnosticos

    if receta.porciones <= 0:
        diagnosticos.append(error(
            "SEM-001",
            "las porciones deben ser mayores que cero",
            *receta.pos_porciones,
        ))
        return receta, diagnosticos

    factor = nuevas_porciones / receta.porciones
    escalada = deepcopy(receta)
    escalada.porciones = nuevas_porciones

    for ingrediente in escalada.ingredientes:
        ingrediente.cantidad = round(ingrediente.cantidad * factor, 2)
        if ingrediente.unidad == "pza" and _tiene_fraccion(ingrediente.cantidad):
            diagnosticos.append(advertencia(
                "SEM-W03",
                f"el ingrediente «{normalizar(ingrediente.nombre)}» queda con "
                f"{formatear_numero(ingrediente.cantidad)} pza, que no es una "
                "cantidad entera de piezas",
                *ingrediente.pos,
            ))

    return escalada, diagnosticos


def _tiene_fraccion(valor: float) -> bool:
    return abs(valor - round(valor)) > 1e-9
