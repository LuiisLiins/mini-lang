from typing import Any

from maquina_virtual.leitor_bytecode import validar_artefato

OPERACOES_INTEIRAS = ("ADD", "SUB", "MUL", "DIV")
OPERACOES_RELACIONAIS = ("LT", "LE", "GT", "GE")
OPERACOES_IGUALDADE = ("EQ", "NE")
OPERACOES_LOGICAS = ("AND", "OR")

def tipo_do_valor(valor: Any) -> str:
    #no python bool também é int, por isso o bool vem primeiro
    if isinstance(valor, bool):
        return "bool"
    return "int"

def dividir_truncando(esquerda: int, direita: int) -> int:
    #o // do python arredonda pra baixo, aqui tem que truncar em direção a zero
    quociente = abs(esquerda) // abs(direita)

    if (esquerda < 0) != (direita < 0):
        return -quociente
    return quociente

class MaquinaVirtual:
    def __init__(self, artefato: dict[str, Any], limite_passos: int = 1_000_000) -> None:
        validar_artefato(artefato)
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
                raise self.erro(f"pc fora do programa ({self.pc}).")

            passos += 1
            if passos > self.limite_passos:
                raise self.erro(f"limite de {self.limite_passos} passos excedido.")

            instrucao = self.instrucoes[self.pc]
            if not isinstance(instrucao, dict) or "op" not in instrucao:
                raise self.erro("instrução inválida.")

            if instrucao["op"] == "HALT":
                return self.saida

            self.ler_proxima_instrucao(instrucao)

    def ler_proxima_instrucao(self, instrucao: dict[str, Any]) -> None:
        opcode = instrucao["op"]
        proximo_pc = self.pc + 1

        if opcode == "PUSH_INT":
            self.pilha.append(self.argumento(instrucao, "int"))
        elif opcode == "PUSH_BOOL":
            self.pilha.append(self.argumento(instrucao, "bool"))
        elif opcode == "LOAD":
            self.carregar(self.argumento(instrucao, "int"))
        elif opcode == "STORE":
            self.armazenar(self.argumento(instrucao, "int"))
        elif opcode in OPERACOES_INTEIRAS:
            self.operacao_inteira(opcode)
        elif opcode in OPERACOES_RELACIONAIS:
            self.operacao_relacional(opcode)
        elif opcode in OPERACOES_IGUALDADE:
            self.operacao_igualdade(opcode)
        elif opcode in OPERACOES_LOGICAS:
            self.operacao_logica(opcode)
        elif opcode == "JMP":
            proximo_pc = self.destino(instrucao)
        elif opcode == "JMP_FALSE":
            destino = self.destino(instrucao)
            if not self.desempilhar(opcode, "bool"):
                proximo_pc = destino
        elif opcode == "PRINT":
            self.imprimir()
        else:
            raise self.erro(f"instrução inválida '{opcode}'.")

        self.pc = proximo_pc

    def carregar(self, posicao: int) -> None:
        self.verificar_posicao(posicao)

        if self.memoria[posicao] is None:
            raise self.erro(f"leitura da posição {posicao} antes de ser escrita.")

        self.pilha.append(self.memoria[posicao])

    def armazenar(self, posicao: int) -> None:
        self.verificar_posicao(posicao)
        self.memoria[posicao] = self.desempilhar("STORE", self.tipos_memoria[posicao])

    def operacao_inteira(self, opcode: str) -> None:
        direita = self.desempilhar(opcode, "int")
        esquerda = self.desempilhar(opcode, "int")

        if opcode == "ADD":
            self.pilha.append(esquerda + direita)
        elif opcode == "SUB":
            self.pilha.append(esquerda - direita)
        elif opcode == "MUL":
            self.pilha.append(esquerda * direita)
        elif direita == 0:
            raise self.erro("divisão por zero.")
        else:
            self.pilha.append(dividir_truncando(esquerda, direita))

    def operacao_relacional(self, opcode: str) -> None:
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

    def operacao_igualdade(self, opcode: str) -> None:
        direita = self.desempilhar(opcode)
        esquerda = self.desempilhar(opcode, tipo_do_valor(direita))

        if opcode == "EQ":
            self.pilha.append(esquerda == direita)
        else:
            self.pilha.append(esquerda != direita)

    def operacao_logica(self, opcode: str) -> None:
        direita = self.desempilhar(opcode, "bool")
        esquerda = self.desempilhar(opcode, "bool")

        if opcode == "AND":
            self.pilha.append(esquerda and direita)
        else:
            self.pilha.append(esquerda or direita)

    def imprimir(self) -> None:
        valor = self.desempilhar("PRINT")

        if isinstance(valor, bool):
            self.saida.append("true" if valor else "false")
        else:
            self.saida.append(str(valor))

    def desempilhar(self, opcode: str, tipo: str | None = None) -> Any:
        if not self.pilha:
            raise self.erro(f"pilha insuficiente para {opcode}.")

        valor = self.pilha.pop()

        if tipo is not None and tipo_do_valor(valor) != tipo:
            raise self.erro(
                f"tipos incompatíveis em {opcode}: "
                f"esperado '{tipo}', encontrado '{tipo_do_valor(valor)}'."
            )

        return valor

    def argumento(self, instrucao: dict[str, Any], tipo: str) -> Any:
        if "arg" not in instrucao or tipo_do_valor(instrucao["arg"]) != tipo:
            raise self.erro(f"instrução inválida: {instrucao['op']} exige argumento '{tipo}'.")

        return instrucao["arg"]

    def destino(self, instrucao: dict[str, Any]) -> int:
        destino = self.argumento(instrucao, "int")

        if not 0 <= destino < len(self.instrucoes):
            raise self.erro(f"destino de salto inválido ({destino}).")

        return destino

    def verificar_posicao(self, posicao: int) -> None:
        if not 0 <= posicao < len(self.memoria):
            raise self.erro(f"posição de memória inválida ({posicao}).")

    def erro(self, causa: str) -> RuntimeError:
        origem = self.mapa_origem.get(str(self.pc))
        if origem:
            return RuntimeError(f"{origem[0]}:{origem[1]}: erro de execução: {causa}")
        return RuntimeError(f"erro de execução: {causa}")
