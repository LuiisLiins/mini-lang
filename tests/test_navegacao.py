from analisador_lexico.analisador_lexico import AnalisadorLexico
from analisador_lexico.tokens import TipoToken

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
    tokens, _ = AnalisadorLexico("a\r\n\r\nb\r\n").analisar()
    assert [(t.lexema, t.linha, t.coluna) for t in tokens] == [
        ("a", 1, 1),
        ("b", 3, 1),
        ("", 4, 1),
    ]

def test_advance_devolve_o_simbolo_e_anda_a_coluna():
    lexer = AnalisadorLexico("ab")
    assert lexer.avancar() == "a"
    assert lexer.atual == 1
    assert lexer.linha == 1
    assert lexer.coluna == 2
    assert lexer.avancar() == "b"
    assert lexer.coluna == 3

def test_advance_trata_tab_como_uma_coluna():
    lexer = AnalisadorLexico("\tx")
    lexer.avancar()
    assert lexer.linha == 1
    assert lexer.coluna == 2

def test_advance_em_nl_troca_de_linha_e_zera_a_coluna():
    lexer = AnalisadorLexico("a\nb")
    lexer.avancar()
    assert (lexer.linha, lexer.coluna) == (1, 2)
    lexer.avancar()
    assert (lexer.linha, lexer.coluna) == (2, 1)
    lexer.avancar()
    assert (lexer.linha, lexer.coluna) == (2, 2)

def test_advance_em_cr_isolado_tambem_troca_de_linha():
    lexer = AnalisadorLexico("a\rb")
    lexer.avancar()
    lexer.avancar()
    assert (lexer.linha, lexer.coluna) == (2, 1)

def test_peek_nao_consome():
    lexer = AnalisadorLexico("ab")
    assert lexer.olharProximo() == "a"
    assert lexer.olharProximo() == "a"
    assert lexer.atual == 0

def test_peek_no_fim_devolve_string_vazia():
    lexer = AnalisadorLexico("a")
    lexer.avancar()
    assert lexer.olharProximo() == ""

def test_add_token_usa_o_recorte_e_a_posicao_inicial():
    lexer = AnalisadorLexico("total")
    lexer.linha_inicio = 4
    lexer.coluna_inicio = 9
    lexer.avancar()
    lexer.avancar()
    lexer.adicionarToken(TipoToken.IDENT)
    token = lexer.tokens[0]
    assert token.tipo is TipoToken.IDENT
    assert token.lexema == "to"
    assert token.linha == 4
    assert token.coluna == 9
