from minilang.analisador_lexico import AnalisadorLexico
from minilang.tokens import TipoToken


def test_estado_inicial():
    lexer = AnalisadorLexico("abc")
    assert lexer.fonte == "abc"
    assert lexer.inicio == 0
    assert lexer.atual == 0
    assert lexer.linha == 1
    assert lexer.coluna == 1
    assert lexer.linha_inicio == 1
    assert lexer.coluna_inicio == 1
    assert lexer.tokens == []
    assert lexer.erros == []


def test_crlf_conta_como_uma_unica_quebra_de_linha():
    tokens, _ = AnalisadorLexico("a\r\n\r\nb\r\n").analisar_codigo()
    assert [(t.lexema, t.linha, t.coluna) for t in tokens] == [
        ("a", 1, 1),
        ("b", 3, 1),
        ("", 4, 1),
    ]


def test_advance_devolve_o_simbolo_e_anda_a_coluna():
    lexer = AnalisadorLexico("ab")
    assert lexer.avancar_proximo_caractere() == "a"
    assert lexer.atual == 1
    assert lexer.linha == 1
    assert lexer.coluna == 2
    assert lexer.avancar_proximo_caractere() == "b"
    assert lexer.coluna == 3


def test_advance_trata_tab_como_uma_coluna():
    lexer = AnalisadorLexico("\tx")
    lexer.avancar_proximo_caractere()
    assert lexer.linha == 1
    assert lexer.coluna == 2


def test_advance_em_nl_troca_de_linha_e_zera_a_coluna():
    lexer = AnalisadorLexico("a\nb")
    lexer.avancar_proximo_caractere()
    assert (lexer.linha, lexer.coluna) == (1, 2)
    lexer.avancar_proximo_caractere()
    assert (lexer.linha, lexer.coluna) == (2, 1)
    lexer.avancar_proximo_caractere()
    assert (lexer.linha, lexer.coluna) == (2, 2)


def test_advance_em_cr_isolado_tambem_troca_de_linha():
    lexer = AnalisadorLexico("a\rb")
    lexer.avancar_proximo_caractere()
    lexer.avancar_proximo_caractere()
    assert (lexer.linha, lexer.coluna) == (2, 1)


def test_peek_nao_consome():
    lexer = AnalisadorLexico("ab")
    assert lexer.analisar_proximo_caractere() == "a"
    assert lexer.analisar_proximo_caractere() == "a"
    assert lexer.atual == 0


def test_peek_no_fim_devolve_string_vazia():
    lexer = AnalisadorLexico("a")
    lexer.avancar_proximo_caractere()
    assert lexer.analisar_proximo_caractere() == ""


def test_add_token_usa_o_recorte_e_a_posicao_inicial():
    lexer = AnalisadorLexico("total")
    lexer.linha_inicio = 4
    lexer.coluna_inicio = 9
    lexer.avancar_proximo_caractere()
    lexer.avancar_proximo_caractere()
    lexer.adicionar_token(TipoToken.IDENT)
    token = lexer.tokens[0]
    assert token.tipo is TipoToken.IDENT
    assert token.lexema == "to"
    assert token.linha == 4
    assert token.coluna == 9
