# Manual de la notación RecetaScript

Manual breve de la versión 0.4 del lenguaje. Explica cómo escribir el
encabezado, los ingredientes y los pasos, muestra ejemplos válidos e inválidos
y describe la línea de comandos.

## 1. Estructura de una receta

Un archivo `.receta` contiene una sola receta con tres partes obligatorias:

```
receta "Hot cakes" porciones 4 tiempo 8 min
ingredientes:
  harina 200 g
  leche 250 ml
  huevo 2 pza
pasos:
  1. mezclar [harina, leche, huevo] por 5 min
  2. cocinar [huevo] a fuego medio por 3 min
```

La sangría no tiene significado: solo mejora la lectura. Las líneas vacías y
los comentarios que empiezan con `#` se ignoran.

### 1.1 Encabezado

```
receta "NOMBRE" porciones N [tiempo N min|h]
```

- El nombre va entre comillas dobles y no puede contener saltos de línea.
- `porciones` debe ser mayor que cero; admite decimales.
- `tiempo` es opcional. Su unidad debe ser `min` o `h`.

### 1.2 Ingredientes

```
ingredientes:
  NOMBRE CANTIDAD UNIDAD
```

- Un ingrediente por línea, con al menos uno.
- El nombre puede tener varias palabras (`aceite vegetal`, `flor de jamaica`).
- La cantidad es un número sin signo y mayor que cero.
- Unidades permitidas: `g`, `kg`, `ml`, `l`, `pza`, `taza`, `cda`, `cdta`.
- No se puede repetir un ingrediente; la comparación no distingue mayúsculas.

### 1.3 Pasos

```
pasos:
  N. ACCIÓN [INGREDIENTES] AJUSTE por DURACIÓN
```

- `N.` debe numerarse 1, 2, 3, … sin saltos ni repeticiones.
- La acción es una sola palabra (`mezclar`, `cocinar`, `hervir`).
- Los ingredientes entre corchetes son opcionales y deben estar declarados.
- El ajuste es opcional (`a fuego medio`, `finamente`) y termina en `por` o en
  el fin de línea.
- La duración es opcional y usa `por N min` o `por N h`, con N mayor que cero.

## 2. Códigos de error y advertencias

Formato: `Error [CÓDIGO] línea L, columna C: descripción`.
Las advertencias usan el prefijo `Advertencia` y no detienen el procesamiento.

| Código | Fase | Significado |
|---|---|---|
| LEX-001 | léxica | carácter no reconocido |
| LEX-002 | léxica | cadena sin cerrar |
| SIN-001 | sintáctica | se esperaba una palabra o símbolo |
| SIN-002 | sintáctica | ingrediente incompleto |
| SIN-003 | sintáctica | cantidad con signo |
| SIN-004 | sintáctica | falta una sección obligatoria |
| SEM-001 | semántica | porciones menores o iguales a cero |
| SEM-002 | semántica | tiempo total no válido |
| SEM-003 | semántica | cantidad igual a cero |
| SEM-004 | semántica | unidad fuera del catálogo |
| SEM-005 | semántica | ingrediente duplicado |
| SEM-006 | semántica | ingrediente usado en un paso y no declarado |
| SEM-007 | semántica | numeración de pasos incorrecta |
| SEM-008 | semántica | duración no válida |
| SEM-009 | semántica | conversión entre masa y volumen sin densidad |
| SEM-010 | semántica | unidad sin conversión |
| SEM-W01 | advertencia | tiempo declarado distinto de la suma de los pasos |
| SEM-W02 | advertencia | ingrediente declarado que ningún paso usa |
| SEM-W03 | advertencia | cantidad en piezas con fracción al escalar |

Si hay un error léxico o sintáctico se detiene el análisis y se muestra solo
ese error. Los errores semánticos se acumulan y se muestran todos juntos.

## 3. Ejemplos válidos

Los archivos están en `docs/ejemplos_manual/validos/`.

| Archivo | Qué demuestra | Resultado esperado |
|---|---|---|
| `V-01_hot_cakes.receta` | encabezado con tiempo, ajuste y duraciones | válida, sin advertencias |
| `V-02_guacamole.receta` | sin tiempo ni duraciones, cantidad decimal | válida, sin advertencias |
| `V-03_arroz_blanco.receta` | nombre de varias palabras y unidades taza/cda/cdta | válida, sin advertencias |
| `V-04_agua_de_jamaica.receta` | comentario al final de línea y paso sin ingredientes | válida, tiempo calculado 70 min |
| `V-05_huevos_con_advertencias.receta` | advertencias sin detener el procesamiento | válida, SEM-W01 y SEM-W02 |

Ejemplo de la salida esperada para `V-05`:

```
Advertencia [SEM-W02] línea 6, columna 3: el ingrediente «sal» está declarado pero ningún paso lo usa
Advertencia [SEM-W01]: el tiempo declarado (10 min) difiere de la suma de los pasos (5 min)
```

## 4. Ejemplos inválidos

Los archivos están en `docs/ejemplos_manual/invalidos/`.

| Archivo | Error | Mensaje esperado |
|---|---|---|
| `I-01_LEX-001.receta` | LEX-001 | carácter no reconocido |
| `I-02_LEX-002.receta` | LEX-002 | cadena sin cerrar |
| `I-03_SIN-001.receta` | SIN-001 | se esperaba el nombre de la receta entre comillas |
| `I-04_SEM-004.receta` | SEM-004 | la unidad no pertenece al catálogo |
| `I-05_SEM-006.receta` | SEM-006 | el paso 1 menciona el ingrediente «queso», que no está declarado |

## 5. Escalado y conversión

- Escalar: cada cantidad se multiplica por `nuevas porciones / porciones
  originales` y se redondea a 2 decimales. Si una cantidad en `pza` queda con
  fracción se muestra la advertencia SEM-W03.
- Convertir: se admiten `g↔oz`, `ml↔taza` y otras combinaciones dentro de la
  misma magnitud (`kg`, `l`). No se convierte entre masa y volumen sin la
  densidad del ingrediente, y `pza` no tiene conversión.

## 6. Línea de comandos

```
recetascript receta.receta
recetascript receta.receta --porciones 8
recetascript receta.receta --convertir g:oz --formato html
recetascript receta.receta --porciones 8 --convertir ml:taza --salida receta.md
recetascript receta.receta --tokens
recetascript receta.receta --arbol
```

| Opción | Efecto |
|---|---|
| `--porciones N` | escala la receta a N porciones |
| `--convertir O:D` | convierte la unidad O a D; se puede repetir |
| `--formato md\|html` | formato del documento (por omisión `md`) |
| `--salida ARCHIVO` | escribe el documento en ARCHIVO |
| `--tokens` | muestra el análisis léxico y termina |
| `--arbol` | muestra el árbol de la receta |

Códigos de salida: `0` sin errores, `1` errores en la receta, `2` error de uso
o de archivo. Con errores no se genera el documento.

## 7. Consejos rápidos

1. Empieza siempre con `receta "..." porciones N`.
2. Declara un ingrediente por línea, con cantidad y unidad.
3. Usa exactamente las unidades del catálogo.
4. Numera los pasos desde 1 sin saltos.
5. Verifica que todo ingrediente entre corchetes esté declarado.
6. Ejecuta `recetascript` y corrige los mensajes de arriba hacia abajo.
