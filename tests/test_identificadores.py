from minilang.analisador_lexico import AnalisadorLexico
from minilang.tokens import TipoToken


def pares(fonte):
    tokens, _ = AnalisadorLexico(fonte).analisar_codigo()
    return [(token.tipo, token.lexema) for token in tokens]


def test_palavras_reservadas_do_nucleo_e_da_extensao():
    assert pares("int print if else while") == [
        (TipoToken.KW_INT, "int"),
        (TipoToken.KW_PRINT, "print"),
        (TipoToken.KW_IF, "if"),
        (TipoToken.KW_ELSE, "else"),
        (TipoToken.KW_WHILE, "while"),
        (TipoToken.EOF, ""),
    ]


def test_reservada_so_e_consultada_apos_o_maior_ident():
    assert pares("int intx ifx while") == [
        (TipoToken.KW_INT, "int"),
        (TipoToken.IDENT, "intx"),
        (TipoToken.IDENT, "ifx"),
        (TipoToken.KW_WHILE, "while"),
        (TipoToken.EOF, ""),
    ]


def test_identificador_com_digito_no_fim_nao_vira_reservada():
    assert pares("while1 != while") == [
        (TipoToken.IDENT, "while1"),
        (TipoToken.BANG_EQUAL, "!="),
        (TipoToken.KW_WHILE, "while"),
        (TipoToken.EOF, ""),
    ]


def test_identificador_aceita_underscore_e_maiusculas():
    assert pares("_x Total_2 __ INT") == [
        (TipoToken.IDENT, "_x"),
        (TipoToken.IDENT, "Total_2"),
        (TipoToken.IDENT, "__"),
        (TipoToken.IDENT, "INT"),
        (TipoToken.EOF, ""),
    ]


def test_reservadas_sao_case_sensitive():
    assert pares("If WHILE Print") == [
        (TipoToken.IDENT, "If"),
        (TipoToken.IDENT, "WHILE"),
        (TipoToken.IDENT, "Print"),
        (TipoToken.EOF, ""),
    ]


def test_inteiro_aceita_zeros_a_esquerda():
    assert pares("007 0 42") == [
        (TipoToken.INT_LITERAL, "007"),
        (TipoToken.INT_LITERAL, "0"),
        (TipoToken.INT_LITERAL, "42"),
        (TipoToken.EOF, ""),
    ]


def test_sinais_formam_tokens_separados_do_literal():
    assert pares("007 -10 +7") == [
        (TipoToken.INT_LITERAL, "007"),
        (TipoToken.MINUS, "-"),
        (TipoToken.INT_LITERAL, "10"),
        (TipoToken.PLUS, "+"),
        (TipoToken.INT_LITERAL, "7"),
        (TipoToken.EOF, ""),
    ]


def test_numero_seguido_de_letra_produz_dois_tokens_validos():
    assert pares("2total total-2") == [
        (TipoToken.INT_LITERAL, "2"),
        (TipoToken.IDENT, "total"),
        (TipoToken.IDENT, "total"),
        (TipoToken.MINUS, "-"),
        (TipoToken.INT_LITERAL, "2"),
        (TipoToken.EOF, ""),
    ]


def test_numero_colado_em_reservada():
    assert pares("2if <= 03") == [
        (TipoToken.INT_LITERAL, "2"),
        (TipoToken.KW_IF, "if"),
        (TipoToken.LESS_EQUAL, "<="),
        (TipoToken.INT_LITERAL, "03"),
        (TipoToken.EOF, ""),
    ]


def test_ident_colado_em_operadores():
    assert pares("intx===007;") == [
        (TipoToken.IDENT, "intx"),
        (TipoToken.EQUAL_EQUAL, "=="),
        (TipoToken.ASSIGN, "="),
        (TipoToken.INT_LITERAL, "007"),
        (TipoToken.SEMICOLON, ";"),
        (TipoToken.EOF, ""),
    ]


def test_divisao_entre_identificadores():
    assert pares("a/b") == [
        (TipoToken.IDENT, "a"),
        (TipoToken.SLASH, "/"),
        (TipoToken.IDENT, "b"),
        (TipoToken.EOF, ""),
    ]


def test_posicao_inicial_do_identificador_e_do_numero():
    tokens, _ = AnalisadorLexico("  total2 99").analisar_codigo()
    assert (tokens[0].linha, tokens[0].coluna) == (1, 3)
    assert (tokens[1].linha, tokens[1].coluna) == (1, 10)
