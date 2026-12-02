# Compilador para bytecode e máquina virtual da MiniLang - Trabalho Final

O compilador lê um programa MiniLang, faz as análises léxica, sintática e semântica, gera a representação intermediária (RI) e traduz a RI para bytecode em JSON. A máquina virtual de pilha lê esse arquivo e executa as instruções sem precisar do código-fonte nem da AST.

## 1. Integrantes e contribuições

| Integrante | RA | Contribuição |
| :--- | :--- | :--- |
| Luis Felipi Ildefonco Lins | 1996781 | Análise semântica e tabela de símbolos |
| Hugo Loiola de Oliveira | 2013653 | Gerador de RI e gerador de bytecode |
| Wallaf Felipe Lyra de Oliveira | 2003058 | Máquina virtual e leitor do bytecode |
| Felipe Sizilio Pelissari de Oliveira | 1990260 | Testes, programas de exemplo e README |
| Bruno Henrique Albertoni Silva | 1988433 | Analisador léxico e analisador sintático |

## 2. Ambiente e dependências

- Python 3.13 (testado com 3.13.4). Precisa de 3.10 ou mais novo por causa da sintaxe `X | None`.
- pytest, só para rodar os testes: `pip install pytest`.
- Nenhuma outra biblioteca. O projeto não usa caminhos absolutos; rode os comandos a partir da pasta do projeto.

## 3. Como usar

Compilar e salvar o bytecode, sem iniciar a VM:

```powershell
python compilador.py codigo_fonte/programa.min -o codigo_fonte/programa.bc
```

Executar um bytecode já salvo, sem o compilador nem o fonte:

```powershell
python vm.py codigo_fonte/programa.bc
```

Compilar e executar de uma vez, mostrando todas as etapas (código-fonte, tokens, AST, tabelas de símbolos, AST anotada, diagnósticos, RI, temporários, mapa de memória, bytecode e saída do programa):

```powershell
python main.py codigo_fonte/programa.min
```

Códigos de saída: 0 quando dá tudo certo, 1 para erro de compilação ou de execução, 2 para uso errado ou arquivo que não dá para ler. Os diagnósticos vão para a saída de erro, separados da saída do programa.

Qualquer erro de compilação bloqueia a geração do bytecode e a execução. O `compilador.py` não grava nada nesse caso, então um `.bc` antigo continua igual, e o `main.py` só executa o bytecode da compilação atual.

## 4. Testes

```powershell
python -m pytest
```

São 228 testes. Eles cobrem cada etapa (léxico, sintático, semântico, RI, bytecode e VM), a integração entre os três comandos, todos os casos públicos da seção G do enunciado (válidos, inválidos e falhas de execução) e os programas da pasta `codigo_fonte`.

## 5. Organização do projeto

Cada etapa do diagrama do trabalho tem sua pasta. Dentro dela ficam o código da etapa, as estruturas que ela usa e as funções que imprimem o resultado dela.

| Pasta ou arquivo | Conteúdo |
| :--- | :--- |
| `analisador_lexico/` | `analisador_lexico.py` (varredura manual), `alfabeto.py`, `tokens.py` (28 tipos de token e palavras reservadas) e a impressão dos tokens. |
| `analisador_sintatico/` | `analisador_sintatico.py` (descida recursiva), `tokens_ast.py` (nós da AST) e a impressão da AST. |
| `analisador_semantico/` | `analisador_semantico.py` (tabela de símbolos, escopos, vínculos e tipos) e a impressão das tabelas, da AST anotada e dos diagnósticos. |
| `gerador_ri/` | `gerador_ri.py`, `tokens_ri.py` (registros da RI) e a impressão da RI. |
| `gerador_bytecode/` | `gerador_bytecode.py` (duas passagens para resolver os saltos), `tokens_bytecode.py` e a impressão do bytecode e do mapa de memória. |
| `maquina_virtual/` | `leitor_bytecode.py` (lê e valida o JSON), `maquina_virtual.py` (pc, pilha e memória tipada) e a impressão da saída. |
| `compilador.py`, `vm.py`, `main.py` | Os três comandos da seção 2.2 do enunciado. |
| `codigo_fonte/` | Programas de exemplo válidos e inválidos, e o bytecode gerado de `programa.min`. |
| `evidencias/` | Saída completa do `main.py` para `programa.min` e `laco_booleano.min`: tokens, AST, símbolos, tipos, RI, bytecode e saída da VM da mesma compilação. |
| `tests/` | Suíte automatizada. |

