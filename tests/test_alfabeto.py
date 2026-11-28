from minilang.alfabeto import (
    verifica_continuacao_ident,
    verifica_digito,
    verifica_espaco,
    verifica_inicio_ident,
    verifica_letra,
)


def test_eh_letra_aceita_apenas_ascii():
    for c in ["a", "z", "A", "Z", "m", "Q"]:
        assert verifica_letra(c) is True
    for c in ["0", "9", "_", "@", " ", "", "ã", "Ç", "é", "ñ"]:
        assert verifica_letra(c) is False


def test_eh_digito_aceita_apenas_0_a_9():
    for c in ["0", "5", "9"]:
        assert verifica_digito(c) is True
    for c in ["a", "Z", "_", "", " ", "٣"]:
        assert verifica_digito(c) is False


def test_inicio_de_identificador_aceita_letra_e_underscore():
    assert verifica_inicio_ident("a") is True
    assert verifica_inicio_ident("Z") is True
    assert verifica_inicio_ident("_") is True
    assert verifica_inicio_ident("0") is False
    assert verifica_inicio_ident("") is False


def test_continuacao_de_identificador_aceita_digito():
    assert verifica_continuacao_ident("0") is True
    assert verifica_continuacao_ident("_") is True
    assert verifica_continuacao_ident("x") is True
    assert verifica_continuacao_ident("-") is False
    assert verifica_continuacao_ident("") is False


def test_eh_espaco_cobre_espaco_tab_cr_e_nl():
    for c in [" ", "\t", "\r", "\n"]:
        assert verifica_espaco(c) is True
    for c in ["a", "0", "", "\v"]:
        assert verifica_espaco(c) is False
