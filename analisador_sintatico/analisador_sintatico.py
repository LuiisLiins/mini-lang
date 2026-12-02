from typing import Any

from analisador_lexico.tokens import Token, TipoToken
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

class AnalisadorSintatico:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.atual = 0

    def analisar(self) -> Programa:
        return Programa(self.lerListaItens())

    def lerListaItens(self, parar_em: TipoToken = TipoToken.EOF) -> list[Any]:
        itens = []

        #verifica se terminou o código
        while self.tokenAtual().tipo not in (parar_em, TipoToken.EOF):
            itens.append(self.lerItem())

        return itens

    def lerItem(self) -> Any:
        if self.tokenAtual().tipo in (TipoToken.KW_INT, TipoToken.KW_BOOL):
            return self.lerDeclaracao()
        elif self.tokenAtual().tipo == TipoToken.KW_PRINT:
            return self.lerPrint()
        elif self.tokenAtual().tipo == TipoToken.LBRACE:
            return self.lerBloco()
        elif self.tokenAtual().tipo == TipoToken.KW_IF:
            return self.lerIf()
        elif self.tokenAtual().tipo == TipoToken.KW_WHILE:
            return self.lerWhile()
        else:
            #se não começou com palavra reservada só pode ser atribuição
            return self.lerAtribuicao()

    def lerDeclaracao(self) -> Declaracao:
        tipo = self.avancar()
        nome = self.consumir(TipoToken.IDENT, f"esperado identificador após '{tipo.lexema}'")
        self.consumir(TipoToken.SEMICOLON, "esperado ';' após declaração")

        return Declaracao(nome.lexema, tipo.lexema, nome.linha, nome.coluna)

    def lerAtribuicao(self) -> Atribuicao:
        nome = self.consumir(TipoToken.IDENT, "esperado identificador para atribuição")
        self.consumir(TipoToken.ASSIGN, "esperado '=' após o identificador")
        valor = self.lerExpressao()
        self.consumir(TipoToken.SEMICOLON, "esperado ';' após atribuição")

        return Atribuicao(nome.lexema, valor, nome.linha, nome.coluna)

    def lerPrint(self) -> Saida:
        comando = self.avancar()
        self.consumir(TipoToken.LPAREN, "esperado '(' após 'print'")
        expressao = self.lerExpressao()
        self.consumir(TipoToken.RPAREN, "esperado ')' após expressão")
        self.consumir(TipoToken.SEMICOLON, "esperado ';' após print")

        return Saida(expressao, comando.linha, comando.coluna)

    def lerBloco(self, comando: str = "bloco") -> Bloco:
        abertura = self.consumir(TipoToken.LBRACE, f"esperado '{{' para abrir o bloco do '{comando}'")
        itens = self.lerListaItens(parar_em=TipoToken.RBRACE)
        self.consumir(TipoToken.RBRACE, "esperado '}' para fechar o bloco")

        return Bloco(itens, abertura.linha, abertura.coluna)

    def lerIf(self) -> Se:
        comando = self.avancar()
        condicao = self.lerCondicao("if")
        entao = self.lerBloco("if")
        senao = None

        if self.tokenAtual().tipo == TipoToken.KW_ELSE:
            self.avancar()
            senao = self.lerBloco("else")

        return Se(condicao, entao, senao, comando.linha, comando.coluna)

    def lerWhile(self) -> Enquanto:
        comando = self.avancar()
        condicao = self.lerCondicao("while")
        corpo = self.lerBloco("while")

        return Enquanto(condicao, corpo, comando.linha, comando.coluna)

    def lerCondicao(self, comando: str) -> Any:
        self.consumir(TipoToken.LPAREN, f"esperado '(' após '{comando}'")
        expressao = self.lerExpressao()
        self.consumir(TipoToken.RPAREN, f"esperado ')' após condição do '{comando}'")

        return expressao

    def lerExpressao(self) -> Any:
        return self.lerOu()

    #cada nível chama o de cima então quanto mais embaixo maior a precedência
    def lerOu(self) -> Any:
        return self.lerOperacaoBinaria(self.lerE, TipoToken.OR)

    def lerE(self) -> Any:
        return self.lerOperacaoBinaria(self.lerIgualdade, TipoToken.AND)

    def lerIgualdade(self) -> Any:
        return self.lerOperacaoUnica(self.lerComparacao, TipoToken.EQUAL_EQUAL, TipoToken.BANG_EQUAL)

    def lerComparacao(self) -> Any:
        return self.lerOperacaoUnica(
            self.lerSoma,
            TipoToken.LESS,
            TipoToken.LESS_EQUAL,
            TipoToken.GREATER,
            TipoToken.GREATER_EQUAL,
        )

    def lerSoma(self) -> Any:
        return self.lerOperacaoBinaria(self.lerTermo, TipoToken.PLUS, TipoToken.MINUS)

    def lerTermo(self) -> Any:
        return self.lerOperacaoBinaria(self.lerFator, TipoToken.STAR, TipoToken.SLASH)

    def lerOperacaoBinaria(self, proximo_nivel, *operadores: TipoToken) -> Any:
        expressao = proximo_nivel()

        while self.tokenAtual().tipo in operadores:
            operador = self.avancar()
            direita = proximo_nivel()
            #o resultado anterior vira o lado esquerdo e assim agrupa pela esquerda
            expressao = Binaria(operador.lexema, expressao, direita, operador.linha, operador.coluna)

        return expressao

    def lerOperacaoUnica(self, proximo_nivel, *operadores: TipoToken) -> Any:
        #aqui é if e não while porque só pode um operador desses por nível tipo 1 < 2 < 3 é erro
        expressao = proximo_nivel()

        if self.tokenAtual().tipo in operadores:
            operador = self.avancar()
            direita = proximo_nivel()
            expressao = Binaria(operador.lexema, expressao, direita, operador.linha, operador.coluna)

        return expressao

    def lerFator(self) -> Any:
        token = self.avancar()

        if token.tipo == TipoToken.INT_LITERAL:
            return Inteiro(int(token.lexema), token.linha, token.coluna)
        elif token.tipo == TipoToken.BOOL_LITERAL:
            return Booleano(token.lexema == "true", token.linha, token.coluna)
        elif token.tipo == TipoToken.IDENT:
            return Variavel(token.lexema, token.linha, token.coluna)
        elif token.tipo == TipoToken.LPAREN:
            expressao = self.lerExpressao()
            self.consumir(TipoToken.RPAREN, "esperado ')' após expressão")
            return expressao
        else:
            raise SyntaxError(
                f"Erro sintático na linha {token.linha}, coluna {token.coluna} "
                f"no token '{token.lexema}': expressão inválida"
            )

    def consumir(self, tipo: TipoToken, mensagem: str) -> Token:
        token = self.avancar()

        if token.tipo != tipo:
            raise SyntaxError(
                f"Erro sintático na linha {token.linha}, coluna {token.coluna} "
                f"no token '{token.lexema}': {mensagem}"
            )

        return token

    def avancar(self) -> Token:
        token = self.tokenAtual()
        self.atual += 1
        return token

    def tokenAtual(self) -> Token:
        return self.tokens[self.atual]
