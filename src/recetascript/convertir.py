"""HU-09 · Conversión de unidades.

Conversiones soportadas (HU-09 CA1):
  g <-> oz   (1 oz = 28.3495 g)
  ml <-> taza (1 taza = 240 ml)
También se admite kg dentro de la masa y l dentro del volumen, porque son
unidades del catálogo y comparten la misma magnitud.

No se convierte entre masa y volumen sin la densidad del ingrediente
(HU-09 CA2) y la unidad pza no tiene conversión (HU-09 CA3). Los mensajes de
la historia se conservan; se les asocia un código para cumplir HT-06:
SEM-009 (masa/volumen) y SEM-010 (unidad sin conversión).
"""
from __future__ import annotations

from copy import deepcopy

from .ast import Receta
from .errors import Diagnostico, error

MASA = {"g": 1.0, "kg": 1000.0, "oz": 28.3495}
VOLUMEN = {"ml": 1.0, "l": 1000.0, "taza": 240.0}


def _familia(unidad: str) -> str | None:
    if unidad in MASA:
        return "masa"
    if unidad in VOLUMEN:
        return "volumen"
    return None


def convertir(receta: Receta, origen: str, destino: str) -> tuple[Receta, list[Diagnostico]]:
    """Convierte todos los ingredientes con unidad `origen` a `destino`.

    Devuelve la receta original sin cambios si la conversión no es posible,
    junto con el diagnóstico correspondiente.
    """
    origen, destino = origen.strip().lower(), destino.strip().lower()

    if "pza" in (origen, destino):
        return receta, [error("SEM-010", "La unidad pza no tiene conversión")]

    familia_origen, familia_destino = _familia(origen), _familia(destino)
    if familia_origen is None or familia_destino is None:
        unidad = origen if familia_origen is None else destino
        return receta, [error("SEM-010", f"La unidad {unidad} no tiene conversión")]

    if familia_origen != familia_destino:
        return receta, [error(
            "SEM-009",
            f"No se puede convertir de {origen} a {destino} porque requiere "
            "la densidad del ingrediente",
        )]

    factor = MASA.get(origen, VOLUMEN.get(origen)) / MASA.get(destino, VOLUMEN.get(destino))
    convertida = deepcopy(receta)
    for ingrediente in convertida.ingredientes:
        if ingrediente.unidad != origen:
            continue
        ingrediente.cantidad = round(ingrediente.cantidad * factor, 2)
        ingrediente.unidad = destino

    return convertida, []
