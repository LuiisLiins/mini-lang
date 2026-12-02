import json
from typing import Any

from analisador_semantico.analisador_semantico import Tipo
from gerador_ri.gerador_ri import GeradorRI
from gerador_bytecode.tokens_bytecode import OPERADORES_BINARIOS, Instrucao
from gerador_ri.tokens_ri import (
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

    def gerar(self) -> list[Instrucao]:
        #primeira passagem: gera as instruções e guarda onde cada rótulo caiu
        for registro in self.gerador_ri.instrucoes:
            self.traduzirRegistro(registro)

        self.emitir("HALT")

        #segunda passagem: troca o nome do rótulo pelo índice
        self.resolverSaltos()

        return self.instrucoes

    def traduzirRegistro(self, registro: Any) -> None:
        if isinstance(registro, Rotulo):
            #rótulo não vira instrução só marca o índice da próxima
            self.rotulos[registro.nome] = len(self.instrucoes)
        elif isinstance(registro, Copia):
            self.traduzirCopia(registro)
        elif isinstance(registro, OperacaoBinaria):
            self.traduzirOperacao(registro)
        elif isinstance(registro, Desvio):
            self.emitir("JMP", registro.rotulo, registro)
        elif isinstance(registro, DesvioSeFalso):
            self.traduzirDesvioSeFalso(registro)
        elif isinstance(registro, Imprimir):
            self.traduzirPrint(registro)

    def traduzirCopia(self, registro: Copia) -> None:
        self.empilharOperando(registro.operando, registro)
        self.emitir("STORE", self.posicaoNaMemoria(registro.destino), registro)

    def traduzirOperacao(self, registro: OperacaoBinaria) -> None:
        self.empilharOperando(registro.esquerda, registro)
        self.empilharOperando(registro.direita, registro)
        self.emitir(OPERADORES_BINARIOS[registro.operador], None, registro)
        self.emitir("STORE", self.posicaoNaMemoria(registro.destino), registro)

    def traduzirDesvioSeFalso(self, registro: DesvioSeFalso) -> None:
        self.empilharOperando(registro.condicao, registro)
        self.emitir("JMP_FALSE", registro.rotulo, registro)

    def traduzirPrint(self, registro: Imprimir) -> None:
        self.empilharOperando(registro.operando, registro)
        self.emitir("PRINT", None, registro)

    def empilharOperando(self, operando: Any, registro: Any) -> None:
        if isinstance(operando, Constante) and operando.tipo == Tipo.BOOL:
            self.emitir("PUSH_BOOL", operando.valor, registro)
        elif isinstance(operando, Constante):
            self.emitir("PUSH_INT", operando.valor, registro)
        else:
            self.emitir("LOAD", self.posicaoNaMemoria(operando), registro)

    def posicaoNaMemoria(self, operando: Any) -> int:
        #cada símbolo e cada temporário ganha sua própria posição na memória
        if operando not in self.posicoes:
            self.posicoes[operando] = len(self.tipos_memoria)
            self.tipos_memoria.append(operando.tipo)

        return self.posicoes[operando]

    def resolverSaltos(self) -> None:
        for indice, instrucao in enumerate(self.instrucoes):
            if instrucao.opcode in ("JMP", "JMP_FALSE"):
                destino = self.rotulos[instrucao.argumento]
                self.instrucoes[indice] = Instrucao(
                    instrucao.opcode, destino, instrucao.linha, instrucao.coluna
                )

    def emitir(self, opcode: str, argumento: Any = None, registro: Any = None) -> None:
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

            #guarda de onde veio a instrução pra mostrar no erro de execução
            if instrucao.linha > 0:
                mapa_origem[str(indice)] = [instrucao.linha, instrucao.coluna]

        artefato = {
            "versao": "minilang-bytecode/1",
            "instrucoes": instrucoes,
            "tipos_memoria": [tipo.value for tipo in self.tipos_memoria],
            "mapa_origem": mapa_origem,
        }

        return json.dumps(artefato, ensure_ascii=False, indent=2)

    def salvar(self, caminho: str) -> None:
        with open(caminho, "w", encoding="utf-8") as arquivo:
            arquivo.write(self.serializar())
