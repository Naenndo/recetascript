# Sprint 4 · Tiempo total, manual y línea de comandos

Historias: HU-11, HU-12, HT-09.

| Módulo | Historia | Archivo |
|---|---|---|
| Cálculo del tiempo total | HU-11 | `tiempo.py`, `semantic.py`, `render.py` |
| Manual de la notación | HU-12 | `docs/manual.md`, `docs/ejemplos_manual/` |
| Línea de comandos | HT-09 | `cli.py`, `__main__.py` |

## Tiempo total
`suma_minutos(receta)` suma las duraciones de los pasos en minutos (`1 h = 60 min`).
`declarado_minutos(receta)` devuelve el tiempo del encabezado si es válido.
`tiempo_mostrado(receta)` elige el declarado y, si no existe, el calculado sin
advertencia. La diferencia entre declarado y calculado produce `SEM-W01`.

## Línea de comandos
```
recetascript ARCHIVO.receta [--porciones N] [--convertir ORIGEN:DESTINO]
                            [--formato md|html] [--salida ARCHIVO]
                            [--tokens] [--arbol]
```
Códigos de salida: `0` sin errores, `1` errores en la receta, `2` error de uso
o de archivo. También se puede ejecutar con `python -m recetascript`.

## Manual
`docs/manual.md` explica el encabezado, los ingredientes, los pasos, el catálogo
de unidades, los errores y las opciones de la CLI. Incluye 5 ejemplos válidos y
5 inválidos, cada uno con su resultado esperado; los archivos están en
`docs/ejemplos_manual/validos` y `docs/ejemplos_manual/invalidos`.
