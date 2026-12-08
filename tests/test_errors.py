import pytest
from recetascript.errors import advertencia, error, Diagnostico


def test_formato_error():
    assert error("SEM-001", "x", 2, 5).formato() == "Error [SEM-001] línea 2, columna 5: x"


def test_formato_advertencia():
    assert advertencia("SEM-W01", "x").formato() == "Advertencia [SEM-W01]: x"
    assert advertencia("SEM-W02", "x", 1, 1).formato() == "Advertencia [SEM-W02] línea 1, columna 1: x"


@pytest.mark.parametrize("c", ["LEX-001", "SIN-004", "SEM-008"])
def test_prefijos_validos(c):
    assert error(c, "m", 1, 1).codigo == c


def test_prefijo_invalido():
    with pytest.raises(ValueError):
        Diagnostico("XYZ-001", "m")
