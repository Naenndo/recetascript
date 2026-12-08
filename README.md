# RecetaScript

Notación (DSL) para modelar recetas de cocina. Procesadores de Lenguaje · UAdeO Culiacán.

## Instalación y pruebas
```
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -e ".[dev]"
pytest
```

## Uso desde Python
```python
from recetascript import analizar, generar_salida
r = analizar(open("hot_cakes.receta", encoding="utf-8").read())
for d in r.errores + r.advertencias:
    print(d)
if r.valido:
    print(generar_salida(r, "md"))
```

Un error léxico o sintáctico detiene el análisis; los semánticos se reportan
todos juntos. Las advertencias no detienen el procesamiento.

## Línea de comandos
```
recetascript docs/ejemplos/hot_cakes.receta
recetascript docs/ejemplos/hot_cakes.receta --porciones 8
recetascript docs/ejemplos/hot_cakes.receta --convertir g:oz --formato html
recetascript docs/ejemplos/hot_cakes.receta --salida hot_cakes.md
python -m recetascript docs/ejemplos/hot_cakes.receta --tokens
```

## Documentación
- `docs/manual.md`: manual de la notación con ejemplos válidos e inválidos.
- `docs/sprint2.md`, `docs/sprint3.md`, `docs/sprint4.md`: resumen de cada sprint.
- `docs/ejemplos/`: recetas válidas de la especificación v0.1.
- `docs/ejemplos_invalidos/`: una receta por código de error.
- `docs/ejemplos_manual/`: ejemplos usados por el manual.
