from typing import Any

from maquina_virtual.leitor_bytecode import validarArtefato

OPERACOES_INTEIRAS = ("ADD", "SUB", "MUL", "DIV")
OPERACOES_RELACIONAIS = ("LT", "LE", "GT", "GE")
OPERACOES_IGUALDADE = ("EQ", "NE")
OPERACOES_LOGICAS = ("AND", "OR")

def tipoDoValor(valor: Any) -> str:
    #no python bool também é int, por isso o bool vem primeiro
    if isinstance(valor, bool):
        return "bool"
    return "int"

def dividirTruncando(esquerda: int, direita: int) -> int:
    #o // do python arredonda pra baixo, aqui tem que truncar em direção a zero
    quociente = abs(esquerda) // abs(direita)

    if (esquerda < 0) != (direita < 0):
        return -quociente
    return quociente

class MaquinaVirtual:
    def __init__(self, artefato: dict[str, Any], limite_passos: int = 1_000_000) -> None:
        validarArtefato(artefato)
        self.instrucoes: list[dict[str, Any]] = artefato["instrucoes"]
        self.tipos_memoria: list[str] = artefato["tipos_memoria"]
        self.mapa_origem: dict[str, list[int]] = artefato["mapa_origem"]
        self.limite_passos = limite_passos
        self.pc = 0
        self.pilha: list[Any] = []
        self.memoria: list[Any] = []
        self.saida: list[str] = []

    def executar(self) -> list[str]:
        #cada execução começa com estado novo
        self.pc = 0
        self.pilha = []
        self.memoria = [None] * len(self.tipos_memoria)
        self.saida = []
        passos = 0

        while True:
            if not 0 <= self.pc < len(self.instrucoes):
                raise self.criarErro(f"pc fora do programa ({self.pc}).")

            #evita travar num laço infinito
            passos += 1
            if passos > self.limite_passos:
                raise self.criarErro(f"limite de {self.limite_passos} passos excedido.")

            instrucao = self.instrucoes[self.pc]
            if not isinstance(instrucao, dict) or "op" not in instrucao:
                raise self.criarErro("instrução inválida.")

            if instrucao["op"] == "HALT":
                return self.saida

            self.executarInstrucao(instrucao)

    def executarInstrucao(self, instrucao: dict[str, Any]) -> None:
        opcode = instrucao["op"]
        proximo_pc = self.pc + 1

        if opcode == "PUSH_INT":
            self.pilha.append(self.pegarArgumento(instrucao, "int"))
        elif opcode == "PUSH_BOOL":
            self.pilha.append(self.pegarArgumento(instrucao, "bool"))
        elif opcode == "LOAD":
            self.carregarDaMemoria(self.pegarArgumento(instrucao, "int"))
        elif opcode == "STORE":
            self.guardarNaMemoria(self.pegarArgumento(instrucao, "int"))
        elif opcode in OPERACOES_INTEIRAS:
            self.fazerContaInteira(opcode)
        elif opcode in OPERACOES_RELACIONAIS:
            self.compararNumeros(opcode)
        elif opcode in OPERACOES_IGUALDADE:
            self.compararIgualdade(opcode)
        elif opcode in OPERACOES_LOGICAS:
            self.fazerOperacaoLogica(opcode)
        elif opcode == "JMP":
            proximo_pc = self.pegarDestino(instrucao)
        elif opcode == "JMP_FALSE":
            destino = self.pegarDestino(instrucao)
            #tira a condição da pilha nos dois casos e só pula se for falsa
            if not self.desempilhar(opcode, "bool"):
                proximo_pc = destino
        elif opcode == "PRINT":
            self.imprimir()
        else:
            raise self.criarErro(f"instrução inválida '{opcode}'.")

        self.pc = proximo_pc

    def carregarDaMemoria(self, posicao: int) -> None:
        self.verificarPosicao(posicao)

        #none quer dizer que ninguém gravou nessa posição ainda
        if self.memoria[posicao] is None:
            raise self.criarErro(f"leitura da posição {posicao} antes de ser escrita.")

        self.pilha.append(self.memoria[posicao])

    def guardarNaMemoria(self, posicao: int) -> None:
        self.verificarPosicao(posicao)
        #só grava se o valor for do tipo daquela posição
        self.memoria[posicao] = self.desempilhar("STORE", self.tipos_memoria[posicao])

    def fazerContaInteira(self, opcode: str) -> None:
        #o da direita sai primeiro da pilha
        direita = self.desempilhar(opcode, "int")
        esquerda = self.desempilhar(opcode, "int")

        if opcode == "ADD":
            self.pilha.append(esquerda + direita)
        elif opcode == "SUB":
            self.pilha.append(esquerda - direita)
        elif opcode == "MUL":
            self.pilha.append(esquerda * direita)
        elif direita == 0:
            raise self.criarErro("divisão por zero.")
        else:
            self.pilha.append(dividirTruncando(esquerda, direita))

    def compararNumeros(self, opcode: str) -> None:
        direita = self.desempilhar(opcode, "int")
        esquerda = self.desempilhar(opcode, "int")

        if opcode == "LT":
            self.pilha.append(esquerda < direita)
        elif opcode == "LE":
            self.pilha.append(esquerda <= direita)
        elif opcode == "GT":
            self.pilha.append(esquerda > direita)
        else:
            self.pilha.append(esquerda >= direita)

    def compararIgualdade(self, opcode: str) -> None:
        direita = self.desempilhar(opcode)
        #o da esquerda tem que ser do mesmo tipo do da direita
        esquerda = self.desempilhar(opcode, tipoDoValor(direita))

        if opcode == "EQ":
            self.pilha.append(esquerda == direita)
        else:
            self.pilha.append(esquerda != direita)

    def fazerOperacaoLogica(self, opcode: str) -> None:
        direita = self.desempilhar(opcode, "bool")
        esquerda = self.desempilhar(opcode, "bool")

        if opcode == "AND":
            self.pilha.append(esquerda and direita)
        else:
            self.pilha.append(esquerda or direita)

    def imprimir(self) -> None:
        valor = self.desempilhar("PRINT")

        if isinstance(valor, bool):
            #python escreveria True e False então converte na mão
            self.saida.append("true" if valor else "false")
        else:
            self.saida.append(str(valor))

    def desempilhar(self, opcode: str, tipo: str | None = None) -> Any:
        if not self.pilha:
            raise self.criarErro(f"pilha insuficiente para {opcode}.")

        valor = self.pilha.pop()

        if tipo is not None and tipoDoValor(valor) != tipo:
            raise self.criarErro(
                f"tipos incompatíveis em {opcode}: "
                f"esperado '{tipo}', encontrado '{tipoDoValor(valor)}'."
            )

        return valor

    def pegarArgumento(self, instrucao: dict[str, Any], tipo: str) -> Any:
        if "arg" not in instrucao or tipoDoValor(instrucao["arg"]) != tipo:
            raise self.criarErro(f"instrução inválida: {instrucao['op']} exige argumento '{tipo}'.")

        return instrucao["arg"]

    def pegarDestino(self, instrucao: dict[str, Any]) -> int:
        destino = self.pegarArgumento(instrucao, "int")

        if not 0 <= destino < len(self.instrucoes):
            raise self.criarErro(f"destino de salto inválido ({destino}).")

        return destino

    def verificarPosicao(self, posicao: int) -> None:
        if not 0 <= posicao < len(self.memoria):
            raise self.criarErro(f"posição de memória inválida ({posicao}).")

    def criarErro(self, causa: str) -> RuntimeError:
        origem = self.mapa_origem.get(str(self.pc))
        if origem:
            return RuntimeError(f"{origem[0]}:{origem[1]}: erro de execução: {causa}")
        return RuntimeError(f"erro de execução: {causa}")
