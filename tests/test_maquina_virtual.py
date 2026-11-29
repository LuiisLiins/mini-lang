import json

import pytest

from maquina_virtual.erros import ErroExecucao
from maquina_virtual.leitor_bytecode import VERSAO_SUPORTADA, ler_arquivo
from maquina_virtual.maquina_virtual import MaquinaVirtual, dividir_truncando


def artefato(instrucoes, tipos_memoria=None, mapa_origem=None):
    return {
        "versao": VERSAO_SUPORTADA,
        "instrucoes": instrucoes,
        "tipos_memoria": tipos_memoria or [],
        "mapa_origem": mapa_origem or {},
    }


def executar(instrucoes, tipos_memoria=None, mapa_origem=None):
    return MaquinaVirtual(artefato(instrucoes, tipos_memoria, mapa_origem)).executar()


def erro_de(instrucoes, tipos_memoria=None, mapa_origem=None) -> ErroExecucao:
    with pytest.raises(ErroExecucao) as info:
        executar(instrucoes, tipos_memoria, mapa_origem)
    return info.value


def test_halt_sem_saida():
    assert executar([{"op": "HALT"}]) == []


def test_load_e_store():
    assert executar(
        [
            {"op": "PUSH_INT", "arg": 42},
            {"op": "STORE", "arg": 0},
            {"op": "LOAD", "arg": 0},
            {"op": "PRINT"},
            {"op": "HALT"},
        ],
        ["int"],
    ) == ["42"]


def test_print_de_booleano():
    assert executar([{"op": "PUSH_BOOL", "arg": True}, {"op": "PRINT"}, {"op": "HALT"}]) == ["true"]


@pytest.mark.parametrize(
    "opcode, esquerda, direita, esperado",
    [
        ("ADD", 7, 2, "9"),
        ("SUB", 7, 2, "5"),
        ("MUL", 7, 2, "14"),
        ("DIV", 7, 2, "3"),
        ("DIV", -7, 2, "-3"),
        ("DIV", 7, -2, "-3"),
        ("DIV", -7, -2, "3"),
        ("LT", 1, 2, "true"),
        ("LE", 2, 2, "true"),
        ("GT", 1, 2, "false"),
        ("GE", 1, 2, "false"),
        ("EQ", 3, 3, "true"),
        ("NE", 3, 3, "false"),
    ],
)
def test_operacoes_inteiras(opcode, esquerda, direita, esperado):
    assert executar(
        [
            {"op": "PUSH_INT", "arg": esquerda},
            {"op": "PUSH_INT", "arg": direita},
            {"op": opcode},
            {"op": "PRINT"},
            {"op": "HALT"},
        ]
    ) == [esperado]


@pytest.mark.parametrize(
    "opcode, esquerda, direita, esperado",
    [
        ("AND", True, False, "false"),
        ("OR", True, False, "true"),
        ("EQ", False, False, "true"),
        ("NE", True, False, "true"),
    ],
)
def test_operacoes_booleanas(opcode, esquerda, direita, esperado):
    assert executar(
        [
            {"op": "PUSH_BOOL", "arg": esquerda},
            {"op": "PUSH_BOOL", "arg": direita},
            {"op": opcode},
            {"op": "PRINT"},
            {"op": "HALT"},
        ]
    ) == [esperado]


def test_divisao_trunca_sem_float():
    assert dividir_truncando(-7, 2) == -3
    assert dividir_truncando(2**40 + 1, 2) == 2**39


def test_jmp_false_consome_a_condicao_nos_dois_caminhos():
    for condicao in (True, False):
        maquina = MaquinaVirtual(
            artefato(
                [
                    {"op": "PUSH_BOOL", "arg": condicao},
                    {"op": "JMP_FALSE", "arg": 2},
                    {"op": "HALT"},
                ]
            )
        )
        maquina.executar()
        assert maquina.pilha == []


def test_jmp_false_desvia_so_quando_falso():
    programa = lambda condicao: [
        {"op": "PUSH_BOOL", "arg": condicao},
        {"op": "JMP_FALSE", "arg": 4},
        {"op": "PUSH_INT", "arg": 1},
        {"op": "PRINT"},
        {"op": "HALT"},
    ]
    assert executar(programa(True)) == ["1"]
    assert executar(programa(False)) == []


def test_jmp_incondicional():
    assert executar(
        [
            {"op": "JMP", "arg": 3},
            {"op": "PUSH_INT", "arg": 1},
            {"op": "PRINT"},
            {"op": "HALT"},
        ]
    ) == []


