"""Demostración del Sprint 2 (para capturas de pantalla).

Uso:
  python scripts/demo_sprint2.py ARCHIVO.receta             # análisis completo + receta
  python scripts/demo_sprint2.py ARCHIVO.receta --resumen   # solo el resultado
  python scripts/demo_sprint2.py ARCHIVO.receta --tokens    # solo léxico (HT-04)
  python scripts/demo_sprint2.py ARCHIVO.receta --arbol     # árbol de la receta (HT-05)
"""
import argparse
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from recetascript import analizar, tokenizar
from recetascript.ast import Duracion, Receta
from recetascript.errors import ErrorRecetaScript


def _num(v: float) -> str:
    """3.0 -> '3', 0.5 -> '0.5'"""
    return str(int(v)) if float(v).is_integer() else str(v)


def _duracion(d: Duracion) -> str:
    return f"{_num(d.valor)} {d.unidad}"


def imprimir_receta(r: Receta) -> None:
    """Muestra la receta tal cual fue interpretada."""
    print(f"Receta:    {r.nombre}")
    print(f"Porciones: {_num(r.porciones)}")
    print(f"Tiempo:    {_duracion(r.tiempo) if r.tiempo else '(no declarado)'}")
    print()
    print("Ingredientes:")
    for i in r.ingredientes:
        print(f"  - {_num(i.cantidad):>6} {i.unidad:<5} {i.nombre}")
    print()
    print("Pasos:")
    for p in r.pasos:
        linea = f"  {p.numero}. {p.accion}"
        if p.usa:
            linea += " [" + ", ".join(p.usa) + "]"
        if p.ajuste:
            linea += f" {p.ajuste}"
        if p.duracion:
            linea += f" por {_duracion(p.duracion)}"
        print(linea)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("archivo")
    ap.add_argument("--resumen", action="store_true",
                    help="no imprime la receta, solo el resultado")
    ap.add_argument("--tokens", action="store_true")
    ap.add_argument("--arbol", action="store_true")
    a = ap.parse_args()
    texto = pathlib.Path(a.archivo).read_text(encoding="utf-8")

    if a.tokens:
        try:
            for t in tokenizar(texto):
                print(f"{t.linea:>3}:{t.columna:<3} {t.tipo:<8} {t.valor!r}")
        except ErrorRecetaScript as e:
            print(e.diagnostico)
            return 1
        return 0

    r = analizar(texto)
    if a.arbol and r.receta:
        import pprint
        pprint.pprint(r.receta, width=100, sort_dicts=False)

    if r.valido and not a.resumen:
        imprimir_receta(r.receta)
        print()

    for d in r.errores + r.advertencias:
        print(d)
    if r.valido:
        print(f"OK: receta «{r.receta.nombre}» válida "
              f"({len(r.receta.ingredientes)} ingredientes, {len(r.receta.pasos)} pasos, "
              f"{len(r.advertencias)} advertencia(s))")
        return 0
    print(f"{len(r.errores)} error(es)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
