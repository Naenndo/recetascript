"""HT-05 · Analizador sintáctico (descenso recursivo).

Gramática (concreta):

  receta       := 'receta' STRING 'porciones' NUM ['tiempo' NUM UNIDAD] FIN
                  'ingredientes' ':' FIN ingrediente+
                  'pasos' ':' FIN paso+
  ingrediente  := PALABRA+ NUM UNIDAD FIN
  paso         := NUM '.' PALABRA ['[' lista ']'] [PALABRA+] ['por' NUM UNIDAD] FIN
  lista        := PALABRA+ (',' PALABRA+)*
  FIN          := salto de línea | EOF        # los comentarios (# ...) se ignoran
"""
from __future__ import annotations

from .ast import Duracion, Ingrediente, Paso, Receta
from .errors import ErrorRecetaScript, error
from .lexer import Token, tokenizar

SECCIONES = {"ingredientes", "pasos"}
RESERVADAS = {"receta", "porciones", "tiempo", "ingredientes", "pasos", "por"}


class Parser:
    def __init__(self, tokens: list[Token]):
        self.toks = [t for t in tokens if t.tipo != "COMMENT"]
        self.i = 0

    # ---- utilidades -------------------------------------------------
    @property
    def cur(self) -> Token:
        return self.toks[self.i]

    def avanzar(self) -> Token:
        t = self.toks[self.i]
        if t.tipo != "EOF":
            self.i += 1
        return t

    def es_palabra(self, v: str) -> bool:
        return self.cur.tipo == "WORD" and self.cur.valor == v   # reservadas: solo minúsculas

    def es_simbolo(self, s: str) -> bool:
        return self.cur.tipo == "SYMBOL" and self.cur.valor == s

    def fallo(self, codigo: str, msg: str, tok: Token | None = None):
        t = tok or self.cur
        raise ErrorRecetaScript(error(codigo, msg, t.linea, t.columna))

    def saltar_saltos(self) -> None:
        while self.cur.tipo == "NEWLINE":
            self.avanzar()

    def fin_de_linea(self) -> None:
        if self.cur.tipo == "EOF":
            return
        if self.cur.tipo != "NEWLINE":
            self.fallo("SIN-001", "se esperaba el fin de la línea")
        self.saltar_saltos()

    def esperar_palabra(self, v: str) -> Token:
        if not self.es_palabra(v):
            self.fallo("SIN-001", f"se esperaba '{v}'")
        return self.avanzar()

    def numero(self, msg: str, con_signo: bool = False):
        """Devuelve (valor, pos). Con signo opcional solo para porciones y duraciones
        (el validador semántico las rechaza con SEM-001 / SEM-008)."""
        inicio = self.cur
        signo = 1
        if con_signo and self.es_simbolo("-"):
            self.avanzar(); signo = -1
        if self.cur.tipo != "NUMBER":
            self.fallo("SIN-001", msg)
        t = self.avanzar()
        return signo * t.valor, (inicio.linea, inicio.columna)

    def duracion(self, msg_num: str, msg_unidad: str) -> Duracion:
        valor, pos = self.numero(msg_num, con_signo=True)
        if self.cur.tipo != "WORD" or self.es_palabra("por"):
            self.fallo("SIN-001", msg_unidad)
        u = self.avanzar()
        return Duracion(valor, u.valor, pos, (u.linea, u.columna))

    # ---- gramática --------------------------------------------------
    def parse(self) -> Receta:
        self.saltar_saltos()
        ini = self.esperar_palabra("receta")
        if self.cur.tipo != "STRING":
            self.fallo("SIN-001", "se esperaba el nombre de la receta entre comillas")
        nombre = self.avanzar().valor
        self.esperar_palabra("porciones")
        porciones, ppos = self.numero("se esperaba el número de porciones", con_signo=True)
        tiempo = None
        if self.es_palabra("tiempo"):
            self.avanzar()
            tiempo = self.duracion("se esperaba la cantidad de tiempo total",
                                   "se esperaba la unidad de tiempo (min o h)")
        self.fin_de_linea()

        self.seccion("ingredientes")
        ingredientes = []
        while not (self.es_palabra("pasos") or self.cur.tipo == "EOF"):
            ingredientes.append(self.ingrediente())
        if not ingredientes:
            self.fallo("SIN-001", "se esperaba al menos un ingrediente")

        self.seccion("pasos")
        pasos = []
        while self.cur.tipo != "EOF":
            pasos.append(self.paso())
        if not pasos:
            self.fallo("SIN-001", "se esperaba al menos un paso")

        return Receta(nombre, porciones, ppos, tiempo, ingredientes, pasos, (ini.linea, ini.columna))

    def seccion(self, nombre: str) -> None:
        if not self.es_palabra(nombre):
            if self.cur.tipo == "EOF" or (self.cur.tipo == "WORD" and self.cur.valor in SECCIONES):
                self.fallo("SIN-004", "falta una sección obligatoria")
            self.fallo("SIN-001", f"se esperaba '{nombre}:'")
        self.avanzar()
        if not self.es_simbolo(":"):
            self.fallo("SIN-001", "se esperaba ':'")
        self.avanzar()
        self.fin_de_linea()

    def ingrediente(self) -> Ingrediente:
        inicio = self.cur
        palabras = []
        while self.cur.tipo == "WORD":
            self.no_reservada()
            palabras.append(self.avanzar().valor)
        if not palabras:
            self.fallo("SIN-001", "se esperaba el nombre del ingrediente")
        if self.es_simbolo("-"):
            self.fallo("SIN-003", "se esperaba una cantidad numérica sin signo")
        if self.cur.tipo != "NUMBER":
            self.fallo("SIN-002", "ingrediente incompleto, falta la cantidad o la unidad")
        cant = self.avanzar()
        if self.cur.tipo != "WORD":
            self.fallo("SIN-002", "ingrediente incompleto, falta la cantidad o la unidad")
        uni = self.avanzar()
        self.fin_de_linea()
        return Ingrediente(" ".join(palabras), cant.valor, uni.valor,
                           (inicio.linea, inicio.columna), (cant.linea, cant.columna),
                           (uni.linea, uni.columna))

    def paso(self) -> Paso:
        if self.cur.tipo != "NUMBER":
            self.fallo("SIN-001", "se esperaba el número del paso")
        num = self.avanzar()
        if not isinstance(num.valor, int):
            self.fallo("SIN-001", "se esperaba un número entero para el paso", num)
        if not self.es_simbolo("."):
            self.fallo("SIN-001", "se esperaba '.' después del número del paso")
        self.avanzar()

        if self.cur.tipo != "WORD" or self.cur.valor in RESERVADAS:
            self.fallo("SIN-001", "se esperaba la acción del paso")
        accion = self.avanzar().valor
        usa, usa_pos = [], []
        if self.es_simbolo("["):
            self.avanzar()
            usa, usa_pos = self.lista()
        ajuste = " ".join(self.palabras())

        dur = None
        if self.es_palabra("por"):
            self.avanzar()
            dur = self.duracion("se esperaba la duración después de 'por'",
                                "se esperaba la unidad de la duración (min o h)")
        self.fin_de_linea()
        return Paso(num.valor, accion, usa, usa_pos, ajuste, dur, (num.linea, num.columna))

    def no_reservada(self) -> None:
        if self.cur.valor in RESERVADAS:
            self.fallo("SIN-001", f"no se puede usar la palabra reservada '{self.cur.valor}' como nombre")

    def palabras(self) -> list[str]:
        """PALABRA+ hasta 'por', símbolo o fin de línea (nombre o ajuste)."""
        out = []
        while self.cur.tipo == "WORD" and not self.es_palabra("por"):
            self.no_reservada()
            out.append(self.avanzar().valor)
        return out

    def lista(self):
        nombres, posiciones = [], []
        while True:
            ini = self.cur
            pal = self.palabras()
            if not pal:
                self.fallo("SIN-001", "se esperaba el nombre de un ingrediente")
            nombres.append(" ".join(pal)); posiciones.append((ini.linea, ini.columna))
            if self.es_simbolo(","):
                self.avanzar(); continue
            if self.es_simbolo("]"):
                self.avanzar(); return nombres, posiciones
            self.fallo("SIN-001", "se esperaba ',' o ']'")


def parsear(texto: str) -> Receta:
    return Parser(tokenizar(texto)).parse()
