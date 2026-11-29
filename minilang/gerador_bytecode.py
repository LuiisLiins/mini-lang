import json
from typing import Any

from minilang.analisador_semantico import Tipo
from minilang.gerador_ri import GeradorRI
from minilang.tokens_bytecode import OPERADORES_BINARIOS, VERSAO_FORMATO, Instrucao
from minilang.tokens_ri import (
    Constante,
    Copia,
    Desvio,
    DesvioSeFalso,
    Imprimir,
    OperacaoBinaria,
    Rotulo,
)


class GeradorBytecode:
    def __init__(self, gerador_ri: GeradorRI) -> None:
        self.gerador_ri = gerador_ri
        self.instrucoes: list[Instrucao] = []
        self.rotulos: dict[str, int] = {}
        self.posicoes: dict[Any, int] = {}
        self.tipos_memoria: list[Tipo] = []

    def gerar_codigo(self) -> list[Instrucao]:
        #primeira passagem: gera as instruções e guarda onde cada rótulo caiu
        for registro in self.gerador_ri.instrucoes:
            self.ler_proximo_registro(registro)

        self.adicionar_instrucao("HALT")

        #segunda passagem: troca o nome do rótulo pelo índice
        self.resolver_saltos()

        return self.instrucoes

    def ler_proximo_registro(self, registro: Any) -> None:
        if isinstance(registro, Rotulo):
            self.rotulos[registro.nome] = len(self.instrucoes)
        elif isinstance(registro, Copia):
            self.copia(registro)
        elif isinstance(registro, OperacaoBinaria):
            self.operacao_binaria(registro)
        elif isinstance(registro, Desvio):
            self.adicionar_instrucao("JMP", registro.rotulo, registro)
        elif isinstance(registro, DesvioSeFalso):
            self.desvio_se_falso(registro)
        elif isinstance(registro, Imprimir):
            self.imprimir(registro)

    def copia(self, registro: Copia) -> None:
        self.carregar(registro.operando, registro)
        self.adicionar_instrucao("STORE", self.posicao(registro.destino), registro)

    def operacao_binaria(self, registro: OperacaoBinaria) -> None:
        self.carregar(registro.esquerda, registro)
        self.carregar(registro.direita, registro)
        self.adicionar_instrucao(OPERADORES_BINARIOS[registro.operador], None, registro)
        self.adicionar_instrucao("STORE", self.posicao(registro.destino), registro)

    def desvio_se_falso(self, registro: DesvioSeFalso) -> None:
        self.carregar(registro.condicao, registro)
        self.adicionar_instrucao("JMP_FALSE", registro.rotulo, registro)

    def imprimir(self, registro: Imprimir) -> None:
        self.carregar(registro.operando, registro)
        self.adicionar_instrucao("PRINT", None, registro)

    def carregar(self, operando: Any, registro: Any) -> None:
        if isinstance(operando, Constante) and operando.tipo == Tipo.BOOL:
            self.adicionar_instrucao("PUSH_BOOL", operando.valor, registro)
        elif isinstance(operando, Constante):
            self.adicionar_instrucao("PUSH_INT", operando.valor, registro)
        else:
            self.adicionar_instrucao("LOAD", self.posicao(operando), registro)

    def posicao(self, operando: Any) -> int:
        #cada símbolo e cada temporário ganha sua própria posição na memória
        if operando not in self.posicoes:
            self.posicoes[operando] = len(self.tipos_memoria)
            self.tipos_memoria.append(operando.tipo)

        return self.posicoes[operando]

    def resolver_saltos(self) -> None:
        for indice, instrucao in enumerate(self.instrucoes):
            if instrucao.opcode in ("JMP", "JMP_FALSE"):
                destino = self.rotulos[instrucao.argumento]
                self.instrucoes[indice] = Instrucao(
                    instrucao.opcode, destino, instrucao.linha, instrucao.coluna
                )

    def adicionar_instrucao(self, opcode: str, argumento: Any = None, registro: Any = None) -> None:
        linha = getattr(registro, "linha", 0)
        coluna = getattr(registro, "coluna", 0)
        self.instrucoes.append(Instrucao(opcode, argumento, linha, coluna))

    def serializar(self) -> str:
        instrucoes = []
        mapa_origem = {}

        for indice, instrucao in enumerate(self.instrucoes):
            if instrucao.argumento is None:
                instrucoes.append({"op": instrucao.opcode})
            else:
                instrucoes.append({"op": instrucao.opcode, "arg": instrucao.argumento})

            if instrucao.linha > 0:
                mapa_origem[str(indice)] = [instrucao.linha, instrucao.coluna]

        artefato = {
            "versao": VERSAO_FORMATO,
            "instrucoes": instrucoes,
            "tipos_memoria": [tipo.value for tipo in self.tipos_memoria],
            "mapa_origem": mapa_origem,
        }

        return json.dumps(artefato, ensure_ascii=False, indent=2)

    def salvar(self, caminho: str) -> None:
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(self.serializar())
