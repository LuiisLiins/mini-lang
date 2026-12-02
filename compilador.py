import sys

from analisador_lexico.analisador_lexico import AnalisadorLexico
from analisador_semantico.analisador_semantico import AnalisadorSemantico
from analisador_sintatico.analisador_sintatico import AnalisadorSintatico
from gerador_bytecode.gerador_bytecode import GeradorBytecode
from gerador_ri.gerador_ri import GeradorRI

def compilar(fonte: str) -> tuple[GeradorBytecode | None, list[str]]:
    tokens, erros_lexicos = AnalisadorLexico(fonte).analisar()
    if erros_lexicos:
        return None, erros_lexicos

    try:
        programa = AnalisadorSintatico(tokens).analisar()
    except SyntaxError as erro:
        return None, [str(erro)]

    analisador = AnalisadorSemantico()
    analisador.analisar(programa)
    if analisador.erros:
        return None, analisador.erros

    gerador_ri = GeradorRI(analisador)
    gerador_ri.gerar(programa)

    gerador_bytecode = GeradorBytecode(gerador_ri)
    gerador_bytecode.gerar()

    return gerador_bytecode, []

def main(argv: list[str]) -> int:
    if len(argv) != 4 or argv[2] != "-o":
        print("uso: python compilador.py <arquivo.min> -o <arquivo.bc>", file=sys.stderr)
        return 2

    caminho_fonte = argv[1]
    caminho_saida = argv[3]

    try:
        with open(caminho_fonte, "r", encoding="utf-8-sig") as arquivo:
            fonte = arquivo.read()
    except (OSError, UnicodeDecodeError) as erro:
        print(f"não foi possível ler {caminho_fonte}: {erro}", file=sys.stderr)
        return 2

    gerador, erros = compilar(fonte)

    if erros:
        for erro in erros:
            print(erro, file=sys.stderr)
        print("compilação falhou: bytecode não gerado.", file=sys.stderr)
        return 1

    gerador.salvar(caminho_saida)
    print(f"bytecode salvo em {caminho_saida}")

    return 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv))
