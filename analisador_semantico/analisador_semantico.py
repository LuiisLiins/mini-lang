from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from analisador_sintatico.tokens_ast import (
    Atribuicao,
    Binaria,
    Bloco,
    Booleano,
    Declaracao,
    Enquanto,
    Inteiro,
    Programa,
    Saida,
    Se,
    Variavel,
)

class Tipo(Enum):
    INT = "int"
    BOOL = "bool"
    ERRO = "ERRO"

REGRAS_OPERADORES = {
    "+": (Tipo.INT, Tipo.INT),
    "-": (Tipo.INT, Tipo.INT),
    "*": (Tipo.INT, Tipo.INT),
    "/": (Tipo.INT, Tipo.INT),
    "<": (Tipo.INT, Tipo.BOOL),
    "<=": (Tipo.INT, Tipo.BOOL),
    ">": (Tipo.INT, Tipo.BOOL),
    ">=": (Tipo.INT, Tipo.BOOL),
    "AND": (Tipo.BOOL, Tipo.BOOL),
    "and": (Tipo.BOOL, Tipo.BOOL),
    "OR": (Tipo.BOOL, Tipo.BOOL),
    "or": (Tipo.BOOL, Tipo.BOOL),
}

@dataclass(frozen=True)
class Simbolo:
    id: str
    nome: str
    tipo: Tipo
    escopo: str
    linha: int
    coluna: int

    @property
    def origem(self) -> str:
        return f"{self.linha}:{self.coluna}"

@dataclass
class TabelaSimbolos:
    nome_escopo: str
    pai: "TabelaSimbolos | None" = None
    simbolos: dict[str, Simbolo] = field(default_factory=dict)

    def resolver(self, nome: str) -> Simbolo | None:
        tabela = self

        #procura do escopo atual até o global e para no primeiro que achar
        while tabela is not None:
            if nome in tabela.simbolos:
                return tabela.simbolos[nome]
            tabela = tabela.pai

        return None

class AnalisadorSemantico:
    def __init__(self) -> None:
        self.contador_simbolos = 0
        self.escopo_atual = TabelaSimbolos("0. global")
        self.todas_tabelas: list[TabelaSimbolos] = [self.escopo_atual]
        self.vinculos: dict[int, Simbolo | None] = {}
        self.tipos: dict[int, Tipo] = {}
        self.erros: list[str] = []

    def analisar(self, programa: Programa) -> None:
        for item in programa.declaracoes:
            self.analisarItem(item)

    def analisarItem(self, no: Any) -> Tipo | None:
        tipo = None

        if isinstance(no, Declaracao):
            tipo = self.analisarDeclaracao(no)
        elif isinstance(no, Atribuicao):
            tipo = self.analisarAtribuicao(no)
        elif isinstance(no, Saida):
            tipo = self.analisarItem(no.expressao)
        elif isinstance(no, Bloco):
            self.analisarBloco(no)
        elif isinstance(no, Se):
            self.analisarIf(no)
        elif isinstance(no, Enquanto):
            self.analisarWhile(no)
        elif isinstance(no, Binaria):
            tipo = self.analisarOperacao(no)
        elif isinstance(no, Variavel):
            tipo = self.analisarVariavel(no)
        elif isinstance(no, Inteiro):
            tipo = Tipo.INT
        elif isinstance(no, Booleano):
            tipo = Tipo.BOOL

        if tipo is not None:
            self.tipos[id(no)] = tipo

        return tipo

    def analisarDeclaracao(self, no: Declaracao) -> Tipo:
        #redeclaração só conta se for no mesmo escopo
        existente = self.escopo_atual.simbolos.get(no.nome)

        if existente is not None:
            self.vinculos[id(no)] = None
            self.registrarErro(
                no,
                f"redeclaração de '{no.nome}' neste escopo (já declarado em {existente.origem}).",
            )
            return Tipo.ERRO

        simbolo = Simbolo(
            id=f"s{self.contador_simbolos}",
            nome=no.nome,
            tipo=Tipo(no.tipo),
            escopo=self.escopo_atual.nome_escopo,
            linha=no.linha,
            coluna=no.coluna,
        )
        self.contador_simbolos += 1
        self.escopo_atual.simbolos[no.nome] = simbolo
        self.vinculos[id(no)] = simbolo

        return simbolo.tipo

    def analisarAtribuicao(self, no: Atribuicao) -> Tipo:
        tipo_destino = self.analisarVariavel(no)
        tipo_valor = self.analisarItem(no.valor)

        #se já deu erro antes não reclama de novo
        if Tipo.ERRO in (tipo_destino, tipo_valor):
            return Tipo.ERRO

        if tipo_destino != tipo_valor:
            self.registrarErro(
                no,
                f"atribuição incompatível para '{no.nome}': "
                f"esperado '{tipo_destino.value}', encontrado '{tipo_valor.value}'.",
            )
            return Tipo.ERRO

        return tipo_destino

    def analisarVariavel(self, no: Variavel | Atribuicao) -> Tipo:
        simbolo = self.escopo_atual.resolver(no.nome)
        self.vinculos[id(no)] = simbolo

        if simbolo is None:
            self.registrarErro(no, f"identificador '{no.nome}' não declarado neste ponto.")
            return Tipo.ERRO

        return simbolo.tipo

    def analisarBloco(self, no: Bloco) -> None:
        escopo_anterior = self.escopo_atual
        nome_escopo = f"{len(self.todas_tabelas)}. bloco"
        #bloco novo ganha uma tabela que aponta pra de fora
        self.escopo_atual = TabelaSimbolos(nome_escopo, pai=escopo_anterior)
        self.todas_tabelas.append(self.escopo_atual)

        for item in no.instrucoes:
            self.analisarItem(item)

        #sai do bloco e volta a enxergar só o escopo de fora
        self.escopo_atual = escopo_anterior

    def analisarIf(self, no: Se) -> None:
        self.checarCondicao(no, "if")
        self.analisarItem(no.entao)

        if no.senao is not None:
            self.analisarItem(no.senao)

    def analisarWhile(self, no: Enquanto) -> None:
        self.checarCondicao(no, "while")
        self.analisarItem(no.corpo)

    def checarCondicao(self, no: Se | Enquanto, comando: str) -> None:
        tipo = self.analisarItem(no.condicao)

        if tipo not in (Tipo.BOOL, Tipo.ERRO):
            self.registrarErro(
                no,
                f"condição do '{comando}' deve ser 'bool', mas foi encontrado '{tipo.value}'.",
            )

    def analisarOperacao(self, no: Binaria) -> Tipo:
        esquerda = self.analisarItem(no.esquerda)
        direita = self.analisarItem(no.direita)

        #se já deu erro antes não reclama de novo
        if Tipo.ERRO in (esquerda, direita):
            return Tipo.ERRO

        if no.operador in ("==", "!="):
            if esquerda == direita:
                return Tipo.BOOL
            exigido = "tipos devem ser iguais"
        else:
            operando, resultado = REGRAS_OPERADORES[no.operador]
            if esquerda == operando and direita == operando:
                return resultado
            exigido = f"esperado '{operando.value}' e '{operando.value}'"

        self.registrarErro(
            no,
            f"operandos incompatíveis para '{no.operador}': {exigido}, "
            f"encontrado '{esquerda.value}' e '{direita.value}'.",
        )
        return Tipo.ERRO

    def registrarErro(self, no: Any, causa: str) -> None:
        self.erros.append(f"{no.linha}:{no.coluna}: {causa}")
