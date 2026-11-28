from dataclasses import dataclass
from enum import Enum

class TipoToken(Enum):
    KW_INT = "KW_INT"
    KW_BOOL = "KW_BOOL"
    KW_PRINT = "KW_PRINT"
    KW_IF = "KW_IF"
    KW_ELSE = "KW_ELSE"
    KW_WHILE = "KW_WHILE"
    KW_TRUE = "KW_TRUE"
    KW_FALSE = "KW_FALSE"
    KW_AND = "KW_AND"
    KW_OR = "KW_OR"
    IDENT = "IDENT"
    INT_LITERAL = "INT_LITERAL"
    ASSIGN = "ASSIGN"
    PLUS = "PLUS"
    MINUS = "MINUS"
    STAR = "STAR"
    SLASH = "SLASH"
    EQUAL_EQUAL = "EQUAL_EQUAL"
    BANG_EQUAL = "BANG_EQUAL"
    LESS = "LESS"
    LESS_EQUAL = "LESS_EQUAL"
    GREATER = "GREATER"
    GREATER_EQUAL = "GREATER_EQUAL"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    SEMICOLON = "SEMICOLON"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"
    EOF = "EOF"


PALAVRAS_RESERVADAS = {
    "int": TipoToken.KW_INT,
    "bool": TipoToken.KW_BOOL,
    "print": TipoToken.KW_PRINT,
    "if": TipoToken.KW_IF,
    "else": TipoToken.KW_ELSE,
    "while": TipoToken.KW_WHILE,
    "True": TipoToken.KW_TRUE,
    "true": TipoToken.KW_TRUE,
    "False": TipoToken.KW_FALSE,
    "false": TipoToken.KW_FALSE,
    "AND": TipoToken.KW_AND,
    "and": TipoToken.KW_AND,
    "OR": TipoToken.KW_OR,
    "or": TipoToken.KW_OR,
}


SIMBOLOS_SIMPLES = {
    "+": TipoToken.PLUS,
    "-": TipoToken.MINUS,
    "*": TipoToken.STAR,
    "/": TipoToken.SLASH,
    "=": TipoToken.ASSIGN,
    "<": TipoToken.LESS,
    ">": TipoToken.GREATER,
    "(": TipoToken.LPAREN,
    ")": TipoToken.RPAREN,
    "{": TipoToken.LBRACE,
    "}": TipoToken.RBRACE,
    ";": TipoToken.SEMICOLON,
}


SIMBOLOS_DUPLOS = {
    "==": TipoToken.EQUAL_EQUAL,
    "!=": TipoToken.BANG_EQUAL,
    "<=": TipoToken.LESS_EQUAL,
    ">=": TipoToken.GREATER_EQUAL,
}


@dataclass(frozen=True)
class Token:
    tipo: TipoToken
    lexema: str
    linha: int
    coluna: int

    def __str__(self) -> str:
        return f'{self.tipo.value}("{self.lexema}") {self.linha}:{self.coluna}'