"""HT-09 · Pruebas de la línea de comandos."""
from pathlib import Path

from recetascript.cli import main

RAIZ = Path(__file__).resolve().parents[1]
RECETA = RAIZ / "docs" / "ejemplos" / "hot_cakes.receta"
INVALIDA = RAIZ / "docs" / "ejemplos_invalidos" / "LEX-001.receta"


def test_cli_receta_valida(capsys):
    assert main([str(RECETA)]) == 0
    salida = capsys.readouterr()
    assert salida.out.startswith("# Hot cakes")
    assert "## Ingredientes" in salida.out
    assert "1. mezclar [harina, leche, huevo] por 5 min" in salida.out


def test_cli_receta_invalida_no_genera_documento(capsys):
    assert main([str(INVALIDA)]) == 1
    salida = capsys.readouterr()
    assert salida.out == ""
    assert "Error [LEX-001] línea" in salida.err


def test_cli_escala_porciones(capsys):
    assert main([str(RECETA), "--porciones", "8"]) == 0
    salida = capsys.readouterr()
    assert "**Porciones:** 8" in salida.out
    assert "**harina** — 400 g" in salida.out
    assert "Porciones escaladas a 8" in salida.err


def test_cli_convierte_unidades(capsys):
    assert main([str(RECETA), "--convertir", "g:oz"]) == 0
    salida = capsys.readouterr()
    assert "**harina** — 7.05 oz" in salida.out
    assert "**mantequilla** — 0.71 oz" in salida.out


def test_cli_formato_html(capsys):
    assert main([str(RECETA), "--formato", "html"]) == 0
    salida = capsys.readouterr()
    assert "<!DOCTYPE html>" in salida.out
    assert "<h1>Hot cakes</h1>" in salida.out


def test_cli_escribe_archivo_de_salida(tmp_path, capsys):
    destino = tmp_path / "hot_cakes.md"
    assert main([str(RECETA), "--salida", str(destino)]) == 0
    assert destino.read_text(encoding="utf-8").startswith("# Hot cakes")
    salida = capsys.readouterr()
    assert salida.out == ""
    assert "Documento escrito" in salida.err


def test_cli_archivo_inexistente(capsys):
    assert main(["no_existe.receta"]) == 2
    assert "No se pudo leer" in capsys.readouterr().err


def test_cli_conversion_mal_escrita(capsys):
    assert main([str(RECETA), "--convertir", "goz"]) == 2
    assert "conversión inválida" in capsys.readouterr().err


def test_cli_conversion_imposible(capsys):
    assert main([str(RECETA), "--convertir", "g:ml"]) == 1
    salida = capsys.readouterr()
    assert "No se puede convertir de g a ml" in salida.err
    assert salida.out == ""


def test_cli_tokens(capsys):
    assert main([str(RECETA), "--tokens"]) == 0
    salida = capsys.readouterr()
    assert "STRING" in salida.out and "'receta'" in salida.out
