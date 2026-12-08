"""HT-06 · Módulo de errores único.

Formato de errores:       Error [CÓDIGO] línea L, columna C: descripción
Formato de advertencias:  Advertencia [CÓDIGO] línea L, columna C: descripción
(las advertencias sin ubicación omiten "línea L, columna C").
Prefijos: LEX (léxico), SIN (sintáctico), SEM (semántico).
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_CODIGO = re.compile(r"^(LEX|SIN|SEM)-(W?\d{2,3})$")


@dataclass(frozen=True)
class Diagnostico:
    codigo: str
    mensaje: str
    linea: int | None = None
    columna: int | None = None
    severidad: str = "error"  # "error" | "advertencia"

    def __post_init__(self) -> None:
        if not _CODIGO.match(self.codigo):
            raise ValueError(f"Código de diagnóstico inválido: {self.codigo}")
        if self.severidad not in ("error", "advertencia"):
            raise ValueError(f"Severidad inválida: {self.severidad}")

    @property
    def fase(self) -> str:
        return {"LEX": "léxico", "SIN": "sintáctico", "SEM": "semántico"}[self.codigo[:3]]

    def formato(self) -> str:
        prefijo = "Error" if self.severidad == "error" else "Advertencia"
        if self.linea is None:
            return f"{prefijo} [{self.codigo}]: {self.mensaje}"
        return f"{prefijo} [{self.codigo}] línea {self.linea}, columna {self.columna}: {self.mensaje}"

    def __str__(self) -> str:
        return self.formato()


def error(codigo: str, mensaje: str, linea: int | None = None, columna: int | None = None) -> Diagnostico:
    return Diagnostico(codigo, mensaje, linea, columna, "error")


def advertencia(codigo: str, mensaje: str, linea: int | None = None, columna: int | None = None) -> Diagnostico:
    return Diagnostico(codigo, mensaje, linea, columna, "advertencia")


class ErrorRecetaScript(Exception):
    """Error fatal (léxico o sintáctico): detiene el análisis (HU-07 CA2)."""

    def __init__(self, diagnostico: Diagnostico):
        super().__init__(diagnostico.formato())
        self.diagnostico = diagnostico
