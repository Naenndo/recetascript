"""HU-11, HU-12 y HT-09 · Sprint 4."""
import pytest

from recetascript import analizar, generar_salida
from recetascript.tiempo import formatear_minutos, suma_minutos, tiempo_mostrado

BASE = '''receta "Hot cakes" porciones 4 tiempo 8 min
ingredientes:
  harina 200 g
  leche 250 ml
  huevo 2 pza
  mantequilla 20 g
pasos:
  1. mezclar [harina, leche, huevo] por 5 min
  2. cocinar [mantequilla] a fuego medio por 3 min
'''


# ---------------------------------------------------------------- HU-11
def test_tiempo_calculado_suma_minutos():
    r = analizar(BASE)
    assert r.tiempo_calculado == 8
    assert r.tiempo_declarado == 8


def test_tiempo_calculado_mezcla_horas_y_minutos():
    texto = BASE.replace("por 5 min", "por 1 h").replace("por 3 min", "por 30 min")
    r = analizar(texto)
    assert suma_minutos(r.receta) == 90


def test_w01_tiempo_declarado_distinto():
    r = analizar(BASE.replace("tiempo 8 min", "tiempo 25 min"))
    assert r.valido
    assert [d.codigo for d in r.advertencias] == ["SEM-W01"]
    assert r.advertencias[0].formato() == (
        "Advertencia [SEM-W01]: el tiempo declarado (25 min) difiere "
        "de la suma de los pasos (8 min)"
    )


def test_sin_tiempo_declarado_muestra_calculado_sin_advertencia():
    texto = BASE.replace(" tiempo 8 min", "")
    r = analizar(texto)
    assert r.valido and r.advertencias == []
    assert r.tiempo_declarado is None
    assert r.tiempo_calculado == 8
    assert "**Tiempo calculado:** 8 min" in generar_salida(r)
    assert "SEM-W01" not in generar_salida(r)


def test_tiempo_mostrado_prefiere_declarado():
    r = analizar(BASE.replace("tiempo 8 min", "tiempo 10 min"))
    etiqueta, valor = tiempo_mostrado(r.receta)
    assert (etiqueta, valor) == ("Tiempo total", 10)


def test_formatear_minutos():
    assert formatear_minutos(8) == "8 min"
    assert formatear_minutos(2.5) == "2.5 min"
    assert formatear_minutos(90) == "90 min"


# ---------------------------------------------------------------- HU-12
def test_manual_tiene_cinco_ejemplos_validos():
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1] / "docs" / "ejemplos_manual"
    validos = sorted((raiz / "validos").glob("*.receta"))
    assert len(validos) == 5
    for archivo in validos:
        r = analizar(archivo.read_text(encoding="utf-8"))
        assert r.valido, [str(d) for d in r.errores]


def test_manual_tiene_cinco_ejemplos_invalidos():
    from pathlib import Path
    raiz = Path(__file__).resolve().parents[1] / "docs" / "ejemplos_manual" / "invalidos"
    invalidos = sorted(raiz.glob("*.receta"))
    assert len(invalidos) == 5
    for archivo in invalidos:
        codigo_esperado = archivo.stem.split("_")[1]
        r = analizar(archivo.read_text(encoding="utf-8"))
        assert [d.codigo for d in r.errores] == [codigo_esperado]
