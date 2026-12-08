"""HU-06, HU-07, HU-08, HU-09 y HU-10 · Sprint 3."""
import pytest

from recetascript import analizar, escalar, convertir, generar_salida
from recetascript.render import a_html, a_markdown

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


def receta(texto=BASE):
    return analizar(texto).receta


# ---------------------------------------------------------------- HU-06
def test_sem006_ingrediente_no_declarado_con_mayusculas():
    r = analizar(BASE.replace("[harina, leche, huevo]", "[harina, QUESO, huevo]"))
    assert [d.codigo for d in r.errores] == ["SEM-006"]
    assert r.errores[0].formato() == (
        "Error [SEM-006] línea 8, columna 23: el paso 1 menciona "
        "el ingrediente «queso», que no está declarado"
    )


def test_w02_ingrediente_declarado_sin_usar_no_detiene():
    r = analizar(BASE.replace("  mantequilla 20 g", "  mantequilla 20 g\n  sal 1 cdta"))
    assert r.valido
    assert [d.codigo for d in r.advertencias] == ["SEM-W02"]
    assert "«sal»" in r.advertencias[0].mensaje
    assert r.advertencias[0].formato().startswith("Advertencia [SEM-W02] línea 7")


def test_ingredientes_comparados_sin_mayusculas():
    r = analizar(BASE.replace("[harina, leche, huevo]", "[HARINA, Leche, HUEVO]"))
    assert r.valido and not r.advertencias


# ---------------------------------------------------------------- HU-07
def test_formato_unico_de_error_con_ubicacion():
    r = analizar(BASE.replace("porciones 4", "porciones 0"))
    d = r.errores[0]
    assert (d.codigo, d.linea, d.columna) == ("SEM-001", 1, 30)
    assert d.formato() == ("Error [SEM-001] línea 1, columna 30: "
                           "las porciones deben ser mayores que cero")


def test_varios_errores_semanticos_en_una_sola_ejecucion():
    texto = (BASE.replace("porciones 4", "porciones 0")
                 .replace("200 g", "0 g")
                 .replace("[harina, leche, huevo]", "[harina, crema, huevo]"))
    r = analizar(texto)
    assert [d.codigo for d in r.errores] == ["SEM-001", "SEM-003", "SEM-006"]


# ---------------------------------------------------------------- HU-08
def test_escalar_duplicar_porciones():
    nueva, diags = escalar(receta(), 8)
    assert diags == []
    assert nueva.porciones == 8
    assert nueva.ingredientes[0].cantidad == 400
    assert nueva.ingredientes[1].cantidad == 500
    assert nueva.ingredientes[2].cantidad == 4
    assert nueva.ingredientes[3].cantidad == 40


def test_escalar_reducir_a_la_mitad():
    nueva, diags = escalar(receta(), 2)
    assert diags == []
    assert nueva.ingredientes[0].cantidad == 100
    assert nueva.ingredientes[2].cantidad == 1


def test_escalar_mismas_porciones_no_cambia():
    original = receta()
    nueva, diags = escalar(original, 4)
    assert diags == []
    assert [(i.nombre, i.cantidad) for i in nueva.ingredientes] == \
        [(i.nombre, i.cantidad) for i in original.ingredientes]


def test_escalar_redondea_a_dos_decimales():
    texto = BASE.replace("  harina 200 g", "  harina 100 g")
    nueva, _ = escalar(analizar(texto).receta, 3)   # 100 * 3/4 = 75.0
    assert nueva.ingredientes[0].cantidad == 75.0
    nueva, _ = escalar(analizar(texto).receta, 1)   # 100 * 1/4 = 25.0
    assert nueva.ingredientes[0].cantidad == 25.0


def test_escalar_piezas_con_fraccion_emite_w03():
    texto = BASE.replace("  huevo 2 pza", "  huevo 1 pza")
    nueva, diags = escalar(analizar(texto).receta, 2)   # 0.5 pza
    assert nueva.ingredientes[2].cantidad == 0.5
    assert [d.codigo for d in diags] == ["SEM-W03"]
    assert "«huevo»" in diags[0].mensaje
    assert diags[0].formato().startswith("Advertencia [SEM-W03] línea 5")


