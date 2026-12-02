from analisador_lexico.alfabeto import (
    podeContinuarIdentificador,
    ehDigito,
    ehEspaco,
    podeIniciarIdentificador,
    ehLetra,
)

def test_eh_letra_aceita_apenas_ascii():
    for c in ["a", "z", "A", "Z", "m", "Q"]:
        assert ehLetra(c) is True
    for c in ["0", "9", "_", "@", " ", "", "ã", "Ç", "é", "ñ"]:
        assert ehLetra(c) is False

def test_eh_digito_aceita_apenas_0_a_9():
    for c in ["0", "5", "9"]:
        assert ehDigito(c) is True
    for c in ["a", "Z", "_", "", " ", "٣"]:
        assert ehDigito(c) is False

def test_inicio_de_identificador_aceita_letra_e_underscore():
    assert podeIniciarIdentificador("a") is True
    assert podeIniciarIdentificador("Z") is True
    assert podeIniciarIdentificador("_") is True
    assert podeIniciarIdentificador("0") is False
    assert podeIniciarIdentificador("") is False

def test_continuacao_de_identificador_aceita_digito():
    assert podeContinuarIdentificador("0") is True
    assert podeContinuarIdentificador("_") is True
    assert podeContinuarIdentificador("x") is True
    assert podeContinuarIdentificador("-") is False
    assert podeContinuarIdentificador("") is False

def test_eh_espaco_cobre_espaco_tab_cr_e_nl():
    for c in [" ", "\t", "\r", "\n"]:
        assert ehEspaco(c) is True
    for c in ["a", "0", "", "\v"]:
        assert ehEspaco(c) is False
