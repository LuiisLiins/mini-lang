from typing import Any

from analisador_semantico.analisador_semantico import AnalisadorSemantico
from analisador_sintatico.saida_analisador_sintatico import imprimirArvore
from analisador_sintatico.tokens_ast import (
    Atribuicao,
    Binaria,
    Booleano,
    Declaracao,
    Inteiro,
    Programa,
    Variavel,
)

def descreverNoAnotado(no: Any, analisador: AnalisadorSemantico) -> str:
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

def imprimirTabelasSimbolos(analisador: AnalisadorSemantico) -> None:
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

def imprimirAstAnotada(programa: Programa, analisador: AnalisadorSemantico) -> None:
    print("\n" + "=" * 60)
    print("2. AST ANOTADA")
    print("=" * 60)
    print("Programa")
    imprimirArvore(programa, lambda no: descreverNoAnotado(no, analisador))

def imprimirErrosSemanticos(analisador: AnalisadorSemantico) -> None:
    print("\n" + "=" * 60)
    print("3. DIAGNÓSTICOS SEMÂNTICOS")
    print("=" * 60)

    if not analisador.erros:
        print("Nenhum erro semântico encontrado.")

    for erro in analisador.erros:
        print(f"  {erro}")
