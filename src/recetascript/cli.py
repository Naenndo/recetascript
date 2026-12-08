"""HT-09 · Línea de comandos de RecetaScript.

Uso:
    recetascript receta.receta
    recetascript receta.receta --porciones 8
    recetascript receta.receta --convertir g:oz --formato html
    recetascript receta.receta --porciones 8 --convertir ml:taza --salida salida.md

Ejecuta el análisis léxico, sintáctico y semántico, aplica las transformaciones
opcionales y genera la salida legible (HT-09 CA1-CA4). Códigos de salida:
0 sin errores, 1 errores en la receta, 2 error de uso o de archivo.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from . import analizar
from .convertir import convertir
from .escalar import escalar
from .errors import ErrorRecetaScript
from .lexer import tokenizar
from .render import generar
from .tiempo import formatear_numero


def _crear_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recetascript",
        description="Analiza una receta RecetaScript y genera una salida legible.",
    )
    parser.add_argument("archivo", help="ruta del archivo .receta")
    parser.add_argument("--version", action="version", version="RecetaScript 0.4.0")
    parser.add_argument("--porciones", type=float, metavar="N",
                        help="escala la receta a N porciones (HU-08)")
    parser.add_argument("--convertir", action="append", default=[], metavar="ORIGEN:DESTINO",
                        help="convierte unidades, por ejemplo g:oz o ml:taza (HU-09)")
    parser.add_argument("--formato", choices=["md", "html"], default="md",
                        help="formato de la salida legible (por omisión md)")
    parser.add_argument("--salida", metavar="ARCHIVO",
                        help="escribe el documento en ARCHIVO en lugar de la salida estándar")
    parser.add_argument("--tokens", action="store_true",
                        help="muestra los tokens del análisis léxico y termina (HT-04)")
    parser.add_argument("--arbol", action="store_true",
                        help="muestra el árbol de la receta (HT-05)")
    return parser


def _leer_archivo(ruta: str) -> str:
    return pathlib.Path(ruta).read_text(encoding="utf-8")


def _separar_conversion(texto: str) -> tuple[str, str]:
    if ":" not in texto:
        raise ValueError(f"conversión inválida «{texto}»: usa ORIGEN:DESTINO, por ejemplo g:oz")
    origen, destino = texto.split(":", 1)
    if not origen.strip() or not destino.strip():
        raise ValueError(f"conversión inválida «{texto}»: usa ORIGEN:DESTINO, por ejemplo g:oz")
    return origen.strip(), destino.strip()


def _imprimir_diagnosticos(diagnosticos) -> None:
    for diagnostico in diagnosticos:
        print(diagnostico, file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    args = _crear_parser().parse_args(argv)

    try:
        texto = _leer_archivo(args.archivo)
    except OSError as exc:
        print(f"No se pudo leer «{args.archivo}»: {exc}", file=sys.stderr)
        return 2

    if args.tokens:
        try:
            for token in tokenizar(texto):
                print(f"{token.linea:>3}:{token.columna:<3} {token.tipo:<8} {token.valor!r}")
        except ErrorRecetaScript as exc:
            print(exc.diagnostico, file=sys.stderr)
            return 1
        return 0

    resultado = analizar(texto)
    if args.arbol and resultado.receta is not None:
        import pprint
        pprint.pprint(resultado.receta, width=100, sort_dicts=False)

    _imprimir_diagnosticos(resultado.errores + resultado.advertencias)
    if not resultado.valido or resultado.receta is None:
        return 1

    receta = resultado.receta
    diagnosticos_extra = []

    if args.porciones is not None:
        receta, diagnosticos = escalar(receta, args.porciones)
        diagnosticos_extra.extend(diagnosticos)
        if any(d.severidad == "error" for d in diagnosticos):
            _imprimir_diagnosticos(diagnosticos_extra)
            return 1
        print(f"Porciones escaladas a {formatear_numero(receta.porciones)}.", file=sys.stderr)

    for texto_conversion in args.convertir:
        try:
            origen, destino = _separar_conversion(texto_conversion)
        except ValueError as exc:
            print(exc, file=sys.stderr)
            return 2
        receta, diagnosticos = convertir(receta, origen, destino)
        diagnosticos_extra.extend(diagnosticos)
        if any(d.severidad == "error" for d in diagnosticos):
            _imprimir_diagnosticos(diagnosticos_extra)
            return 1
        print(f"Unidades convertidas de {origen} a {destino}.", file=sys.stderr)

    _imprimir_diagnosticos(diagnosticos_extra)

    documento = generar(receta, args.formato)

    if args.salida:
        try:
            pathlib.Path(args.salida).write_text(documento, encoding="utf-8")
        except OSError as exc:
            print(f"No se pudo escribir «{args.salida}»: {exc}", file=sys.stderr)
            return 2
        print(f"Documento escrito en {args.salida}.", file=sys.stderr)
    else:
        sys.stdout.write(documento)

    return 0


if __name__ == "__main__":
    sys.exit(main())
