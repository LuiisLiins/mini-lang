from typing import Any

from analisador_semantico.analisador_semantico import AnalisadorSemantico, Tipo
from gerador_ri.tokens_ri import (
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

class GeradorRI:
    def __init__(self, analisador: AnalisadorSemantico) -> None:
        self.analisador = analisador
        self.contador_rotulos = 0
        self.instrucoes: list[Any] = []
        self.temporarios: list[Temporario] = []

    def gerar(self, programa: Programa) -> list[Any]:
        if self.analisador.erros:
            raise ValueError("não é possível gerar RI de um programa com erros semânticos.")

        for item in programa.declaracoes:
            self.gerarItem(item)

        return self.instrucoes

    def gerarItem(self, no: Any) -> None:
        if isinstance(no, Declaracao):
            self.gerarDeclaracao(no)
        elif isinstance(no, Atribuicao):
            self.gerarAtribuicao(no)
        elif isinstance(no, Saida):
            self.gerarPrint(no)
        elif isinstance(no, Bloco):
            self.gerarBloco(no)
        elif isinstance(no, Se):
            self.gerarIf(no)
        elif isinstance(no, Enquanto):
            self.gerarWhile(no)

    def gerarDeclaracao(self, no: Declaracao) -> None:
        simbolo = self.analisador.vinculos[id(no)]
        #toda declaração começa com 0 ou false
        valor = Constante(0 if simbolo.tipo == Tipo.INT else False, simbolo.tipo)
        self.emitir(Copia(ReferenciaSimbolo(simbolo), valor, no.linha, no.coluna))

    def gerarAtribuicao(self, no: Atribuicao) -> None:
        operando = self.gerarExpressao(no.valor)
        simbolo = self.analisador.vinculos[id(no)]
        self.emitir(Copia(ReferenciaSimbolo(simbolo), operando, no.linha, no.coluna))

    def gerarPrint(self, no: Saida) -> None:
        operando = self.gerarExpressao(no.expressao)
        self.emitir(Imprimir(operando, no.linha, no.coluna))

    def gerarBloco(self, no: Bloco) -> None:
        for item in no.instrucoes:
            self.gerarItem(item)

    def gerarIf(self, no: Se) -> None:
        rotulo_senao = self.novoRotulo()
        condicao = self.gerarExpressao(no.condicao)
        self.emitir(DesvioSeFalso(condicao, rotulo_senao, no.linha, no.coluna))
        self.gerarItem(no.entao)

        if no.senao is None:
            self.emitir(Rotulo(rotulo_senao))
            return

        #depois do ramo do if pula o else
        rotulo_fim = self.novoRotulo()
        self.emitir(Desvio(rotulo_fim, no.linha, no.coluna))
        self.emitir(Rotulo(rotulo_senao))
        self.gerarItem(no.senao)
        self.emitir(Rotulo(rotulo_fim))

    def gerarWhile(self, no: Enquanto) -> None:
        rotulo_inicio = self.novoRotulo()
        rotulo_fim = self.novoRotulo()

        self.emitir(Rotulo(rotulo_inicio))
        condicao = self.gerarExpressao(no.condicao)
        self.emitir(DesvioSeFalso(condicao, rotulo_fim, no.linha, no.coluna))
        self.gerarItem(no.corpo)
        #volta pro começo pra testar a condição de novo
        self.emitir(Desvio(rotulo_inicio, no.linha, no.coluna))
        self.emitir(Rotulo(rotulo_fim))

    def gerarExpressao(self, no: Any) -> Any:
        if isinstance(no, Inteiro):
            return Constante(no.valor, Tipo.INT)
        elif isinstance(no, Booleano):
            return Constante(no.valor, Tipo.BOOL)
        elif isinstance(no, Variavel):
            return ReferenciaSimbolo(self.analisador.vinculos[id(no)])
        else:
            return self.gerarOperacao(no)

    def gerarOperacao(self, no: Binaria) -> Temporario:
        #gera os dois lados primeiro e guarda o resultado num temporário
        esquerda = self.gerarExpressao(no.esquerda)
        direita = self.gerarExpressao(no.direita)

        destino = Temporario(f"t{len(self.temporarios) + 1}", self.analisador.tipos[id(no)])
        self.temporarios.append(destino)

        operador = no.operador.upper()
        self.emitir(
            OperacaoBinaria(destino, operador, esquerda, direita, no.linha, no.coluna)
        )

        return destino

    def novoRotulo(self) -> str:
        self.contador_rotulos += 1
        return f"L{self.contador_rotulos}"

    def emitir(self, instrucao: Any) -> None:
        self.instrucoes.append(instrucao)
