import json

from minilang.analisador_lexico import AnalisadorLexico
from minilang.analisador_semantico import AnalisadorSemantico
from minilang.analisador_sintatico import AnalisadorSintatico
from minilang.gerador_bytecode import GeradorBytecode
from minilang.gerador_ri import GeradorRI
from minilang.tokens_bytecode import VERSAO_FORMATO


def gerar(fonte: str) -> GeradorBytecode:
    tokens, erros = AnalisadorLexico(fonte).analisar_codigo()
    assert not erros
    programa = AnalisadorSintatico(tokens).analisar_codigo()
    analisador = AnalisadorSemantico()
    analisador.analisar_codigo(programa)
    gerador_ri = GeradorRI(analisador)
    gerador_ri.gerar_codigo(programa)
    gerador = GeradorBytecode(gerador_ri)
    gerador.gerar_codigo()
    return gerador


def texto(fonte: str) -> list[str]:
    return [str(instrucao) for instrucao in gerar(fonte).instrucoes]


def test_exemplo_do_enunciado():
    assert texto("int x;\nx = 2 + 3 * 4;\nprint(x);\n") == [
        "PUSH_INT 0",
        "STORE 0",
        "PUSH_INT 3",
        "PUSH_INT 4",
        "MUL",
        "STORE 1",
        "PUSH_INT 2",
        "LOAD 1",
        "ADD",
        "STORE 2",
        "LOAD 2",
        "STORE 0",
        "LOAD 0",
        "PRINT",
        "HALT",
    ]


def test_mapeamento_de_memoria_do_enunciado():
    gerador = gerar("int x;\nx = 2 + 3 * 4;\nprint(x);\n")
    assert [tipo.value for tipo in gerador.tipos_memoria] == ["int", "int", "int"]


def test_programa_vazio_gera_apenas_halt():
    assert texto("") == ["HALT"]


def test_constantes_booleanas_usam_push_bool():
    assert texto("bool b;\nb = true;") == [
        "PUSH_BOOL false",
        "STORE 0",
        "PUSH_BOOL true",
        "STORE 0",
        "HALT",
    ]


def test_todos_os_operadores_binarios():
    pares = {
        "1 + 2": "ADD", "1 - 2": "SUB", "1 * 2": "MUL", "1 / 2": "DIV",
        "1 < 2": "LT", "1 <= 2": "LE", "1 > 2": "GT", "1 >= 2": "GE",
        "1 == 2": "EQ", "1 != 2": "NE",
        "true AND false": "AND", "true OR false": "OR",
    }
    for expressao, opcode in pares.items():
        assert opcode in texto(f"print({expressao});")


def test_sub_empilha_esquerda_antes_da_direita():
    assert texto("print(10 - 3);")[:3] == ["PUSH_INT 10", "PUSH_INT 3", "SUB"]


def test_while_salta_de_volta_para_a_condicao():
    instrucoes = texto("int i;\nwhile (i < 2) { i = i + 1; }")
    inicio_condicao = 2
    assert instrucoes[inicio_condicao] == "LOAD 0"
    assert f"JMP {inicio_condicao}" in instrucoes
    salto_falso = next(i for i in instrucoes if i.startswith("JMP_FALSE"))
    assert instrucoes[int(salto_falso.split()[1])] == "HALT"


def test_if_else_pula_o_ramo_alternativo():
    instrucoes = texto("if (true) { print(1); } else { print(2); }")
    assert instrucoes == [
        "PUSH_BOOL true",
        "JMP_FALSE 5",
        "PUSH_INT 1",
        "PRINT",
        "JMP 7",
        "PUSH_INT 2",
        "PRINT",
        "HALT",
    ]


def test_rotulo_final_aponta_para_halt():
    instrucoes = texto("if (true) { }")
    assert instrucoes == ["PUSH_BOOL true", "JMP_FALSE 2", "HALT"]


def test_sombreamento_usa_posicoes_distintas():
    gerador = gerar("int x;\n{ bool x; x = true; }\nx = 1;")
    assert [tipo.value for tipo in gerador.tipos_memoria] == ["int", "bool"]


def test_serializacao_tem_campos_obrigatorios():
    gerador = gerar("print(1 / 0);")
    artefato = json.loads(gerador.serializar())
    assert artefato["versao"] == VERSAO_FORMATO
    assert artefato["instrucoes"][2] == {"op": "DIV"}
    assert artefato["instrucoes"][-1] == {"op": "HALT"}
    assert artefato["tipos_memoria"] == ["int"]
    assert artefato["mapa_origem"]["2"] == [1, 9]


def test_salvar_grava_arquivo(tmp_path):
    caminho = tmp_path / "programa.bc"
    gerar("print(7);").salvar(str(caminho))
    artefato = json.loads(caminho.read_text(encoding="utf-8"))
    assert [i["op"] for i in artefato["instrucoes"]] == ["PUSH_INT", "PRINT", "HALT"]
