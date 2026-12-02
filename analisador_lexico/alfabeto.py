def ehLetra(c: str) -> bool:
    return ("a" <= c <= "z") or ("A" <= c <= "Z")

def ehDigito(c: str) -> bool:
    return "0" <= c <= "9"

def podeIniciarIdentificador(c: str) -> bool:
    return ehLetra(c) or c == "_"

def podeContinuarIdentificador(c: str) -> bool:
    return ehLetra(c) or ehDigito(c) or c == "_"

def ehEspaco(c: str) -> bool:
    return c == " " or c == "\t" or c == "\r" or c == "\n"