def test_execucoes_sao_isoladas():
    maquina = MaquinaVirtual(
        artefato(
            [
                {"op": "LOAD", "arg": 0},
                {"op": "PRINT"},
                {"op": "HALT"},
            ],
            ["int"],
        )
    )
    maquina.memoria = [99]
    with pytest.raises(ErroExecucao, match="antes de ser escrita"):
        maquina.executar()


def test_executar_duas_vezes_da_a_mesma_saida():
    maquina = MaquinaVirtual(artefato([{"op": "PUSH_INT", "arg": 5}, {"op": "PRINT"}, {"op": "HALT"}]))
    assert maquina.executar() == ["5"]
    assert maquina.executar() == ["5"]


def test_divisao_por_zero_aponta_para_a_origem():
    erro = erro_de(
        [
            {"op": "PUSH_INT", "arg": 1},
            {"op": "PUSH_INT", "arg": 0},
            {"op": "DIV"},
            {"op": "HALT"},
        ],
        mapa_origem={"2": [1, 9]},
    )
    assert "divisão por zero" in str(erro)
    assert erro.origem == [1, 9]


def test_instrucao_invalida():
    assert "instrução inválida" in str(erro_de([{"op": "XYZ"}, {"op": "HALT"}]))


def test_argumento_ausente_e_instrucao_invalida():
    assert "instrução inválida" in str(erro_de([{"op": "PUSH_INT"}, {"op": "HALT"}]))


def test_posicao_de_memoria_invalida():
    assert "posição de memória inválida" in str(erro_de([{"op": "LOAD", "arg": 3}, {"op": "HALT"}], ["int"]))


def test_destino_de_salto_invalido():
    assert "destino de salto inválido" in str(erro_de([{"op": "JMP", "arg": 50}, {"op": "HALT"}]))


def test_leitura_de_posicao_nao_escrita():
    assert "antes de ser escrita" in str(erro_de([{"op": "LOAD", "arg": 0}, {"op": "HALT"}], ["int"]))


def test_tipos_incompativeis_na_operacao():
    erro = erro_de(
        [{"op": "PUSH_INT", "arg": 1}, {"op": "PUSH_BOOL", "arg": True}, {"op": "ADD"}, {"op": "HALT"}]
    )
    assert "tipos incompatíveis" in str(erro)


def test_tipos_incompativeis_no_store():
    erro = erro_de([{"op": "PUSH_BOOL", "arg": True}, {"op": "STORE", "arg": 0}, {"op": "HALT"}], ["int"])
    assert "tipos incompatíveis" in str(erro)


def test_igualdade_com_tipos_diferentes():
    erro = erro_de(
        [{"op": "PUSH_INT", "arg": 1}, {"op": "PUSH_BOOL", "arg": True}, {"op": "EQ"}, {"op": "HALT"}]
    )
    assert "tipos incompatíveis" in str(erro)


def test_pilha_insuficiente():
    assert "pilha insuficiente" in str(erro_de([{"op": "PUSH_INT", "arg": 1}, {"op": "ADD"}, {"op": "HALT"}]))


def test_programa_sem_halt():
    assert "pc fora do programa" in str(erro_de([{"op": "PUSH_INT", "arg": 1}]))


def test_limite_de_passos():
    maquina = MaquinaVirtual(artefato([{"op": "JMP", "arg": 0}]), limite_passos=100)
    with pytest.raises(ErroExecucao, match="limite"):
        maquina.executar()


def test_leitor_rejeita_versao_desconhecida(tmp_path):
    caminho = tmp_path / "x.bc"
    dados = artefato([{"op": "HALT"}])
    dados["versao"] = "outra/9"
    caminho.write_text(json.dumps(dados), encoding="utf-8")
    with pytest.raises(ErroExecucao, match="versão"):
        ler_arquivo(str(caminho))


def test_leitor_rejeita_campo_ausente(tmp_path):
    caminho = tmp_path / "x.bc"
    caminho.write_text(json.dumps({"versao": VERSAO_SUPORTADA}), encoding="utf-8")
    with pytest.raises(ErroExecucao, match="instrucoes"):
        ler_arquivo(str(caminho))


def test_leitor_rejeita_json_invalido(tmp_path):
    caminho = tmp_path / "x.bc"
    caminho.write_text("{ isso não é json", encoding="utf-8")
    with pytest.raises(ErroExecucao):
        ler_arquivo(str(caminho))
