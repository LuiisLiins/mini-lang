from dataclasses import dataclass
from typing import Any

from analisador_semantico.analisador_semantico import Simbolo, Tipo

@dataclass(frozen=True)
class Constante:
    valor: int | bool
    tipo: Tipo

    def __str__(self) -> str:
        if self.tipo == Tipo.BOOL:
            return str(self.valor).lower()
        return str(self.valor)

@dataclass(frozen=True)
class Temporario:
    id: str
    tipo: Tipo

    def __str__(self) -> str:
        return self.id

@dataclass(frozen=True)
class ReferenciaSimbolo:
    simbolo: Simbolo

    @property
    def tipo(self) -> Tipo:
        return self.simbolo.tipo

    def __str__(self) -> str:
        return self.simbolo.id

@dataclass(frozen=True)
class Rotulo:
    nome: str

    def __str__(self) -> str:
        return f"{self.nome}:"

@dataclass(frozen=True)
class Copia:
    destino: Temporario | ReferenciaSimbolo
    operando: Any
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        return f"{self.destino} = {self.operando}"

@dataclass(frozen=True)
class OperacaoBinaria:
    destino: Temporario
    operador: str
    esquerda: Any
    direita: Any
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        return f"{self.destino} = {self.esquerda} {self.operador} {self.direita}"

@dataclass(frozen=True)
class Desvio:
    rotulo: str
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        return f"GOTO {self.rotulo}"

@dataclass(frozen=True)
class DesvioSeFalso:
    condicao: Any
    rotulo: str
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        return f"IF_FALSE {self.condicao} GOTO {self.rotulo}"

@dataclass(frozen=True)
class Imprimir:
    operando: Any
    linha: int = 0
    coluna: int = 0

    def __str__(self) -> str:
        return f"PRINT {self.operando}"