@pytest.mark.parametrize("nuevas", [0, -1])
def test_escalar_porciones_invalidas(nuevas):
    nueva, diags = escalar(receta(), nuevas)
    assert [d.codigo for d in diags] == ["SEM-001"]
    assert diags[0].formato() == ("Error [SEM-001] línea 1, columna 30: "
                                  "las porciones deben ser mayores que cero")
    assert nueva.porciones == 4


# ---------------------------------------------------------------- HU-09
def test_convertir_g_a_oz():
    nueva, diags = convertir(receta(), "g", "oz")
    assert diags == []
    assert nueva.ingredientes[0].unidad == "oz"
    assert nueva.ingredientes[0].cantidad == 7.05       # 200 g
    assert nueva.ingredientes[3].cantidad == 0.71       # 20 g


def test_convertir_oz_a_g():
    texto = BASE.replace("  harina 200 g", "  harina 7.05 oz")
    nueva, diags = convertir(analizar(texto).receta, "oz", "g")
    assert diags == []
    assert nueva.ingredientes[0].unidad == "g"
    assert nueva.ingredientes[0].cantidad == 199.86


def test_convertir_ml_a_taza():
    nueva, diags = convertir(receta(), "ml", "taza")
    assert diags == []
    assert nueva.ingredientes[1].unidad == "taza"
    assert nueva.ingredientes[1].cantidad == 1.04        # 250 ml


def test_convertir_taza_a_ml():
    texto = BASE.replace("  leche 250 ml", "  leche 1 taza")
    nueva, diags = convertir(analizar(texto).receta, "taza", "ml")
    assert diags == []
    assert nueva.ingredientes[1].unidad == "ml"
    assert nueva.ingredientes[1].cantidad == 240


def test_convertir_masa_a_volumen_informada():
    original = receta()
    nueva, diags = convertir(original, "g", "ml")
    assert nueva.porciones == original.porciones
    assert [i.unidad for i in nueva.ingredientes] == [i.unidad for i in original.ingredientes]
    assert len(diags) == 1 and diags[0].codigo == "SEM-009"
    assert diags[0].mensaje == (
        "No se puede convertir de g a ml porque requiere la densidad del ingrediente"
    )


def test_convertir_pza_sin_conversion():
    _, diags = convertir(receta(), "pza", "g")
    assert [d.codigo for d in diags] == ["SEM-010"]
    assert diags[0].mensaje == "La unidad pza no tiene conversión"


def test_convertir_unidad_desconocida():
    _, diags = convertir(receta(), "g", "onza")
    assert [d.codigo for d in diags] == ["SEM-010"]
    assert diags[0].mensaje == "La unidad onza no tiene conversión"


# ---------------------------------------------------------------- HU-10
def test_markdown_estructura_completa():
    assert a_markdown(receta()) == '''# Hot cakes

**Porciones:** 4  
**Tiempo total:** 8 min

## Ingredientes

- **harina** — 200 g
- **leche** — 250 ml
- **huevo** — 2 pza
- **mantequilla** — 20 g

## Pasos

1. mezclar [harina, leche, huevo] por 5 min
2. cocinar [mantequilla] a fuego medio por 3 min
'''


def test_html_estructura_completa():
    html = a_html(receta())
    assert "<h1>Hot cakes</h1>" in html
    assert "<strong>harina</strong> — 200 g" in html
    assert "<li>1. mezclar [harina, leche, huevo] por 5 min</li>" in html


def test_sin_salida_si_hay_errores():
    r = analizar(BASE.replace("porciones 4", "porciones 0"))
    assert generar_salida(r, "md") is None
    assert generar_salida(r, "html") is None


def test_salida_con_errores_muestra_diagnosticos():
    r = analizar(BASE.replace("200 g", "200 oz"))
    assert not r.valido
    assert r.errores[0].codigo == "SEM-004"
    assert generar_salida(r) is None
