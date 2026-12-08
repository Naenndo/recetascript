# Sprint 3 · Verificación, escalado, conversión y salida

Historias: HU-06, HU-07, HU-08, HU-09, HU-10, HT-08.

| Módulo | Historia | Archivo |
|---|---|---|
| Verificación de ingredientes | HU-06 | `semantic.py` |
| Mensajes de error con ubicación | HU-07 | `errors.py` |
| Escalado de porciones | HU-08 | `escalar.py` |
| Conversión de unidades | HU-09 | `convertir.py` |
| Salida legible Markdown/HTML | HU-10 | `render.py` |
| Pruebas automáticas (CI) | HT-08 | `.github/workflows/ci.yml` |

## Códigos nuevos
- `SEM-W03` (advertencia) una cantidad en piezas queda con fracción al escalar.
- `SEM-009` conversión entre masa y volumen sin densidad.
- `SEM-010` unidad sin conversión (por ejemplo `pza`).

`SEM-003`, `SEM-006`, `SEM-W01` y `SEM-W02` ya existían desde el Sprint 2.

## Escalado
`escalar(receta, n)` multiplica cada cantidad por `n / porciones` y redondea a 2
decimales. Genera una copia; la receta original no se modifica. Con `n <= 0`
reporta `SEM-001`.

## Conversión
Factores: `1 oz = 28.3495 g`, `1 kg = 1000 g`, `1 l = 1000 ml`, `1 taza = 240 ml`.
Se admiten `g↔oz`, `ml↔taza` y las combinaciones dentro de la misma magnitud.
Entre masa y volumen se reporta `SEM-009`; con `pza` se reporta `SEM-010`.

## Salida
`generar(receta, "md" | "html")` produce título, porciones, tiempo, ingredientes
y pasos numerados. `generar_salida(resultado, formato)` devuelve `None` si hay
errores, de modo que nunca se genera un documento inválido.

## Pruebas y CI
`pytest` ejecuta 112 pruebas en la versión final (94 al cierre del Sprint 3).
El flujo de GitHub Actions ejecuta la misma suite en Python 3.10, 3.11 y 3.12
para cada `push` a `main` y cada pull request.
