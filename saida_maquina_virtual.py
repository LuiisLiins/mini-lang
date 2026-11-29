import sys

from maquina_virtual.erros import ErroExecucao
from maquina_virtual.maquina_virtual import MaquinaVirtual


def imprimir_saida_programa(maquina: MaquinaVirtual) -> None:
    print("\n" + "=" * 60)
    print("8. SAÍDA DO PROGRAMA")
    print("=" * 60)

    if not maquina.saida:
        print("  (sem saída)")

    for linha in maquina.saida:
        print(linha)


def imprimir_erro_execucao(erro: ErroExecucao) -> None:
    print(f"\nERRO DE EXECUÇÃO: {erro}", file=sys.stderr)
