from typing import Any

from minilang.analisador_semantico import AnalisadorSemantico
from saida_analisador_sintatico import imprimir_arvore
from minilang.tokens_ast import (
    Atribuicao,
    Binaria,
    Booleano,
    Declaracao,
    Inteiro,
    Programa,
    Variavel,
)


def descrever_no_anotado(no: Any, analisador: AnalisadorSemantico) -> str:
    simbolo = analisador.vinculos.get(id(no))
    vinculo = simbolo.id if simbolo else "ERRO"
    tipo = analisador.tipos.get(id(no))
    anotacao = f": {tipo.value}" if tipo else ""

    if isinstance(no, Declaracao):
        return f"Decl({no.nome}) -> {vinculo}{anotacao}"
    elif isinstance(no, Atribuicao):
        destino = f"{simbolo.id} ({simbolo.tipo.value})" if simbolo else "ERRO"
        tipo_expressao = analisador.tipos[id(no.valor)].value
        return f"Atrib({no.nome}) -> {destino} [expr: {tipo_expressao}]"
    elif isinstance(no, Variavel):
        return f"Variavel({no.nome}) -> {vinculo}{anotacao}"
    elif isinstance(no, Binaria):
        return f"Binaria({no.operador}){anotacao}"
    elif isinstance(no, Inteiro):
        return f"Inteiro({no.valor}){anotacao}"
    elif isinstance(no, Booleano):
        return f"Booleano({str(no.valor).lower()}){anotacao}"
    else:
        return type(no).__name__


def imprimir_tabelas_simbolos(analisador: AnalisadorSemantico) -> None:
    print("\n" + "=" * 60)
    print("1. TABELAS DE SÍMBOLOS POR ESCOPO")
    print("=" * 60)

    for tabela in analisador.todas_tabelas:
        print(f"\n[Escopo {tabela.nome_escopo}]")
        if not tabela.simbolos:
            print("  (vazio)")
            continue

        print(f"  {'Símbolo':<8} | {'Nome':<15} | {'Tipo':<6} | {'Origem'}")
        print(f"  {'-'*8}-+-{'-'*15}-+-{'-'*6}-+-{'-'*8}")
        for simbolo in tabela.simbolos.values():
            print(f"  {simbolo.id:<8} | {simbolo.nome:<15} | {simbolo.tipo.value:<6} | {simbolo.origem}")


def imprimir_ast_anotada(programa: Programa, analisador: AnalisadorSemantico) -> None:
    print("\n" + "=" * 60)
    print("2. AST ANOTADA")
    print("=" * 60)
    print("Programa")
    imprimir_arvore(programa, lambda no: descrever_no_anotado(no, analisador))


def imprimir_erros_semanticos(analisador: AnalisadorSemantico) -> None:
    print("\n" + "=" * 60)
    print("3. DIAGNÓSTICOS SEMÂNTICOS")
    print("=" * 60)

    if not analisador.erros:
        print("Nenhum erro semântico encontrado.")

    for erro in analisador.erros:
        print(f"  {erro}")
