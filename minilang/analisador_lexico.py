from minilang.alfabeto import (
    verifica_continuacao_ident,
    verifica_digito,
    verifica_espaco,
    verifica_inicio_ident,
)
from minilang.tokens import (
    PALAVRAS_RESERVADAS,
    SIMBOLOS_DUPLOS,
    SIMBOLOS_SIMPLES,
    Token,
    TipoToken,
)


class AnalisadorLexico:
    def __init__(self, fonte: str) -> None:
        self.fonte = fonte
        self.inicio = 0
        self.atual = 0
        self.linha = 1
        self.coluna = 1
        self.linha_inicio = 1
        self.coluna_inicio = 1
        self.tokens: list[Token] = []
        self.erros: list[str] = []

    def analisar_codigo(self) -> tuple[list[Token], list[str]]:
        #verifica se terminou o código
        while self.atual < len(self.fonte):
            self.inicio = self.atual
            self.linha_inicio = self.linha
            self.coluna_inicio = self.coluna

            self.ler_proximo_caractere()

        self.tokens.append(Token(TipoToken.EOF, "", self.linha, self.coluna))

        return self.tokens, self.erros

    def ler_proximo_caractere(self) -> None:
        caractere = self.avancar_proximo_caractere()

        if verifica_espaco(caractere):
            return

        dupla = caractere + self.analisar_proximo_caractere()

        if dupla == "//":
            self.comentario_linha()
        elif verifica_inicio_ident(caractere):
            self.identificador()
        elif verifica_digito(caractere):
            self.numero()
        elif dupla in SIMBOLOS_DUPLOS:
            self.avancar_proximo_caractere()
            self.adicionar_token(SIMBOLOS_DUPLOS[dupla])
        elif caractere in SIMBOLOS_SIMPLES:
            self.adicionar_token(SIMBOLOS_SIMPLES[caractere])
        else:
            self.erros.append(
                f"{self.linha_inicio}:{self.coluna_inicio} erro léxico: "
                f"símbolo inválido {caractere!r}: não pertence ao alfabeto da MiniLang"
            )

    def identificador(self) -> None:
        while verifica_continuacao_ident(self.analisar_proximo_caractere()):
            self.avancar_proximo_caractere()

        tipo = PALAVRAS_RESERVADAS.get(self.lexema_atual(), TipoToken.IDENT)
        self.adicionar_token(tipo)

    def numero(self) -> None:
        while verifica_digito(self.analisar_proximo_caractere()):
            self.avancar_proximo_caractere()

        self.adicionar_token(TipoToken.INT_LITERAL)

    def comentario_linha(self) -> None:
        while self.analisar_proximo_caractere() not in ("", "\r", "\n"):
            self.avancar_proximo_caractere()

    def avancar_proximo_caractere(self) -> str:
        caractere = self.fonte[self.atual]
        self.atual += 1

        quebrou_linha = caractere == "\n" or (caractere == "\r" and self.analisar_proximo_caractere() != "\n")
        if quebrou_linha:
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return caractere

    def analisar_proximo_caractere(self) -> str:
        #verifica se terminou o código
        if self.atual >= len(self.fonte):
            return ""
        return self.fonte[self.atual]

    def lexema_atual(self) -> str:
        return self.fonte[self.inicio:self.atual]

    def adicionar_token(self, tipo: TipoToken) -> None:
        token = Token(tipo, self.lexema_atual(), self.linha_inicio, self.coluna_inicio)
        self.tokens.append(token)
