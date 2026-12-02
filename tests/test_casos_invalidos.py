import json
import subprocess
import sys
from pathlib import Path

import pytest

from analisador_lexico.analisador_lexico import AnalisadorLexico
from analisador_lexico.tokens import TipoToken
from analisador_semantico.analisador_semantico import AnalisadorSemantico
from analisador_sintatico.analisador_sintatico import AnalisadorSintatico
from compilador import compilar
from maquina_virtual.maquina_virtual import MaquinaVirtual

RAIZ = Path(__file__).resolve().parent.parent

def errosSemanticos(fonte):
    tokens, erros = AnalisadorLexico(fonte).analisar()
    assert not erros
    analisador = AnalisadorSemantico()
    analisador.analisar(AnalisadorSintatico(tokens).analisar())
    return analisador.erros

#tabela de casos inválidos da seção G
def test_erro_lexico_continua_a_varredura():
    tokens, erros = AnalisadorLexico("@x").analisar()
    assert len(erros) == 1 and erros[0].startswith("1:1")
    assert [t.tipo for t in tokens] == [TipoToken.IDENT, TipoToken.EOF]

@pytest.mark.parametrize(
    "fonte, coluna",
    [
        ("print(2 + );", 11),
        ("if (true) print(1);", 11),
        ("int x = 2;", 7),
        ("print(-7);", 7),
        ("print(1 < 2 < 3);", 13),
        ("print(true == false == false);", 21),
    ],
)
def test_erros_sintaticos(fonte, coluna):
    tokens, _ = AnalisadorLexico(fonte).analisar()
    with pytest.raises(SyntaxError) as info:
        AnalisadorSintatico(tokens).analisar()
    assert f"linha 1, coluna {coluna}" in str(info.value)

@pytest.mark.parametrize(
    "fonte, posicoes, trecho",
    [
        ("print(y);", ["1:7"], "'y'"),
        ("int x; bool x;", ["1:13"], "1:5"),
        ("int x; x = true;", ["1:8"], "bool"),
        ("print(1 == true);", ["1:9"], "iguais"),
        ("if (1) { print(7); }", ["1:1"], "int"),
        ("if (false) { print(y); }", ["1:20"], "'y'"),
        ("z = y + 1;", ["1:1", "1:5"], "'z'"),
    ],
)
def test_erros_semanticos(fonte, posicoes, trecho):
    erros = errosSemanticos(fonte)
    assert [erro.split(": ")[0] for erro in erros] == posicoes
    assert trecho in erros[0]

def test_redeclaracao_preserva_o_primeiro_simbolo():
    tokens, _ = AnalisadorLexico("int x; bool x;").analisar()
    analisador = AnalisadorSemantico()
    analisador.analisar(AnalisadorSintatico(tokens).analisar())
    assert analisador.escopo_atual.simbolos["x"].tipo.value == "int"

def test_lexer_diferencia_maiusculas():
    tokens, _ = AnalisadorLexico("True and ANDx trueValue AND true").analisar()
    assert [t.tipo for t in tokens] == [
        TipoToken.IDENT,
        TipoToken.IDENT,
        TipoToken.IDENT,
        TipoToken.IDENT,
        TipoToken.AND,
        TipoToken.BOOL_LITERAL,
        TipoToken.EOF,
    ]

def test_prefixos_reservados_sao_identificadores():
    gerador, erros = compilar("int iff; int whilex; iff = 1; whilex = 2; print(iff + whilex);")
    assert not erros
    assert MaquinaVirtual(json.loads(gerador.serializar())).executar() == ["3"]

#os arquivos da pasta codigo_fonte com a saída que cada um tem que dar
@pytest.mark.parametrize(
    "arquivo, esperado",
    [
        ("programa.min", ["14"]),
        ("laco_booleano.min", ["2", "1", "true"]),
        ("sombreamento.min", ["7", "true", "7"]),
        ("reinicializacao.min", ["1", "1"]),
        ("if_else.min", ["true", "3"]),
        ("vazio.min", []),
        ("somente_comentario.min", []),
        ("blocos_vazios.min", []),
    ],
)
def test_programas_de_exemplo(arquivo, esperado):
    fonte = (RAIZ / "codigo_fonte" / arquivo).read_text(encoding="utf-8-sig")
    gerador, erros = compilar(fonte)
    assert not erros, erros
    assert MaquinaVirtual(json.loads(gerador.serializar())).executar() == esperado

@pytest.mark.parametrize("arquivo", ["erros.min", "atividade_semantica.min", "erro_sintatico.min"])
def test_exemplos_invalidos_nao_compilam(arquivo):
    fonte = (RAIZ / "codigo_fonte" / arquivo).read_text(encoding="utf-8-sig")
    _, erros = compilar(fonte)
    assert erros

def test_bytecode_salvo_roda_sozinho_na_vm():
    resultado = subprocess.run(
        [sys.executable, "vm.py", str(RAIZ / "codigo_fonte" / "programa.bc")],
        cwd=RAIZ,
        capture_output=True,
        text=True,
    )
    assert resultado.returncode == 0
    assert resultado.stdout.strip() == "14"
