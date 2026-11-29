import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from compilador import compilar
from maquina_virtual.erros import ErroExecucao
from maquina_virtual.maquina_virtual import MaquinaVirtual

RAIZ = Path(__file__).resolve().parent.parent


def rodar_fonte(fonte: str) -> list[str]:
    gerador, erros = compilar(fonte)
    assert not erros, erros
    return MaquinaVirtual(json.loads(gerador.serializar())).executar()


def rodar_script(*args):
    ambiente = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, *args],
        cwd=RAIZ,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=ambiente,
    )


@pytest.mark.parametrize(
    "fonte, esperado",
    [
        ("print(2 + 3 * 4);", ["14"]),
        ("print((2 + 3) * 4);", ["20"]),
        ("print(10 - 3 - 2);", ["5"]),
        ("print((0 - 7) / 2);", ["-3"]),
        ("print(true OR false AND false);", ["true"]),
        ("print((true OR false) AND false);", ["false"]),
        ("print((1 < 2) == true);", ["true"]),
        ("print(1 < 2 == true);", ["true"]),
        ("int x; bool b; print(x); print(b);", ["0", "false"]),
        ("", []),
        ("// só comentário\n", []),
        ("{ } { { } }", []),
        ("print(1 != 2); print(2 <= 2); print(3 >= 4); print(true != false);", ["true", "true", "false", "true"]),
    ],
)
def test_testes_publicos_de_referencia(fonte, esperado):
    assert rodar_fonte(fonte) == esperado


def test_exemplo_completo_do_enunciado():
    assert rodar_fonte("int x;\nx = 2 + 3 * 4;\nprint(x);\n") == ["14"]


def test_conferencia_com_booleanos_e_laco():
    fonte = (
        "int n;\nbool ativo;\nn = {n};\nativo = true;\n"
        "while (ativo AND (n > 0)) {{\n    print(n);\n    n = n - 1;\n}}\nprint(n == 0);\n"
    )
    assert rodar_fonte(fonte.format(n=2)) == ["2", "1", "true"]
    assert rodar_fonte(fonte.format(n=1)) == ["1", "true"]


@pytest.mark.parametrize("vezes, esperado", [(0, []), (1, ["0"]), (3, ["0", "1", "2"])])
def test_laco_com_zero_uma_e_varias_iteracoes(vezes, esperado):
    fonte = f"int i;\nwhile (i < {vezes}) {{ print(i); i = i + 1; }}"
    assert rodar_fonte(fonte) == esperado


def test_if_else_executa_os_dois_ramos():
    assert rodar_fonte("if (true) { print(1); } else { print(2); }") == ["1"]
    assert rodar_fonte("if (false) { print(1); } else { print(2); }") == ["2"]


def test_sombreamento():
    fonte = "int x;\nx = 7;\n{\n    print(x);\n    bool x;\n    x = true;\n    print(x);\n}\nprint(x);\n"
    assert rodar_fonte(fonte) == ["7", "true", "7"]


def test_reinicializacao_local_no_laco():
    fonte = "int i;\ni = 0;\nwhile (i < 2) {\n    int k;\n    k = k + 1;\n    print(k);\n    i = i + 1;\n}\n"
    assert rodar_fonte(fonte) == ["1", "1"]


def test_estruturas_aninhadas_e_declaracao_depois_de_comando():
    fonte = (
        "int i;\nwhile (i < 3) {\n    if (i == 1) { print(100); } else { int j; j = i * 10; print(j); }\n"
        "    i = i + 1;\n}\nint ANDx;\nANDx = 5;\nprint(ANDx);\n"
    )
    assert rodar_fonte(fonte) == ["0", "100", "20", "5"]


def test_crlf_e_tab():
    assert rodar_fonte("int x;\r\n\tx = 3;\r\n\tprint(x);\r\n") == ["3"]


def test_if_falso_nao_executa_divisao():
    assert rodar_fonte("if (false) { print(1 / 0); }") == []


@pytest.mark.parametrize("fonte, posicao", [("print(1 / 0);", [1, 9]), ("print(false AND (1 / 0 > 0));", [1, 20])])
def test_divisao_por_zero_sem_curto_circuito(fonte, posicao):
    gerador, _ = compilar(fonte)
    with pytest.raises(ErroExecucao) as info:
        MaquinaVirtual(json.loads(gerador.serializar())).executar()
    assert info.value.origem == posicao


@pytest.mark.parametrize(
    "fonte",
    ["@x", "print(2 + );", "if (true) print(1);", "int x = 2;", "print(-7);", "print(y);", "z = y + 1;"],
)
def test_erro_de_compilacao_nao_gera_bytecode(fonte):
    gerador, erros = compilar(fonte)
    assert gerador is None
    assert erros


def test_compilador_e_vm_separados(tmp_path):
    fonte = tmp_path / "programa.min"
    bytecode = tmp_path / "programa.bc"
    fonte.write_text("print(2 + 3 * 4);\n", encoding="utf-8")

    compilacao = rodar_script("compilador.py", str(fonte), "-o", str(bytecode))
    assert compilacao.returncode == 0

    fonte.unlink()
    execucao = rodar_script("vm.py", str(bytecode))
    assert execucao.returncode == 0
    assert execucao.stdout.splitlines() == ["14"]


def test_erro_de_compilacao_nao_sobrescreve_bytecode_anterior(tmp_path):
    fonte = tmp_path / "programa.min"
    bytecode = tmp_path / "programa.bc"
    fonte.write_text("print(1);", encoding="utf-8")
    rodar_script("compilador.py", str(fonte), "-o", str(bytecode))
    anterior = bytecode.read_text(encoding="utf-8")

    fonte.write_text("print(y);", encoding="utf-8")
    compilacao = rodar_script("compilador.py", str(fonte), "-o", str(bytecode))
    assert compilacao.returncode == 1
    assert bytecode.read_text(encoding="utf-8") == anterior


def test_main_bloqueia_execucao_com_erro_de_compilacao(tmp_path):
    fonte = tmp_path / "programa.min"
    (tmp_path / "programa.bc").write_text("{}", encoding="utf-8")
    fonte.write_text("print(y);", encoding="utf-8")
    resultado = rodar_script("main.py", str(fonte))
    assert resultado.returncode == 1
    assert "SAÍDA DO PROGRAMA" not in resultado.stdout


def test_main_executa_a_compilacao_atual(tmp_path):
    fonte = tmp_path / "programa.min"
    fonte.write_text("print(7);", encoding="utf-8")
    assert rodar_script("main.py", str(fonte)).stdout.rstrip().endswith("7")
    fonte.write_text("print(8);", encoding="utf-8")
    assert rodar_script("main.py", str(fonte)).stdout.rstrip().endswith("8")


def test_vm_com_erro_de_execucao_sai_com_codigo_um(tmp_path):
    fonte = tmp_path / "p.min"
    bytecode = tmp_path / "p.bc"
    fonte.write_text("print(1);\nprint(1 / 0);", encoding="utf-8")
    rodar_script("compilador.py", str(fonte), "-o", str(bytecode))
    resultado = rodar_script("vm.py", str(bytecode))
    assert resultado.returncode == 1
    assert resultado.stdout.splitlines() == ["1"]
    assert "2:9" in resultado.stderr and "divisão por zero" in resultado.stderr
