from minilang.analisador_lexico import AnalisadorLexico
from minilang.tokens import TipoToken


def tipos(fonte):
    tokens, _ = AnalisadorLexico(fonte).analisar_codigo()
    return [token.tipo for token in tokens]


def test_comentario_vazio_e_valido():
    tokens, diagnosticos = AnalisadorLexico("//").analisar_codigo()
    assert [token.tipo for token in tokens] == [TipoToken.EOF]
    assert diagnosticos == []


def test_terceira_barra_pertence_ao_comentario():
    tokens, diagnosticos = AnalisadorLexico("///x").analisar_codigo()
    assert [token.tipo for token in tokens] == [TipoToken.EOF]
    assert diagnosticos == []


def test_comentario_termina_na_quebra_de_linha():
    assert tipos("// nada aqui\nx") == [TipoToken.IDENT, TipoToken.EOF]


def test_simbolos_invalidos_dentro_do_comentario_nao_geram_diagnostico():
    _, diagnosticos = AnalisadorLexico("// @ ! ç á 123 ###\n").analisar_codigo()
    assert diagnosticos == []


def test_barra_isolada_continua_sendo_divisao():
    assert tipos("1/2") == [
        TipoToken.INT_LITERAL,
        TipoToken.SLASH,
        TipoToken.INT_LITERAL,
        TipoToken.EOF,
    ]


def test_comentario_no_fim_da_linha_de_codigo():
    assert tipos("x = 1; // atribui\ny") == [
        TipoToken.IDENT,
        TipoToken.ASSIGN,
        TipoToken.INT_LITERAL,
        TipoToken.SEMICOLON,
        TipoToken.IDENT,
        TipoToken.EOF,
    ]


def test_comentario_nao_consome_a_quebra_de_linha_mas_a_posicao_avanca():
    tokens, _ = AnalisadorLexico("a//x\n  >==b").analisar_codigo()
    assert (tokens[0].linha, tokens[0].coluna) == (1, 1)
    assert tokens[1].tipo is TipoToken.GREATER_EQUAL
    assert (tokens[1].linha, tokens[1].coluna) == (2, 3)


def test_comentario_em_cr_isolado():
    tokens, _ = AnalisadorLexico("//abc\rx").analisar_codigo()
    assert tokens[0].tipo is TipoToken.IDENT
    assert (tokens[0].linha, tokens[0].coluna) == (2, 1)
