import json
import sys

from minilang.analisador_lexico import AnalisadorLexico
from minilang.analisador_semantico import AnalisadorSemantico
from minilang.analisador_sintatico import AnalisadorSintatico
from minilang.gerador_ri import GeradorRI
from maquina_virtual.erros import ErroExecucao
from maquina_virtual.maquina_virtual import MaquinaVirtual
from minilang.gerador_bytecode import GeradorBytecode

from saida_analisador_lexico import (
    imprimir_codigo_fonte,
    imprimir_erros_lexicos,
    imprimir_tokens,
)
from saida_analisador_semantico import (
    imprimir_ast_anotada,
    imprimir_erros_semanticos,
    imprimir_tabelas_simbolos,
)
from saida_analisador_sintatico import imprimir_ast, imprimir_erro_sintatico
from saida_gerador_ri import imprimir_ri, imprimir_temporarios
from saida_gerador_bytecode import imprimir_bytecode, imprimir_mapa_memoria
from saida_maquina_virtual import imprimir_erro_execucao, imprimir_saida_programa


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("uso: python main.py <arquivo.min>", file=sys.stderr)
        return 2

    caminho = argv[1]

    try:
        with open(caminho, "r", encoding="utf-8-sig") as arquivo:
            fonte = arquivo.read()
    except (OSError, UnicodeDecodeError) as erro:
        print(f"não foi possível ler {caminho}: {erro}", file=sys.stderr)
        return 2

    tokens, erros_lexicos = AnalisadorLexico(fonte).analisar_codigo()

    imprimir_codigo_fonte(fonte)
    imprimir_tokens(tokens)

    if erros_lexicos:
        imprimir_erros_lexicos(erros_lexicos)
        return 1

    try:
        programa = AnalisadorSintatico(tokens).analisar_codigo()
    except SyntaxError as erro:
        imprimir_erro_sintatico(erro)
        return 1

    imprimir_ast(programa)

    analisador = AnalisadorSemantico()
    analisador.analisar_codigo(programa)

    imprimir_tabelas_simbolos(analisador)
    imprimir_ast_anotada(programa, analisador)
    imprimir_erros_semanticos(analisador)

    if analisador.erros:
        return 1

    gerador = GeradorRI(analisador)
    gerador.gerar_codigo(programa)

    imprimir_ri(gerador)
    imprimir_temporarios(gerador)

    gerador_bytecode = GeradorBytecode(gerador)
    gerador_bytecode.gerar_codigo()

    imprimir_mapa_memoria(gerador_bytecode)
    imprimir_bytecode(gerador_bytecode)

    #a vm recebe só o artefato serializado desta compilação
    artefato = json.loads(gerador_bytecode.serializar())
    maquina = MaquinaVirtual(artefato)

    try:
        maquina.executar()
    except ErroExecucao as erro:
        imprimir_saida_programa(maquina)
        imprimir_erro_execucao(erro)
        return 1

    imprimir_saida_programa(maquina)

    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
