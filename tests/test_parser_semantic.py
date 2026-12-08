import pytest
from recetascript import analizar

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


def primero(texto):
    r = analizar(texto)
    assert r.errores, "se esperaba al menos un error"
    return r.errores[0].formato()


def codigos(texto):
    r = analizar(texto)
    return [d.codigo for d in r.errores + r.advertencias]


def test_receta_valida_construye_arbol():
    r = analizar(BASE)
    assert r.valido and not r.advertencias
    assert r.receta.nombre == "Hot cakes" and r.receta.porciones == 4
    assert [i.nombre for i in r.receta.ingredientes] == ["harina", "leche", "huevo", "mantequilla"]
    p2 = r.receta.pasos[1]
    assert (p2.accion, p2.ajuste, p2.duracion.valor, p2.duracion.unidad) == ("cocinar", "a fuego medio", 3, "min")


def test_tiempo_opcional_y_comentarios():
    t = BASE.replace(" tiempo 8 min", "") + "# fin\n"
    assert analizar(t).valido


def test_ingrediente_multipalabra_y_decimal():
    t = BASE.replace("  huevo 2 pza", "  aceite de oliva 1.5 cda").replace("huevo", "aceite de oliva")
    r = analizar(t)
    assert r.valido and r.receta.ingredientes[2].nombre == "aceite de oliva"


# HU-02
def test_sin_nombre():
    assert primero(BASE.replace('"Hot cakes"', "")) == \
        "Error [SIN-001] línea 1, columna 9: se esperaba el nombre de la receta entre comillas"


@pytest.mark.parametrize("p", ["0", "-2"])
def test_sem001_porciones(p):
    assert primero(BASE.replace("porciones 4", f"porciones {p}")) == \
        "Error [SEM-001] línea 1, columna 30: las porciones deben ser mayores que cero"


# HU-03
def test_sin_cantidad_o_unidad():
    for malo in ("  harina g", "  harina 200"):
        t = BASE.replace("  harina 200 g", malo)
        r = analizar(t)
        assert r.errores[0].codigo == "SIN-002"
        assert r.errores[0].mensaje == "ingrediente incompleto, falta la cantidad o la unidad"


def test_sem005_duplicado():
    t = BASE.replace("  leche 250 ml", "  harina 250 g")
    assert primero(t) == "Error [SEM-005] línea 4, columna 3: el ingrediente ya fue declarado"


# HU-04
def test_sem007_numeracion():
    t = BASE.replace("  2. cocinar", "  3. cocinar")
    assert primero(t) == "Error [SEM-007] línea 9, columna 3: se esperaba el paso 2"


@pytest.mark.parametrize("dur", ["0 min", "-3 min", "3 seg"])
def test_sem008_duracion(dur):
    t = BASE.replace("por 3 min", f"por {dur}")
    assert "SEM-008" in codigos(t)
    assert "duración no válida" in primero(t)


def test_paso_con_horas():
    assert analizar(BASE.replace("por 3 min", "por 1 h").replace("tiempo 8 min", "tiempo 65 min")).advertencias == []


# HU-05
@pytest.mark.parametrize("u", ["g", "kg", "ml", "l", "pza", "taza", "cda", "cdta"])
def test_unidades_validas(u):
    assert analizar(BASE.replace("200 g", f"200 {u}")).valido


def test_sem004_unidad():
    assert primero(BASE.replace("200 g", "200 onza")) == \
        "Error [SEM-004] línea 3, columna 14: la unidad no pertenece al catálogo"


def test_sem003_cantidad_cero():
    assert primero(BASE.replace("200 g", "0 g")) == \
        "Error [SEM-003] línea 3, columna 10: la cantidad debe ser mayor que cero"


def test_sin003_cantidad_negativa():
    assert primero(BASE.replace("200 g", "-5 g")) == \
        "Error [SIN-003] línea 3, columna 10: se esperaba una cantidad numérica sin signo"


# HT-05
def test_sin001_programa_mal_formado():
    assert primero(BASE.replace("porciones 4", "4")) == "Error [SIN-001] línea 1, columna 20: se esperaba 'porciones'"


@pytest.mark.parametrize("quitar", ["ingredientes:", "pasos:"])
def test_sin004_seccion_faltante(quitar):
    if quitar == "ingredientes:":
        t = BASE.replace("ingredientes:\n  harina 200 g\n  leche 250 ml\n  huevo 2 pza\n  mantequilla 20 g\n", "")
    else:
        t = BASE.split("pasos")[0]
    assert primero(t).startswith("Error [SIN-004]")
    assert "falta una sección obligatoria" in primero(t)


def test_sin_dos_puntos_y_corchete():
    assert "SIN-001" in codigos(BASE.replace("ingredientes:", "ingredientes"))
    assert "SIN-001" in codigos(BASE.replace("huevo]", "huevo"))


# HU-06 / HT-07
def test_sem006_no_declarado():
    t = BASE.replace("[harina, leche, huevo]", "[harina, Queso, huevo]")
    assert primero(t) == ("Error [SEM-006] línea 8, columna 23: el paso 1 menciona "
                          "el ingrediente «queso», que no está declarado")


def test_ingredientes_sin_distinguir_mayusculas():
    assert analizar(BASE.replace("[harina,", "[HARINA,")).valido


def test_w02_no_usado_no_detiene():
    r = analizar(BASE.replace("  mantequilla 20 g", "  mantequilla 20 g\n  sal 1 cdta"))
    assert r.valido and r.advertencias[0].codigo == "SEM-W02"
    assert r.advertencias[0].formato().startswith("Advertencia [SEM-W02] línea 7")


def test_w01_tiempo_distinto():
    r = analizar(BASE.replace("tiempo 8 min", "tiempo 25 min"))
    assert r.valido
    assert r.advertencias[0].formato() == \
        "Advertencia [SEM-W01]: el tiempo declarado (25 min) difiere de la suma de los pasos (8 min)"


def test_varios_errores_semanticos_en_una_ejecucion():
    t = BASE.replace("porciones 4", "porciones 0").replace("200 g", "0 g").replace(", leche", ", crema")
    assert codigos(t)[:3] == ["SEM-001", "SEM-003", "SEM-006"]


# HU-07: léxico/sintáctico detienen el análisis (solo 1 error)
def test_error_lexico_detiene():
    r = analizar(BASE.replace("harina 200 g", "harina 200 g $").replace("leche", "leche @"))
    assert len(r.errores) == 1 and r.errores[0].codigo == "LEX-001" and r.receta is None
