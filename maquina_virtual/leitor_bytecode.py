import json
from typing import Any

def ler_arquivo(caminho: str) -> dict[str, Any]:
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            artefato = json.load(arquivo)
    except (OSError, json.JSONDecodeError) as erro:
        raise RuntimeError(f"erro de execução: não foi possível ler o bytecode {caminho}: {erro}")

    validar_artefato(artefato)

    return artefato

def validar_artefato(artefato: Any) -> None:
    for campo in ("versao", "instrucoes", "tipos_memoria", "mapa_origem"):
        if not isinstance(artefato, dict) or campo not in artefato:
            raise RuntimeError(f"erro de execução: bytecode sem o campo '{campo}'.")

    if artefato["versao"] != "minilang-bytecode/1":
        raise RuntimeError(f"erro de execução: versão de bytecode não suportada: '{artefato['versao']}'.")

    for tipo in artefato["tipos_memoria"]:
        if tipo not in ("int", "bool"):
            raise RuntimeError(f"erro de execução: tipo de memória inválido: '{tipo}'.")
