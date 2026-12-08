# Sprint 2 · Analizador y reglas básicas

Historias: HU-02, HU-03, HU-04, HU-05, HT-04, HT-05, HT-06, HT-07.

| Módulo | Historia | Archivo |
|---|---|---|
| Analizador léxico | HT-04 | `src/recetascript/lexer.py` |
| Analizador sintáctico + árbol | HT-05 | `parser.py`, `ast.py` |
| Módulo de errores | HT-06 | `errors.py` |
| Validador semántico | HT-07 | `semantic.py` |

## Códigos
LEX-001 carácter no reconocido · LEX-002 cadena sin cerrar ·
SIN-001 mal formado · SIN-002 ingrediente incompleto · SIN-003 cantidad con signo · SIN-004 falta sección ·
SEM-001 porciones ≤ 0 · SEM-002 tiempo total ≤ 0 (propuesto) · SEM-003 cantidad = 0 · SEM-004 unidad fuera del catálogo ·
SEM-005 ingrediente duplicado · SEM-006 ingrediente no declarado · SEM-007 numeración · SEM-008 duración no válida ·
SEM-W01 tiempo declarado ≠ suma · SEM-W02 ingrediente sin usar.
