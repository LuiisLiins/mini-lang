from itertools import groupby

from analisador_lexico.tokens import Token

def imprimirCodigoFonte(fonte: str) -> None:
    print("Código-fonte")
    print(fonte.rstrip("\n"))

def imprimirTokens(tokens: list[Token]) -> None:
    print("\nSequência de tokens")
    for _, grupo in groupby(tokens, key=lambda token: token.linha):
        print(" ".join(str(token) for token in grupo))

def imprimirErrosLexicos(erros: list[str]) -> None:
    print("\nDIAGNÓSTICOS LÉXICOS ENCONTRADOS:\n")
    for erro in erros:
        print(erro)
