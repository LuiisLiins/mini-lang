from typing import Any

from minilang.tokens import Token, TipoToken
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


class AnalisadorSintatico:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.atual = 0

    def analisar_codigo(self) -> Programa:
        return Programa(self.lista_itens())

    def lista_itens(self, parar_em: TipoToken = TipoToken.EOF) -> list[Any]:
        itens = []

        #verifica se terminou o código
        while self.analisar_proximo_token().tipo not in (parar_em, TipoToken.EOF):
            itens.append(self.ler_proximo_item())

        return itens

    def ler_proximo_item(self) -> Any:
        if self.analisar_proximo_token().tipo in (TipoToken.KW_INT, TipoToken.KW_BOOL):
            return self.declaracao()
        elif self.analisar_proximo_token().tipo == TipoToken.KW_PRINT:
            return self.saida()
        elif self.analisar_proximo_token().tipo == TipoToken.LBRACE:
            return self.bloco()
        elif self.analisar_proximo_token().tipo == TipoToken.KW_IF:
            return self.comando_se()
        elif self.analisar_proximo_token().tipo == TipoToken.KW_WHILE:
            return self.comando_enquanto()
        else:
            return self.atribuicao()

    def declaracao(self) -> Declaracao:
        tipo = self.avancar_proximo_token()
        nome = self.esperar_token(TipoToken.IDENT, f"esperado identificador após '{tipo.lexema}'")
        self.esperar_token(TipoToken.SEMICOLON, "esperado ';' após declaração")

        return Declaracao(nome.lexema, tipo.lexema, nome.linha, nome.coluna)

    def atribuicao(self) -> Atribuicao:
        nome = self.esperar_token(TipoToken.IDENT, "esperado identificador para atribuição")
        self.esperar_token(TipoToken.ASSIGN, "esperado '=' após o identificador")
        valor = self.expressao()
        self.esperar_token(TipoToken.SEMICOLON, "esperado ';' após atribuição")

        return Atribuicao(nome.lexema, valor, nome.linha, nome.coluna)

    def saida(self) -> Saida:
        comando = self.avancar_proximo_token()
        self.esperar_token(TipoToken.LPAREN, "esperado '(' após 'print'")
        expressao = self.expressao()
        self.esperar_token(TipoToken.RPAREN, "esperado ')' após expressão")
        self.esperar_token(TipoToken.SEMICOLON, "esperado ';' após print")

        return Saida(expressao, comando.linha, comando.coluna)

    def bloco(self, comando: str = "bloco") -> Bloco:
        abertura = self.esperar_token(TipoToken.LBRACE, f"esperado '{{' para abrir o bloco do '{comando}'")
        itens = self.lista_itens(parar_em=TipoToken.RBRACE)
        self.esperar_token(TipoToken.RBRACE, "esperado '}' para fechar o bloco")

        return Bloco(itens, abertura.linha, abertura.coluna)

    def comando_se(self) -> Se:
        comando = self.avancar_proximo_token()
        condicao = self.condicao("if")
        entao = self.bloco("if")
        senao = None

        if self.analisar_proximo_token().tipo == TipoToken.KW_ELSE:
            self.avancar_proximo_token()
            senao = self.bloco("else")

        return Se(condicao, entao, senao, comando.linha, comando.coluna)

    def comando_enquanto(self) -> Enquanto:
        comando = self.avancar_proximo_token()
        condicao = self.condicao("while")
        corpo = self.bloco("while")

        return Enquanto(condicao, corpo, comando.linha, comando.coluna)

    def condicao(self, comando: str) -> Any:
        self.esperar_token(TipoToken.LPAREN, f"esperado '(' após '{comando}'")
        expressao = self.expressao()
        self.esperar_token(TipoToken.RPAREN, f"esperado ')' após condição do '{comando}'")

        return expressao

    def expressao(self) -> Any:
        return self.expressao_ou()

    def expressao_ou(self) -> Any:
        return self.operacao_binaria(self.expressao_e, TipoToken.KW_OR)

    def expressao_e(self) -> Any:
        return self.operacao_binaria(self.igualdade, TipoToken.KW_AND)

    def igualdade(self) -> Any:
        return self.operacao_binaria(
            self.comparacao,
            TipoToken.EQUAL_EQUAL,
            TipoToken.BANG_EQUAL,
        )

    def comparacao(self) -> Any:
        return self.operacao_binaria(
            self.soma,
            TipoToken.LESS,
            TipoToken.LESS_EQUAL,
            TipoToken.GREATER,
            TipoToken.GREATER_EQUAL,
        )

    def soma(self) -> Any:
        return self.operacao_binaria(self.termo, TipoToken.PLUS, TipoToken.MINUS)

    def termo(self) -> Any:
        return self.operacao_binaria(self.fator, TipoToken.STAR, TipoToken.SLASH)

    def operacao_binaria(self, proximo_nivel, *operadores: TipoToken) -> Any:
        expressao = proximo_nivel()

        while self.analisar_proximo_token().tipo in operadores:
            operador = self.avancar_proximo_token()
            direita = proximo_nivel()
            expressao = Binaria(operador.lexema, expressao, direita, operador.linha, operador.coluna)

        return expressao

    def fator(self) -> Any:
        token = self.avancar_proximo_token()

        if token.tipo == TipoToken.INT_LITERAL:
            return Inteiro(int(token.lexema), token.linha, token.coluna)
        elif token.tipo == TipoToken.KW_TRUE:
            return Booleano(True, token.linha, token.coluna)
        elif token.tipo == TipoToken.KW_FALSE:
            return Booleano(False, token.linha, token.coluna)
        elif token.tipo == TipoToken.IDENT:
            return Variavel(token.lexema, token.linha, token.coluna)
        elif token.tipo == TipoToken.LPAREN:
            expressao = self.expressao()
            self.esperar_token(TipoToken.RPAREN, "esperado ')' após expressão")
            return expressao
        else:
            raise SyntaxError(
                f"Erro sintático na linha {token.linha}, coluna {token.coluna} "
                f"no token '{token.lexema}': expressão inválida"
            )

    def esperar_token(self, tipo: TipoToken, mensagem: str) -> Token:
        token = self.avancar_proximo_token()

        if token.tipo != tipo:
            raise SyntaxError(
                f"Erro sintático na linha {token.linha}, coluna {token.coluna} "
                f"no token '{token.lexema}': {mensagem}"
            )

        return token

    def avancar_proximo_token(self) -> Token:
        token = self.analisar_proximo_token()
        self.atual += 1
        return token

    def analisar_proximo_token(self) -> Token:
        return self.tokens[self.atual]
