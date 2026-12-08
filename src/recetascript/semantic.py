"""HT-07 · Validador semántico con tabla de ingredientes.

Reglas (todas se reportan en una sola ejecución):
  SEM-001 porciones <= 0                 SEM-005 ingrediente duplicado
  SEM-002 tiempo total no válido        SEM-006 ingrediente no declarado en un paso
  SEM-003 cantidad == 0                  SEM-007 numeración no consecutiva
  SEM-004 unidad fuera del catálogo      SEM-008 duración no válida
  SEM-W01 tiempo declarado != suma       SEM-W02 ingrediente declarado y no usado
"""
from __future__ import annotations

from .ast import Receta, normalizar
from .errors import Diagnostico, advertencia, error
from .tiempo import declarado_minutos, formatear_minutos, suma_minutos

UNIDADES_INGREDIENTE = {"g", "kg", "ml", "l", "pza", "taza", "cda", "cdta"}
UNIDADES_TIEMPO = {"min": 1, "h": 60}


def validar(receta: Receta) -> list[Diagnostico]:
    errores: list[Diagnostico] = []
    avisos: list[Diagnostico] = []

    def err(cod, msg, pos):
        errores.append(error(cod, msg, *pos))

    # Encabezado
    if receta.porciones <= 0:
        err("SEM-001", "las porciones deben ser mayores que cero", receta.pos_porciones)
    declarado = None
    if receta.tiempo:
        t = receta.tiempo
        if t.unidad not in UNIDADES_TIEMPO or t.valor <= 0:
            err("SEM-002", "tiempo total no válido", t.pos)
        else:
            declarado = declarado_minutos(receta)

    # Tabla de ingredientes
    tabla: dict[str, object] = {}
    for ing in receta.ingredientes:
        if ing.unidad not in UNIDADES_INGREDIENTE:
            err("SEM-004", "la unidad no pertenece al catálogo", ing.pos_unidad)
        if ing.cantidad == 0:
            err("SEM-003", "la cantidad debe ser mayor que cero", ing.pos_cantidad)
        clave = normalizar(ing.nombre)
        if clave in tabla:
            err("SEM-005", "el ingrediente ya fue declarado", ing.pos)
        else:
            tabla[clave] = ing

    # Pasos
    usados: set[str] = set()
    for idx, paso in enumerate(receta.pasos, start=1):
        if paso.numero != idx:
            err("SEM-007", f"se esperaba el paso {idx}", paso.pos)
        for nombre, pos in zip(paso.usa, paso.usa_pos):
            clave = normalizar(nombre)
            usados.add(clave)
            if clave not in tabla:
                err("SEM-006", f"el paso {paso.numero} menciona el ingrediente «{clave}», "
                               "que no está declarado", pos)
        d = paso.duracion
        if d and (d.unidad not in UNIDADES_TIEMPO or d.valor <= 0):
            err("SEM-008", "duración no válida", d.pos)

    suma = suma_minutos(receta)

    # Advertencias
    for clave, ing in tabla.items():
        if clave not in usados:
            avisos.append(advertencia("SEM-W02", f"el ingrediente «{clave}» está declarado pero ningún paso lo usa",
                                      *ing.pos))
    if declarado is not None and abs(declarado - suma) > 1e-9:
        avisos.append(advertencia(
            "SEM-W01", f"el tiempo declarado ({formatear_minutos(declarado)}) difiere de la suma de los pasos ({formatear_minutos(suma)})"))

    errores.sort(key=lambda d: (d.linea, d.columna))
    avisos.sort(key=lambda d: (d.linea is None, d.linea or 0, d.columna or 0))
    return errores + avisos
