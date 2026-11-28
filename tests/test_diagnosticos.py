from minilang.analisador_lexico import AnalisadorLexico
from minilang.tokens import TipoToken


def erro(simbolo, linha, coluna):
    return (
        f"{linha}:{coluna} erro léxico: símbolo inválido {simbolo!r}: "
        "não pertence ao alfabeto da MiniLang"
    )


def test_simbolo_invalido_nao_interrompe_a_varredura():
    tokens, diagnosticos = AnalisadorLexico("@x").analisar_codigo()
    assert diagnosticos == [erro("@", 1, 1)]
    assert [(token.tipo, token.linha, token.coluna) for token in tokens] == [
        (TipoToken.IDENT, 1, 2),
        (TipoToken.EOF, 1, 3),
    ]


def test_bang_isolado_e_invalido():
    tokens, diagnosticos = AnalisadorLexico("!= ! <==").analisar_codigo()
    assert [token.tipo for token in tokens] == [
        TipoToken.BANG_EQUAL,
        TipoToken.LESS_EQUAL,
        TipoToken.ASSIGN,
        TipoToken.EOF,
    ]
    assert diagnosticos == [erro("!", 1, 4)]


def test_dois_diagnosticos_seguidos_de_token_valido():
    tokens, diagnosticos = AnalisadorLexico("! @ !=").analisar_codigo()
    assert diagnosticos == [erro("!", 1, 1), erro("@", 1, 3)]
    assert tokens[0].tipo is TipoToken.BANG_EQUAL
    assert (tokens[0].linha, tokens[0].coluna) == (1, 5)
    assert (tokens[-1].linha, tokens[-1].coluna) == (1, 7)


def test_acento_nao_pertence_ao_identificador():
    tokens, diagnosticos = AnalisadorLexico("vãlor").analisar_codigo()
    assert [(token.tipo, token.lexema, token.coluna) for token in tokens] == [
        (TipoToken.IDENT, "v", 1),
        (TipoToken.IDENT, "lor", 3),
        (TipoToken.EOF, "", 6),
    ]
    assert diagnosticos == [erro("ã", 1, 2)]


def test_mensagem_do_diagnostico_cita_o_simbolo():
    _, diagnosticos = AnalisadorLexico("#").analisar_codigo()
    assert "#" in diagnosticos[0]


def test_diagnosticos_em_linhas_diferentes():
    _, diagnosticos = AnalisadorLexico("a @\n  #b").analisar_codigo()
    assert diagnosticos == [erro("@", 1, 3), erro("#", 2, 3)]


def test_varredura_termina_mesmo_so_com_simbolos_invalidos():
    tokens, diagnosticos = AnalisadorLexico("@#$%&").analisar_codigo()
    assert [token.tipo for token in tokens] == [TipoToken.EOF]
    assert len(diagnosticos) == 5
