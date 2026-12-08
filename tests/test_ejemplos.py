"""Ejemplos oficiales de la especificación v0.1 (secciones 6 y 7)."""
import pathlib
import pytest
from recetascript import analizar

RAIZ = pathlib.Path(__file__).resolve().parents[1] / "docs"
VALIDOS = sorted((RAIZ / "ejemplos").glob("*.receta"))
INVALIDOS = sorted((RAIZ / "ejemplos_invalidos").glob("*.receta"))


def leer(p):
    return p.read_text(encoding="utf-8")


def test_hay_seis_ejemplos_validos():
    assert len(VALIDOS) == 6


@pytest.mark.parametrize("p", VALIDOS, ids=lambda p: p.stem)
def test_ejemplo_valido(p):
    r = analizar(leer(p))
    assert r.valido, [str(d) for d in r.errores]
    esperadas = ["SEM-W02", "SEM-W01"] if "advertencias" in p.stem else []
    assert [d.codigo for d in r.advertencias] == esperadas


@pytest.mark.parametrize("p", INVALIDOS, ids=lambda p: p.stem)
def test_ejemplo_invalido(p):
    r = analizar(leer(p))
    assert [d.codigo for d in r.errores] == [p.stem]
    assert r.errores[0].formato().startswith(f"Error [{p.stem}] línea ")
    if p.stem[:3] in ("LEX", "SIN"):
        assert r.receta is None          # léxico/sintáctico detienen el análisis


def test_reservadas_solo_minusculas_y_no_como_nombre():
    base = 'receta "A" porciones 1\ningredientes:\n  {} 1 g\npasos:\n  1. mezclar\n'
    assert analizar(base.format("tiempo")).errores[0].codigo == "SIN-001"
    assert analizar(base.format("Tiempo")).valido      # "Tiempo" no es reservada
    assert analizar(base.format("harina").replace("receta", "Receta")).errores[0].codigo == "SIN-001"


def test_paso_accion_una_palabra_y_ajuste():
    r = analizar('receta "A" porciones 1\ningredientes:\n  sal 1 g\npasos:\n  1. cocinar [sal] a fuego medio por 3 min\n')
    p = r.receta.pasos[0]
    assert (p.accion, p.usa, p.ajuste) == ("cocinar", ["sal"], "a fuego medio")


def test_sem002_unidad_invalida_en_tiempo_total():
    r = analizar('receta "A" porciones 1 tiempo 5 seg\ningredientes:\n  sal 1 g\npasos:\n  1. mezclar [sal]\n')
    assert r.errores[0].formato() == "Error [SEM-002] línea 1, columna 31: tiempo total no válido"
