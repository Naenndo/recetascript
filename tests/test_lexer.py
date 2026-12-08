import pytest
from recetascript.errors import ErrorRecetaScript
from recetascript.lexer import tokenizar


def test_tokens_con_linea_y_columna():
    toks = tokenizar('receta "Hot cakes"\n  harina 200 # nota')
    assert [(t.tipo, t.linea, t.columna) for t in toks] == [
        ("WORD", 1, 1), ("STRING", 1, 8), ("NEWLINE", 1, 19),
        ("WORD", 2, 3), ("NUMBER", 2, 10), ("COMMENT", 2, 14), ("EOF", 2, 20)]


def test_reconoce_tipos():
    tipos = {t.tipo for t in tokenizar('a "b" 3 2.5 : # c')}
    assert {"WORD", "STRING", "NUMBER", "SYMBOL", "COMMENT"} <= tipos


def test_numeros_enteros_y_decimales():
    nums = [t.valor for t in tokenizar("3 2.5") if t.tipo == "NUMBER"]
    assert nums == [3, 2.5]


def test_paso_numero_punto_no_es_decimal():
    assert [t.tipo for t in tokenizar("1. mezclar")][:3] == ["NUMBER", "SYMBOL", "WORD"]


def test_lex001_caracter_no_reconocido():
    with pytest.raises(ErrorRecetaScript) as e:
        tokenizar('receta "A" porciones 2 $')
    assert e.value.diagnostico.formato() == "Error [LEX-001] línea 1, columna 24: carácter no reconocido"


def test_lex002_cadena_sin_cerrar():
    with pytest.raises(ErrorRecetaScript) as e:
        tokenizar('receta "Hot cakes\nporciones 4')
    assert e.value.diagnostico.formato() == "Error [LEX-002] línea 1, columna 8: cadena sin cerrar"
