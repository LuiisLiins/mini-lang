from typing import Any

from minilang.tokens_ast import (
    Atribuicao,
    Binaria,
    Bloco,
    Booleano,
    Declaracao,
    Enquanto,
    Inteiro,
    Programa,
    Saida,
    Se,
    Variavel,
)


def filhos_de(no: Any) -> list:
    if isinstance(no, Programa):
        return no.declaracoes
    elif isinstance(no, Atribuicao):
        return [no.valor]
    elif isinstance(no, Saida):
        return [no.expressao]
    elif isinstance(no, Bloco):
        return no.instrucoes
    elif isinstance(no, Se):
        return [filho for filho in (no.condicao, no.entao, no.senao) if filho is not None]
    elif isinstance(no, Enquanto):
        return [no.condicao, no.corpo]
    elif isinstance(no, Binaria):
        return [no.esquerda, no.direita]
    else:
        return []


def descrever_no(no: Any) -> str:
    if isinstance(no, Declaracao):
        return f"Declaracao (tipo {no.tipo}, nome {no.nome})"
    elif isinstance(no, Atribuicao):
        return f"Atribuicao (destino {no.nome})"
    elif isinstance(no, Variavel):
        return f"Variavel ({no.nome})"
    elif isinstance(no, Binaria):
        return f"Binaria ({no.operador})"
    elif isinstance(no, Inteiro):
        return f"Inteiro ({no.valor})"
    elif isinstance(no, Booleano):
        return f"Booleano ({str(no.valor).lower()})"
    else:
        return type(no).__name__


def imprimir_arvore(no: Any, descrever, prefixo: str = "") -> None:
    filhos = filhos_de(no)

    for indice, filho in enumerate(filhos):
        eh_ultimo = indice == len(filhos) - 1
        print(f"{prefixo}{'└─ ' if eh_ultimo else '├─ '}{descrever(filho)}")
        imprimir_arvore(filho, descrever, prefixo + ("   " if eh_ultimo else "│  "))


def imprimir_ast(programa: Programa) -> None:
    print("\nAST")
    print("Programa")
    imprimir_arvore(programa, descrever_no)


def imprimir_erro_sintatico(erro: SyntaxError) -> None:
    print("\nERRO SINTÁTICO:\n")
    print(erro)
