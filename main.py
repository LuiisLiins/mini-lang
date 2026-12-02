import json
import sys

from analisador_lexico.analisador_lexico import AnalisadorLexico
from analisador_semantico.analisador_semantico import AnalisadorSemantico
from analisador_sintatico.analisador_sintatico import AnalisadorSintatico
from gerador_ri.gerador_ri import GeradorRI
from maquina_virtual.maquina_virtual import MaquinaVirtual
from gerador_bytecode.gerador_bytecode import GeradorBytecode

from analisador_lexico.saida_analisador_lexico import (
    imprimirCodigoFonte,
    imprimirErrosLexicos,
    imprimirTokens,
)
from analisador_semantico.saida_analisador_semantico import (
    imprimirAstAnotada,
    imprimirErrosSemanticos,
    imprimirTabelasSimbolos,
)
from analisador_sintatico.saida_analisador_sintatico import imprimirAst, imprimirErroSintatico
from gerador_ri.saida_gerador_ri import imprimirRI, imprimirTemporarios
from gerador_bytecode.saida_gerador_bytecode import imprimirBytecode, imprimirMapaMemoria
from maquina_virtual.saida_maquina_virtual import imprimirErroExecucao, imprimirSaidaPrograma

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

    tokens, erros_lexicos = AnalisadorLexico(fonte).analisar()

    imprimirCodigoFonte(fonte)
    imprimirTokens(tokens)

    if erros_lexicos:
        imprimirErrosLexicos(erros_lexicos)
        return 1

    try:
        programa = AnalisadorSintatico(tokens).analisar()
    except SyntaxError as erro:
        imprimirErroSintatico(erro)
        return 1

    imprimirAst(programa)

    analisador = AnalisadorSemantico()
    analisador.analisar(programa)

    imprimirTabelasSimbolos(analisador)
    imprimirAstAnotada(programa, analisador)
    imprimirErrosSemanticos(analisador)

    if analisador.erros:
        return 1

    gerador = GeradorRI(analisador)
    gerador.gerar(programa)

    imprimirRI(gerador)
    imprimirTemporarios(gerador)

    gerador_bytecode = GeradorBytecode(gerador)
    gerador_bytecode.gerar()

    imprimirMapaMemoria(gerador_bytecode)
    imprimirBytecode(gerador_bytecode)

    #a vm recebe só o artefato serializado desta compilação
    artefato = json.loads(gerador_bytecode.serializar())
    maquina = MaquinaVirtual(artefato)

    try:
        maquina.executar()
    except RuntimeError as erro:
        imprimirSaidaPrograma(maquina)
        imprimirErroExecucao(erro)
        return 1

    imprimirSaidaPrograma(maquina)

    return 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
