"""Demostración del Sprint 4: tiempo total y línea de comandos.

Uso:
  python scripts/demo_sprint4.py                       # resumen de los ejemplos
  python scripts/demo_sprint4.py ARCHIVO.receta        # tiempo de una receta
  python scripts/demo_sprint4.py ARCHIVO.receta --todo # tiempo + documento
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from recetascript import analizar
from recetascript.render import generar
from recetascript.tiempo import formatear_minutos, suma_minutos, tiempo_mostrado

RAIZ = pathlib.Path(__file__).resolve().parents[1] / "docs" / "ejemplos"


def resumen(archivo: pathlib.Path) -> None:
    resultado = analizar(archivo.read_text(encoding="utf-8"))
    if not resultado.valido:
        print(f"{archivo.name:<45} con errores")
        return
    declarado = resultado.tiempo_declarado
    calculado = suma_minutos(resultado.receta)
    etiqueta, mostrado = tiempo_mostrado(resultado.receta)
    extra = "" if declarado is None else f" | declarado: {formatear_minutos(declarado)}"
    print(f"{archivo.name:<45} calculado: {formatear_minutos(calculado):>8}{extra}"
          f" | se muestra: {etiqueta} {formatear_minutos(mostrado)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo", nargs="?")
    ap.add_argument("--todo", action="store_true", help="muestra también el documento")
    a = ap.parse_args()

    if a.archivo is None:
        print("Tiempo total de los ejemplos oficiales\n")
        for archivo in sorted(RAIZ.glob("*.receta")):
            resumen(archivo)
        return 0

    resultado = analizar(pathlib.Path(a.archivo).read_text(encoding="utf-8"))
    for d in resultado.errores + resultado.advertencias:
        print(d)
    if not resultado.valido:
        return 1

    print(f"Tiempo calculado: {formatear_minutos(suma_minutos(resultado.receta))}")
    if resultado.tiempo_declarado is not None:
        print(f"Tiempo declarado: {formatear_minutos(resultado.tiempo_declarado)}")
    if a.todo:
        print()
        print(generar(resultado.receta))
    return 0


if __name__ == "__main__":
    sys.exit(main())
