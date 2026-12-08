"""Árbol de la receta (sintaxis abstracta). Las posiciones son (línea, columna)."""
from __future__ import annotations

from dataclasses import dataclass, field

Pos = tuple[int, int]


@dataclass
class Duracion:
    valor: float
    unidad: str
    pos: Pos          # posición del número (o del signo)
    pos_unidad: Pos


@dataclass
class Ingrediente:
    nombre: str
    cantidad: float
    unidad: str
    pos: Pos
    pos_cantidad: Pos
    pos_unidad: Pos


@dataclass
class Paso:
    numero: int
    accion: str
    usa: list[str] = field(default_factory=list)          # ingredientes entre corchetes
    usa_pos: list[Pos] = field(default_factory=list)      # ubicación de cada uno
    ajuste: str = ""
    duracion: Duracion | None = None
    pos: Pos = (0, 0)


@dataclass
class Receta:
    nombre: str
    porciones: float
    pos_porciones: Pos
    tiempo: Duracion | None
    ingredientes: list[Ingrediente]
    pasos: list[Paso]
    pos: Pos = (1, 1)


def normalizar(nombre: str) -> str:
    """Nombre de ingrediente sin distinguir mayúsculas ni espacios repetidos."""
    return " ".join(nombre.lower().split())
