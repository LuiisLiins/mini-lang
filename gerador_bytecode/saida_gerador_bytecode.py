from gerador_bytecode.gerador_bytecode import GeradorBytecode

def imprimirMapaMemoria(gerador: GeradorBytecode) -> None:
    print("\n" + "=" * 60)
    print("6. MAPEAMENTO DE MEMÓRIA")
    print("=" * 60)

    if not gerador.posicoes:
        print("  (vazio)")

    for operando, posicao in gerador.posicoes.items():
        print(f"  [{posicao}] {str(operando):<6} | {operando.tipo.value}")

def imprimirBytecode(gerador: GeradorBytecode) -> None:
    print("\n" + "=" * 60)
    print("7. BYTECODE")
    print("=" * 60)

    for indice, instrucao in enumerate(gerador.instrucoes):
        origem = f"; {instrucao.linha}:{instrucao.coluna}" if instrucao.linha > 0 else ""
        print(f"  {indice:>3}  {str(instrucao):<16} {origem}")
