from analisador_lexico.alfabeto import (
    podeContinuarIdentificador,
    ehDigito,
    ehEspaco,
    podeIniciarIdentificador,
)
from analisador_lexico.tokens import (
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

    def analisar(self) -> tuple[list[Token], list[str]]:
        #verifica se terminou o código
        while self.atual < len(self.fonte):
            self.inicio = self.atual
            self.linha_inicio = self.linha
            self.coluna_inicio = self.coluna

            self.lerCaractere()

        self.tokens.append(Token(TipoToken.EOF, "", self.linha, self.coluna))

        return self.tokens, self.erros

    def lerCaractere(self) -> None:
        caractere = self.avancar()

        if ehEspaco(caractere):
            return

        #junta com o próximo pra ver se é símbolo de dois caracteres tipo == ou //
        dupla = caractere + self.olharProximo()

        if dupla == "//":
            self.pularComentario()
        elif podeIniciarIdentificador(caractere):
            self.lerIdentificador()
        elif ehDigito(caractere):
            self.lerNumero()
        elif dupla in SIMBOLOS_DUPLOS:
            self.avancar()
            self.adicionarToken(SIMBOLOS_DUPLOS[dupla])
        elif caractere in SIMBOLOS_SIMPLES:
            self.adicionarToken(SIMBOLOS_SIMPLES[caractere])
        else:
            #símbolo que não existe na linguagem vira erro mas a leitura continua
            self.erros.append(
                f"{self.linha_inicio}:{self.coluna_inicio} erro léxico: "
                f"símbolo inválido {caractere!r}: não pertence ao alfabeto da MiniLang"
            )

    def lerIdentificador(self) -> None:
        while podeContinuarIdentificador(self.olharProximo()):
            self.avancar()

        #lê a palavra inteira antes e só depois vê se é reservada
        tipo = PALAVRAS_RESERVADAS.get(self.lexemaAtual(), TipoToken.IDENT)
        self.adicionarToken(tipo)

    def lerNumero(self) -> None:
        while ehDigito(self.olharProximo()):
            self.avancar()

        self.adicionarToken(TipoToken.INT_LITERAL)

    def pularComentario(self) -> None:
        while self.olharProximo() not in ("", "\r", "\n"):
            self.avancar()

    def avancar(self) -> str:
        caractere = self.fonte[self.atual]
        self.atual += 1

        #crlf conta como uma quebra só então o cr sozinho só conta se não vier nl depois
        quebrou_linha = caractere == "\n" or (caractere == "\r" and self.olharProximo() != "\n")
        if quebrou_linha:
            self.linha += 1
            self.coluna = 1
        else:
            self.coluna += 1
        return caractere

    def olharProximo(self) -> str:
        #verifica se terminou o código
        if self.atual >= len(self.fonte):
            return ""
        return self.fonte[self.atual]

    def lexemaAtual(self) -> str:
        return self.fonte[self.inicio:self.atual]

    def adicionarToken(self, tipo: TipoToken) -> None:
        token = Token(tipo, self.lexemaAtual(), self.linha_inicio, self.coluna_inicio)
        self.tokens.append(token)
