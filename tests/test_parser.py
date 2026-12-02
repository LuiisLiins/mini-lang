from dataclasses import fields, is_dataclass
import pytest
from analisador_sintatico.tokens_ast import Atribuicao, Binaria, Declaracao, Inteiro, Programa, Saida, Variavel
from analisador_lexico.analisador_lexico import AnalisadorLexico
from analisador_sintatico.analisador_sintatico import AnalisadorSintatico

def analisar(fonte):
    tokens, _ = AnalisadorLexico(fonte).analisar()
    return AnalisadorSintatico(tokens).analisar()

def estrutura(no):
    #compara só a forma da árvore sem olhar linha e coluna
    if is_dataclass(no):
        return (type(no).__name__,) + tuple(
            estrutura(getattr(no, campo.name)) for campo in fields(no) if campo.name not in ("linha", "coluna")
        )
    if isinstance(no, list):
        return [estrutura(item) for item in no]
    return no

def test_programa_simples_com_declaracao_atribuicao_e_saida():
    ast = analisar("int x; x = 2 + 3 * 4; print(x);")
    assert isinstance(ast, Programa)
    assert len(ast.declaracoes) == 3
    assert estrutura(ast.declaracoes[0]) == estrutura(Declaracao("x"))
    assert estrutura(ast.declaracoes[1]) == estrutura(Atribuicao(
        "x",
        Binaria("+", Inteiro(2), Binaria("*", Inteiro(3), Inteiro(4))),
    ))
    assert estrutura(ast.declaracoes[2]) == estrutura(Saida(Variavel("x")))

def test_expressao_precedencia_produto_na_raiz():
    ast = analisar("print((2+3)*4);")
    assert len(ast.declaracoes) == 1
    saida = ast.declaracoes[0]

    assert estrutura(saida) == estrutura(Saida(
        Binaria("*", Binaria("+", Inteiro(2), Inteiro(3)), Inteiro(4))
    ))

def test_expressao_associatividade_a_esquerda():
    ast = analisar("print(10 - 3 - 2);")
    saida = ast.declaracoes[0]

    assert estrutura(saida) == estrutura(Saida(
        Binaria("-", Binaria("-", Inteiro(10), Inteiro(3)), Inteiro(2))
    ))

def test_sintaticamente_valido_com_variavel():
    ast = analisar("print(y);")
    assert len(ast.declaracoes) == 1
    assert estrutura(ast.declaracoes[0]) == estrutura(Saida(Variavel("y")))

def test_entrada_vazia_retorna_programa_vazio():
    ast = analisar("")
    assert isinstance(ast, Programa)
    assert len(ast.declaracoes) == 0

def test_erro_sintatico_sinalizado_com_posicao_correta():
    with pytest.raises(SyntaxError) as excinfo:
        analisar("print(2+);")

    mensagem = str(excinfo.value)
    assert "linha 1" in mensagem
    assert "coluna 9" in mensagem
    assert "')'" in mensagem