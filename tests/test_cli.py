import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

def rodar(*args):
    ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, "main.py", *args],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=ambiente,
    )

def test_programa_valido_sai_com_codigo_zero():
    resultado = rodar("codigo_fonte/programa.min")
    assert resultado.returncode == 0
    assert "AST ESPERADA" not in resultado.stdout
    assert "Programa" in resultado.stdout

def test_programa_valido_nao_lista_diagnosticos():
    resultado = rodar("codigo_fonte/programa.min")
    assert "erro léxico" not in resultado.stdout
    assert "ERRO SINTÁTICO" not in resultado.stdout

def test_programa_com_erros_sai_com_codigo_um():
    resultado = rodar("codigo_fonte/erros.min")
    assert resultado.returncode == 1
    assert "erro léxico" in resultado.stdout
    assert "@" in resultado.stdout

def test_arquivo_inexistente_sai_com_codigo_dois():
    resultado = rodar("codigo_fonte/nao_existe.min")
    assert resultado.returncode == 2

def test_uso_sem_argumento_sai_com_codigo_dois():
    resultado = rodar()
    assert resultado.returncode == 2
    assert "uso:" in resultado.stderr

def test_saida_segue_o_formato_do_enunciado(tmp_path):
    programa = tmp_path / "p.min"
    programa.write_text("int x;\nx = 2 + 3 * 4;\nprint(x);\n", encoding="utf-8")
    resultado = rodar(str(programa))
    esperado = """Código-fonte
int x;
x = 2 + 3 * 4;
print(x);

Sequência de tokens
KW_INT("int") 1:1 IDENT("x") 1:5 SEMICOLON(";") 1:6
IDENT("x") 2:1 ASSIGN("=") 2:3 INT_LITERAL("2") 2:5 PLUS("+") 2:7 INT_LITERAL("3") 2:9 STAR("*") 2:11 INT_LITERAL("4") 2:13 SEMICOLON(";") 2:14
KW_PRINT("print") 3:1 LPAREN("(") 3:6 IDENT("x") 3:7 RPAREN(")") 3:8 SEMICOLON(";") 3:9
EOF("") 4:1

AST
Programa
├─ Declaracao (tipo int, nome x)
├─ Atribuicao (destino x)
│  └─ Binaria (+)
│     ├─ Inteiro (2)
│     └─ Binaria (*)
│        ├─ Inteiro (3)
│        └─ Inteiro (4)
└─ Saida
   └─ Variavel (x)
"""
    assert resultado.returncode == 0
    assert resultado.stdout.startswith(esperado)
    assert "DIAGNÓSTICOS SEMÂNTICOS" in resultado.stdout

def test_saida_funciona_com_terminal_sem_utf8():
    ambiente = dict(os.environ, PYTHONIOENCODING="cp1252")
    resultado = subprocess.run(
        [sys.executable, "main.py", "codigo_fonte/programa.min"],
        cwd=RAIZ,
        capture_output=True,
        env=ambiente,
    )
    assert resultado.returncode == 0
    assert "└─" in resultado.stdout.decode("utf-8")

def test_ast_anotada_mostra_o_tipo_da_expressao_atribuida(tmp_path):
    programa = tmp_path / "p.min"
    programa.write_text("int x; x = true;", encoding="utf-8")
    resultado = rodar(str(programa))
    assert "Atribuicao (destino x → s0, int, 1:8)" in resultado.stdout
    assert "Booleano (true, bool, 1:12)" in resultado.stdout

def test_arquivo_que_nao_e_utf8_sai_com_codigo_dois(tmp_path):
    programa = tmp_path / "p.min"
    programa.write_bytes(bytes([0xE3, 0x3B]))
    resultado = rodar(str(programa))
    assert resultado.returncode == 2
    assert "não foi possível ler" in resultado.stderr
