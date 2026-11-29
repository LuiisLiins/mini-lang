from dataclasses import dataclass
from typing import Any


VERSAO_FORMATO = "minilang-bytecode/1"

OPERADORES_BINARIOS = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "<": "LT",
    "<=": "LE",
    ">": "GT",
    ">=": "GE",
    "==": "EQ",
    "!=": "NE",
    "AND": "AND",
    "OR": "OR",
}


@dataclass(frozen=True)
class Instrucao:
    opcode: str
    argumento: Any = None
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        if self.argumento is None:
            return self.opcode
        elif isinstance(self.argumento, bool):
            return f"{self.opcode} {str(self.argumento).lower()}"
        else:
            return f"{self.opcode} {self.argumento}"
