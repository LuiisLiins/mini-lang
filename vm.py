import sys

from maquina_virtual.erros import ErroExecucao
from maquina_virtual.leitor_bytecode import ler_arquivo
from maquina_virtual.maquina_virtual import MaquinaVirtual


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("uso: python vm.py <arquivo.bc>", file=sys.stderr)
        return 2

    try:
        artefato = ler_arquivo(argv[1])
    except ErroExecucao as erro:
        print(erro, file=sys.stderr)
        return 2

    maquina = MaquinaVirtual(artefato)

    try:
        maquina.executar()
    except ErroExecucao as erro:
        for linha in maquina.saida:
            print(linha)
        print(erro, file=sys.stderr)
        return 1

    for linha in maquina.saida:
        print(linha)

    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
