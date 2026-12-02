from gerador_ri.gerador_ri import GeradorRI
from gerador_ri.tokens_ri import Rotulo

def imprimirRI(gerador: GeradorRI) -> None:
    print("\n" + "=" * 60)
    print("4. REPRESENTAÇÃO INTERMEDIÁRIA")
    print("=" * 60)

    if not gerador.instrucoes:
        print("  (vazia)")

    for instrucao in gerador.instrucoes:
        recuo = "" if isinstance(instrucao, Rotulo) else "    "
        print(f"  {recuo}{instrucao}")

def imprimirTemporarios(gerador: GeradorRI) -> None:
    print("\n" + "=" * 60)
    print("5. TEMPORÁRIOS")
    print("=" * 60)

    if not gerador.temporarios:
        print("  (nenhum)")

    for temporario in gerador.temporarios:
        print(f"  {temporario.id:<6} | {temporario.tipo.value}")
