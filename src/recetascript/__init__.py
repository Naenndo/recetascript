"""RecetaScript: analizador léxico, sintáctico, semántico y utilidades.

Pipeline completo (Sprint 4):
    texto -> tokenizar -> parsear -> validar -> [escalar | convertir] -> generar
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .ast import Receta
from .convertir import convertir
from .errors import Diagnostico, ErrorRecetaScript
from .escalar import escalar
from .lexer import tokenizar
from .parser import parsear
from .render import generar
from .semantic import validar
from .tiempo import declarado_minutos, suma_minutos


@dataclass
class Resultado:
    receta: Receta | None
    errores: list[Diagnostico] = field(default_factory=list)
    advertencias: list[Diagnostico] = field(default_factory=list)

    @property
    def valido(self) -> bool:
        return not self.errores

    @property
    def tiempo_calculado(self) -> float | None:
        """Suma de las duraciones de los pasos, en minutos (HU-11)."""
        return suma_minutos(self.receta) if self.receta else None

    @property
    def tiempo_declarado(self) -> float | None:
        """Tiempo total del encabezado, en minutos, o None si no es válido."""
        return declarado_minutos(self.receta) if self.receta else None


def analizar(texto: str) -> Resultado:
    """Léxico -> sintáctico -> semántico.
    Un error léxico o sintáctico detiene el análisis (HU-07 CA2);
    los semánticos se reportan todos juntos (HT-07 CA3)."""
    try:
        receta = parsear(texto)
    except ErrorRecetaScript as e:
        return Resultado(None, [e.diagnostico])
    diags = validar(receta)
    return Resultado(receta,
                     [d for d in diags if d.severidad == "error"],
                     [d for d in diags if d.severidad == "advertencia"])


def generar_salida(resultado: Resultado, formato: str = "md") -> str | None:
    """Documento legible, o None si la receta tiene errores (HU-10 CA3)."""
    if not resultado.valido or resultado.receta is None:
        return None
    return generar(resultado.receta, formato)


__all__ = [
    "analizar", "Resultado", "tokenizar", "parsear", "validar",
    "escalar", "convertir", "generar", "generar_salida",
    "suma_minutos", "declarado_minutos",
    "Diagnostico", "ErrorRecetaScript",
]
