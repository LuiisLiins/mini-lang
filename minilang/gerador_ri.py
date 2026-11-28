from typing import Any

from minilang.analisador_semantico import AnalisadorSemantico, Tipo
from minilang.tokens_ri import (
    Constante,
    Copia,
    Desvio,
    DesvioSeFalso,
    Imprimir,
    OperacaoBinaria,
    ReferenciaSimbolo,
    Rotulo,
    Temporario,
)
from minilang.tokens_ast import (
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


VALOR_PADRAO = {
    Tipo.INT: 0,
    Tipo.BOOL: False,
}


class GeradorRI:
    def __init__(self, analisador: AnalisadorSemantico) -> None:
        self.analisador = analisador
        self.contador_rotulos = 0
        self.instrucoes: list[Any] = []
        self.temporarios: list[Temporario] = []

    def gerar_codigo(self, programa: Programa) -> list[Any]:
        if self.analisador.erros:
            raise ValueError("não é possível gerar RI de um programa com erros semânticos.")

        for item in programa.declaracoes:
            self.ler_proximo_item(item)

        return self.instrucoes

    def ler_proximo_item(self, no: Any) -> None:
        if isinstance(no, Declaracao):
            self.declaracao(no)
        elif isinstance(no, Atribuicao):
            self.atribuicao(no)
        elif isinstance(no, Saida):
            self.saida(no)
        elif isinstance(no, Bloco):
            self.bloco(no)
        elif isinstance(no, Se):
            self.comando_se(no)
        elif isinstance(no, Enquanto):
            self.comando_enquanto(no)

    def declaracao(self, no: Declaracao) -> None:
        simbolo = self.analisador.vinculos[id(no)]
        valor = Constante(VALOR_PADRAO[simbolo.tipo], simbolo.tipo)
        self.adicionar_instrucao(Copia(ReferenciaSimbolo(simbolo), valor, no.linha, no.coluna))

    def atribuicao(self, no: Atribuicao) -> None:
        operando = self.expressao(no.valor)
        simbolo = self.analisador.vinculos[id(no)]
        self.adicionar_instrucao(Copia(ReferenciaSimbolo(simbolo), operando, no.linha, no.coluna))

    def saida(self, no: Saida) -> None:
        operando = self.expressao(no.expressao)
        self.adicionar_instrucao(Imprimir(operando, no.linha, no.coluna))

    def bloco(self, no: Bloco) -> None:
        for item in no.instrucoes:
            self.ler_proximo_item(item)

    def comando_se(self, no: Se) -> None:
        rotulo_senao = self.novo_rotulo()
        condicao = self.expressao(no.condicao)
        self.adicionar_instrucao(DesvioSeFalso(condicao, rotulo_senao, no.linha, no.coluna))
        self.ler_proximo_item(no.entao)

        if no.senao is None:
            self.adicionar_instrucao(Rotulo(rotulo_senao))
            return

        rotulo_fim = self.novo_rotulo()
        self.adicionar_instrucao(Desvio(rotulo_fim, no.linha, no.coluna))
        self.adicionar_instrucao(Rotulo(rotulo_senao))
        self.ler_proximo_item(no.senao)
        self.adicionar_instrucao(Rotulo(rotulo_fim))

    def comando_enquanto(self, no: Enquanto) -> None:
        rotulo_inicio = self.novo_rotulo()
        rotulo_fim = self.novo_rotulo()

        self.adicionar_instrucao(Rotulo(rotulo_inicio))
        condicao = self.expressao(no.condicao)
        self.adicionar_instrucao(DesvioSeFalso(condicao, rotulo_fim, no.linha, no.coluna))
        self.ler_proximo_item(no.corpo)
        self.adicionar_instrucao(Desvio(rotulo_inicio, no.linha, no.coluna))
        self.adicionar_instrucao(Rotulo(rotulo_fim))

    def expressao(self, no: Any) -> Any:
        if isinstance(no, Inteiro):
            return Constante(no.valor, Tipo.INT)
        elif isinstance(no, Booleano):
            return Constante(no.valor, Tipo.BOOL)
        elif isinstance(no, Variavel):
            return ReferenciaSimbolo(self.analisador.vinculos[id(no)])
        else:
            return self.operacao_binaria(no)

    def operacao_binaria(self, no: Binaria) -> Temporario:
        esquerda = self.expressao(no.esquerda)
        direita = self.expressao(no.direita)

        destino = Temporario(f"t{len(self.temporarios) + 1}", self.analisador.tipos[id(no)])
        self.temporarios.append(destino)

        operador = no.operador.upper()
        self.adicionar_instrucao(
            OperacaoBinaria(destino, operador, esquerda, direita, no.linha, no.coluna)
        )

        return destino

    def novo_rotulo(self) -> str:
        self.contador_rotulos += 1
        return f"L{self.contador_rotulos}"

    def adicionar_instrucao(self, instrucao: Any) -> None:
        self.instrucoes.append(instrucao)
