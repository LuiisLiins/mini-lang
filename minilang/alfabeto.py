def verifica_letra(c: str) -> bool:
    return ("a" <= c <= "z") or ("A" <= c <= "Z")


def verifica_digito(c: str) -> bool:
    return "0" <= c <= "9"


def verifica_inicio_ident(c: str) -> bool:
    return verifica_letra(c) or c == "_"


def verifica_continuacao_ident(c: str) -> bool:
    return verifica_letra(c) or verifica_digito(c) or c == "_"


def verifica_espaco(c: str) -> bool:
    return c == " " or c == "\t" or c == "\r" or c == "\n"
