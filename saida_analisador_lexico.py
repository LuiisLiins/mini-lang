from itertools import groupby

from minilang.tokens import Token


def imprimir_codigo_fonte(fonte: str) -> None:
    print("Código-fonte")
    print(fonte.rstrip("\n"))


def imprimir_tokens(tokens: list[Token]) -> None:
    print("\nSequência de tokens")
    for _, grupo in groupby(tokens, key=lambda token: token.linha):
        print(" ".join(str(token) for token in grupo))


def imprimir_erros_lexicos(erros: list[str]) -> None:
    print("\nDIAGNÓSTICOS LÉXICOS ENCONTRADOS:\n")
    for erro in erros:
        print(erro)
