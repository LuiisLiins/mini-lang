import sys

from maquina_virtual.maquina_virtual import MaquinaVirtual

def imprimirSaidaPrograma(maquina: MaquinaVirtual) -> None:
    print("\n" + "=" * 60)
    print("8. SAÍDA DO PROGRAMA")
    print("=" * 60)

    if not maquina.saida:
        print("  (sem saída)")

    for linha in maquina.saida:
        print(linha)

def imprimirErroExecucao(erro: RuntimeError) -> None:
    print(f"\nERRO DE EXECUÇÃO: {erro}", file=sys.stderr)
