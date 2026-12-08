"""Demostración del Sprint 3 (para capturas de pantalla).

Uso:
  python scripts/demo_sprint3.py ARCHIVO.receta
  python scripts/demo_sprint3.py ARCHIVO.receta --porciones 8
  python scripts/demo_sprint3.py ARCHIVO.receta --convertir g:oz --formato html
  python scripts/demo_sprint3.py ARCHIVO.receta --salida receta.md
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from recetascript import analizar, convertir, escalar
from recetascript.render import generar
from recetascript.tiempo import formatear_numero


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--porciones", type=float)
    ap.add_argument("--convertir", metavar="ORIGEN:DESTINO")
    ap.add_argument("--formato", choices=["md", "html"], default="md")
    ap.add_argument("--salida")
    a = ap.parse_args()

    texto = pathlib.Path(a.archivo).read_text(encoding="utf-8")
    resultado = analizar(texto)

    print(f"Archivo: {a.archivo}")
    print(f"Estado:  {'válida' if resultado.valido else 'con errores'}")
    for d in resultado.errores + resultado.advertencias:
        print(f"  {d}")

    if not resultado.valido:
        return 1

    receta = resultado.receta
    if a.porciones is not None:
        receta, diags = escalar(receta, a.porciones)
        print(f"\nEscalado a {formatear_numero(a.porciones)} porciones:")
        for d in diags:
            print(f"  {d}")

    if a.convertir:
        try:
            origen, destino = a.convertir.split(":", 1)
        except ValueError:
            print("Usa ORIGEN:DESTINO, por ejemplo g:oz", file=sys.stderr)
            return 2
        receta, diags = convertir(receta, origen, destino)
        print(f"\nConversión {origen} -> {destino}:")
        for d in diags:
            print(f"  {d}")
        if diags:
            return 1

    documento = generar(receta, a.formato)
    print("\n--- Documento generado ---\n")
    if a.salida:
        pathlib.Path(a.salida).write_text(documento, encoding="utf-8")
        print(f"(escrito en {a.salida})")
    else:
        print(documento)
    return 0


if __name__ == "__main__":
    sys.exit(main())
