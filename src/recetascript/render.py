"""HU-10 · Salida legible en Markdown o HTML.

El documento contiene el título de la receta, las porciones, el tiempo, la
lista de ingredientes y los pasos numerados (HU-10 CA1). Solo se genera
cuando la receta es válida: la decisión de no generar salida con errores vive
en `recetascript.generar_salida` (HU-10 CA3).
"""
from __future__ import annotations

from html import escape

from .ast import Paso, Receta
from .tiempo import formatear_minutos, formatear_numero, tiempo_mostrado


def _cantidad(ingrediente) -> str:
    return f"{formatear_numero(ingrediente.cantidad)} {ingrediente.unidad}"


def _paso_texto(paso: Paso) -> str:
    partes = [f"{paso.numero}. {paso.accion}"]
    if paso.usa:
        partes.append("[" + ", ".join(paso.usa) + "]")
    if paso.ajuste:
        partes.append(paso.ajuste)
    if paso.duracion:
        partes.append(f"por {formatear_numero(paso.duracion.valor)} {paso.duracion.unidad}")
    return " ".join(partes)


def _linea_tiempo(receta: Receta) -> str:
    etiqueta, valor = tiempo_mostrado(receta)
    return f"**{etiqueta}:** {formatear_minutos(valor)}"


def a_markdown(receta: Receta) -> str:
    """Genera la receta como documento Markdown."""
    lineas = [
        f"# {receta.nombre}",
        "",
        f"**Porciones:** {formatear_numero(receta.porciones)}  ",
        _linea_tiempo(receta),
        "",
        "## Ingredientes",
        "",
    ]
    for ingrediente in receta.ingredientes:
        lineas.append(f"- **{ingrediente.nombre}** — {_cantidad(ingrediente)}")
    lineas += ["", "## Pasos", ""]
    for paso in receta.pasos:
        lineas.append(_paso_texto(paso))
    return "\n".join(lineas) + "\n"


def a_html(receta: Receta) -> str:
    """Genera la receta como documento HTML autónomo."""
    items = "\n".join(
        f"      <li><strong>{escape(i.nombre)}</strong> — {escape(_cantidad(i))}</li>"
        for i in receta.ingredientes
    )
    pasos = "\n".join(
        f"      <li>{escape(_paso_texto(p))}</li>" for p in receta.pasos
    )
    etiqueta, valor = tiempo_mostrado(receta)
    return f"""<!DOCTYPE html>
<html lang="es">
  <head>
    <meta charset="utf-8">
    <title>{escape(receta.nombre)}</title>
  </head>
  <body>
    <h1>{escape(receta.nombre)}</h1>
    <p><strong>Porciones:</strong> {escape(formatear_numero(receta.porciones))}<br>
       <strong>{escape(etiqueta)}:</strong> {escape(formatear_minutos(valor))}</p>
    <h2>Ingredientes</h2>
    <ul>
{items}
    </ul>
    <h2>Pasos</h2>
    <ol>
{pasos}
    </ol>
  </body>
</html>
"""


def generar(receta: Receta, formato: str = "md") -> str:
    """Devuelve el documento en el formato pedido ('md' o 'html')."""
    formato = formato.lower()
    if formato in ("md", "markdown"):
        return a_markdown(receta)
    if formato == "html":
        return a_html(receta)
    raise ValueError(f"Formato de salida no soportado: {formato}")
