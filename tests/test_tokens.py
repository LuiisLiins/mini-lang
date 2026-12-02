from analisador_lexico.tokens import PALAVRAS_RESERVADAS, Token, TipoToken

def test_existem_28_tipos_de_token():
    assert len(TipoToken) == 28

def test_tipos_obrigatorios_do_enunciado():
    esperados = [
        "KW_INT", "KW_BOOL", "KW_PRINT", "KW_IF", "KW_ELSE", "KW_WHILE",
        "BOOL_LITERAL", "AND", "OR",
        "IDENT", "INT_LITERAL", "ASSIGN",
        "PLUS", "MINUS", "STAR", "SLASH",
        "EQUAL_EQUAL", "BANG_EQUAL", "LESS", "LESS_EQUAL", "GREATER", "GREATER_EQUAL",
        "LPAREN", "RPAREN", "SEMICOLON", "LBRACE", "RBRACE",
        "EOF",
    ]
    for nome in esperados:
        assert hasattr(TipoToken, nome), f"TipoToken.{nome} não existe"

def test_tabela_de_palavras_reservadas():
    assert PALAVRAS_RESERVADAS == {
        "int": TipoToken.KW_INT,
        "bool": TipoToken.KW_BOOL,
        "print": TipoToken.KW_PRINT,
        "if": TipoToken.KW_IF,
        "else": TipoToken.KW_ELSE,
        "while": TipoToken.KW_WHILE,
        "true": TipoToken.BOOL_LITERAL,
        "false": TipoToken.BOOL_LITERAL,
        "AND": TipoToken.AND,
        "OR": TipoToken.OR,
    }

def test_token_guarda_tipo_lexema_linha_e_coluna():
    token = Token(TipoToken.IDENT, "total2", 3, 7)
    assert token.tipo is TipoToken.IDENT
    assert token.lexema == "total2"
    assert token.linha == 3
    assert token.coluna == 7