## 6. Formato do bytecode

O artefato é um JSON com quatro campos:

```json
{
  "versao": "minilang-bytecode/1",
  "instrucoes": [{"op": "PUSH_INT", "arg": 3}, {"op": "MUL"}, {"op": "HALT"}],
  "tipos_memoria": ["int", "int", "int"],
  "mapa_origem": {"0": [2, 11]}
}
```

- `versao`: identifica o formato. A VM recusa um arquivo com outra versão.
- `instrucoes`: lista de objetos com `op` e, quando a instrução tem argumento, `arg`. Os saltos (`JMP`, `JMP_FALSE`) já vêm com o índice absoluto da instrução de destino.
- `tipos_memoria`: uma posição para cada símbolo e cada temporário, com o tipo dela (`int` ou `bool`).
- `mapa_origem`: índice da instrução para `[linha, coluna]` do fonte. A VM usa isso para mostrar a posição nos erros de execução, como a divisão por zero.

Instruções: `PUSH_INT`, `PUSH_BOOL`, `LOAD`, `STORE`, `ADD`, `SUB`, `MUL`, `DIV`, `LT`, `LE`, `GT`, `GE`, `EQ`, `NE`, `AND`, `OR`, `JMP`, `JMP_FALSE`, `PRINT` e `HALT`, com o comportamento da seção F.

## 7. Código reaproveitado

O analisador léxico e o analisador sintático vieram das atividades anteriores (Trabalho 01 e Trabalho 02) e foram estendidos com `bool`, `true`/`false`, `AND`/`OR`, operadores relacionais, blocos, `if/else` e `while`. A análise semântica veio da atividade de semântica. A RI, o gerador de bytecode e a máquina virtual foram feitos neste trabalho.

## 8. Limitações

- Fica de fora o que o enunciado deixa fora do escopo: funções, vetores, strings, entrada de dados, `for`, `break`, `continue`, operadores unários e otimizações.
- O parser para no primeiro erro sintático.
- Overflow de inteiros não é tratado. Os inteiros do Python não têm limite, então valores fora de 32 bits não dão erro.
- A VM tem um limite de 1.000.000 de passos para não travar em laço infinito.

## 9. Retrospectiva

### Decisões

- Uma pasta para cada etapa do diagrama do trabalho, para dar para avaliar cada parte separada.
- O bytecode é um JSON, porque o Python já lê e escreve JSON e o arquivo fica fácil de conferir na mão.
- A análise semântica guarda vínculos e tipos em dicionários indexados pelo `id()` de cada nó, em vez de mudar os nós da AST.
- O gerador de bytecode faz duas passagens: na primeira gera as instruções e anota o índice de cada rótulo, na segunda troca os rótulos pelos índices.
- Cada símbolo e cada temporário tem sua própria posição de memória, o que resolve o sombreamento sem trabalho extra.
- A divisão trunca em direção a zero sem usar float: divide os valores absolutos e coloca o sinal depois.
- Comparação e igualdade aceitam só um operador por nível, então `1 < 2 < 3` é erro sintático, como pede a gramática.

### Dificuldades

- As maiores dificuldades foram transformar a lógica das aulas em código funcional, para adequar cada regra aprendida em sala dentro de um código automatizado. Também foi novidade mexermos com pytest, pois poucos do grupo tinham experiência com ele.

### Possíveis melhorias

- Continuar a análise sintática depois do primeiro erro para mostrar mais diagnósticos de uma vez.
- Simular inteiros de 32 bits e acusar overflow.
- Algumas otimizações simples na RI, como não criar temporário para uma cópia direta.
