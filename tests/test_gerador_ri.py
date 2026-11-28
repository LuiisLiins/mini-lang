import pytest

from minilang.analisador_lexico import AnalisadorLexico
from minilang.analisador_semantico import AnalisadorSemantico
from minilang.analisador_sintatico import AnalisadorSintatico
from minilang.gerador_ri import GeradorRI
from minilang.tokens_ri import Rotulo


def gerar(fonte: str) -> GeradorRI:
    tokens, erros = AnalisadorLexico(fonte).analisar_codigo()
    assert not erros
    programa = AnalisadorSintatico(tokens).analisar_codigo()
    analisador = AnalisadorSemantico()
    analisador.analisar_codigo(programa)
    gerador = GeradorRI(analisador)
    gerador.gerar_codigo(programa)
    return gerador


def texto(fonte: str) -> list[str]:
    return [str(instrucao) for instrucao in gerar(fonte).instrucoes]


def test_exemplo_do_enunciado():
    assert texto("int x;\nx = 2 + 3 * 4;\nprint(x);\n") == [
        "s0 = 0",
        "t1 = 3 * 4",
        "t2 = 2 + t1",
        "s0 = t2",
        "PRINT s0",
    ]


def test_programa_vazio_gera_ri_vazia():
    assert texto("") == []


def test_declaracao_bool_inicializa_com_false():
    assert texto("bool b;") == ["s0 = false"]


def test_associatividade_a_esquerda():
    assert texto("print(10 - 3 - 2);") == ["t1 = 10 - 3", "t2 = t1 - 2", "PRINT t2"]


def test_tipos_dos_temporarios():
    gerador = gerar("print(1 < 2 == true);")
    assert [t.tipo.value for t in gerador.temporarios] == ["bool", "bool"]


def test_if_sem_else():
    assert texto("if (true) { print(1); }") == [
        "IF_FALSE true GOTO L1",
        "PRINT 1",
        "L1:",
    ]


def test_if_com_else_salta_para_depois_do_senao():
    assert texto("if (false) { print(1); } else { print(2); }") == [
        "IF_FALSE false GOTO L1",
        "PRINT 1",
        "GOTO L2",
        "L1:",
        "PRINT 2",
        "L2:",
    ]


def test_while_volta_para_o_calculo_da_condicao():
    assert texto("int i;\nwhile (i < 2) { i = i + 1; }") == [
        "s0 = 0",
        "L1:",
        "t1 = s0 < 2",
        "IF_FALSE t1 GOTO L2",
        "t2 = s0 + 1",
        "s0 = t2",
        "GOTO L1",
        "L2:",
    ]


def test_declaracao_no_laco_reinicializa_a_cada_iteracao():
    instrucoes = texto("while (true) { int k; }")
    assert instrucoes.index("s0 = 0") > instrucoes.index("L1:")


def test_sombreamento_gera_simbolos_distintos():
    fonte = "int x;\nx = 7;\n{\nprint(x);\nbool x;\nx = true;\nprint(x);\n}\nprint(x);\n"
    assert texto(fonte) == [
        "s0 = 0",
        "s0 = 7",
        "PRINT s0",
        "s1 = false",
        "s1 = true",
        "PRINT s1",
        "PRINT s0",
    ]


def test_rotulos_sao_unicos_e_todo_salto_e_valido():
    gerador = gerar("int n;\nwhile (n < 3) { if (n == 1) { print(n); } else { } n = n + 1; }")
    definidos = [i.nome for i in gerador.instrucoes if isinstance(i, Rotulo)]
    assert len(definidos) == len(set(definidos))
    for instrucao in gerador.instrucoes:
        if hasattr(instrucao, "rotulo"):
            assert instrucao.rotulo in definidos


def test_instrucoes_guardam_posicao_de_origem():
    gerador = gerar("print(1 / 0);")
    divisao = gerador.instrucoes[0]
    assert (divisao.linha, divisao.coluna) == (1, 9)


def test_erro_semantico_bloqueia_geracao():
    tokens, _ = AnalisadorLexico("print(y);").analisar_codigo()
    programa = AnalisadorSintatico(tokens).analisar_codigo()
    analisador = AnalisadorSemantico()
    analisador.analisar_codigo(programa)
    with pytest.raises(ValueError):
        GeradorRI(analisador).gerar_codigo(programa)
