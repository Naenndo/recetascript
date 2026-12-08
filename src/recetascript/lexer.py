"""HT-04 · Analizador léxico. Cada token guarda su línea y columna (base 1)."""
from __future__ import annotations

from dataclasses import dataclass

from .errors import ErrorRecetaScript, error

SIMBOLOS = set(":,[].-")


@dataclass(frozen=True)
class Token:
    tipo: str  # STRING, NUMBER, WORD, SYMBOL, COMMENT, NEWLINE, EOF
    valor: object
    linea: int
    columna: int


def tokenizar(texto: str) -> list[Token]:
    tokens: list[Token] = []
    i, n = 0, len(texto)
    linea, col = 1, 1

    def fallo(codigo, msg, l, c):
        raise ErrorRecetaScript(error(codigo, msg, l, c))

    while i < n:
        ch = texto[i]
        if ch == "\r":
            i += 1
            continue
        if ch in " \t":
            i += 1; col += 1
            continue
        if ch == "\n":
            tokens.append(Token("NEWLINE", "\n", linea, col))
            i += 1; linea += 1; col = 1
            continue
        if ch == "#":
            j = i
            while j < n and texto[j] != "\n":
                j += 1
            tokens.append(Token("COMMENT", texto[i:j].rstrip("\r"), linea, col))
            col += j - i; i = j
            continue
        if ch == '"':
            j = i + 1
            while j < n and texto[j] not in '"\n':
                j += 1
            if j >= n or texto[j] != '"':
                fallo("LEX-002", "cadena sin cerrar", linea, col)
            tokens.append(Token("STRING", texto[i + 1:j], linea, col))
            col += j - i + 1; i = j + 1
            continue
        if ch.isdigit():
            j = i
            while j < n and texto[j].isdigit():
                j += 1
            if j + 1 < n and texto[j] == "." and texto[j + 1].isdigit():
                j += 1
                while j < n and texto[j].isdigit():
                    j += 1
            lex = texto[i:j]
            tokens.append(Token("NUMBER", float(lex) if "." in lex else int(lex), linea, col))
            col += j - i; i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (texto[j].isalnum() or texto[j] == "_"):
                j += 1
            tokens.append(Token("WORD", texto[i:j], linea, col))
            col += j - i; i = j
            continue
        if ch in SIMBOLOS:
            tokens.append(Token("SYMBOL", ch, linea, col))
            i += 1; col += 1
            continue
        fallo("LEX-001", "carácter no reconocido", linea, col)

    tokens.append(Token("EOF", None, linea, col))
    return tokens
