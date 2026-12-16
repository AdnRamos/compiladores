# Compiladores

Este documento reúne a documentação da gramática da linguagem (Parte 1) e a dos
analisadores léxico e sintático (Parte 2).

- [Parte 1 — Gramática](#parte-1--gramática-ll1--projeto-de-compiladores-ufape)
- [Parte 2 — Analisadores Léxico e Sintático](#parte-2--analisadores-léxico-e-sintático)

---

## Parte 1 — Gramática LL(1) – Projeto de Compiladores (UFAPE)

Gramática (BNF) da linguagem do projeto. Ela é **LL(1)** (sem recursão à esquerda,
fatorada à esquerda e com 1 símbolo de look-ahead) e cobre os **11 aspectos** pedidos na
atividade (ver [seção 6](#6-como-cada-requisito-da-atividade-é-atendido)).

A gramática completa e comentada está em `gramatica.bnf`. As técnicas usadas seguem o
livro-texto da disciplina (Aho, Sethi e Ullman, *Compiladores: Princípios, Técnicas e
Ferramentas*). As páginas citadas são as do livro, não as do PDF.

### Sumário

1. [Base teórica](#1-base-teórica)
2. [Legenda da notação](#2-legenda-da-notação)
3. [Exemplo de programa](#3-exemplo-de-programa)
4. [A gramática, produção por produção](#4-a-gramática-produção-por-produção)
5. [Por que a gramática é LL(1)](#5-por-que-a-gramática-é-ll1)
6. [Como cada requisito da atividade é atendido](#6-como-cada-requisito-da-atividade-é-atendido)

---

### 1. Base teórica

| Conceito usado na gramática | Onde está no livro |
|---|---|
| Notação das produções (`→`, `\|`, `ε`, terminais e não-terminais) | Seção 2.2, p. 13 |
| Identificadores e números tratados como *tokens* (`ID`, `NUM`) | Seção 4.3, p. 77; Exemplo 4.11, p. 80 |
| Ambiguidade do `if-then-else` ("else vazio") | Seção 4.3, p. 78-79; Exemplo 4.19, p. 85 |
| Eliminação da recursão à esquerda | Seção 4.3, p. 79; Exemplo 4.8; Algoritmo 4.1 |
| Fatoração à esquerda | Seção 4.3, p. 80; Algoritmo 4.2; Exemplo 4.10 |
| Análise descendente recursiva e analisador preditivo | Seção 4.4, p. 81-82 |
| Conjuntos PRIMEIRO e SEGUINTE (FIRST e FOLLOW) | Seção 4.4, p. 83-84; Exemplo 4.17 |
| Tabela sintática preditiva e definição de gramática LL(1) | Seção 4.4, p. 85; Algoritmo 4.4 |

---

### 2. Legenda da notação

| Símbolo | Significado | No livro |
|---|---|---|
| `<nome>` | Não-terminal | nome em itálico |
| `"texto"` | Terminal (*token*): palavra reservada ou símbolo | negrito |
| `ID` | *Token* identificador (nome de variável, função, procedimento ou programa) | **id** |
| `NUM` | *Token* número inteiro | **num** |
| `::=` | "pode ter a forma" | `→` |
| `\|` | Alternativa ("ou") | `\|` |
| `ε` | Cadeia vazia | `ε` |

Partes opcionais e listas são escritas com `ε` e com recursão **à direita**, no mesmo
formato que o livro usa para eliminar a recursão à esquerda (`A' → αA' | ε`):

```
<lista_identificadores> ::= ID <mais_identificadores>
<mais_identificadores>  ::= "," ID <mais_identificadores> | ε
```

Isso gera `x`, `x, y`, `x, y, z`...

---

### 3. Exemplo de programa

```
program exemplo;
var x: integer;
    ok: boolean;

function dobro(n: integer): integer;
begin
  return n * 2;
end;

begin
  x := dobro(5);
  while x > 0 do
  begin
    if x == 3 then
    begin
      break;
    end
    print(x);
    x := x - 1;
  end
end.
```

---

### 4. A gramática, produção por produção

#### 4.1 Estrutura do programa

```
<programa> ::= "program" ID ";" <bloco> "."
<bloco>    ::= <secao_variaveis> <secao_subrotinas> <comando_composto>
```

Um programa tem nome, depois um bloco, e termina com ponto. O bloco tem, **nesta
ordem**: variáveis (opcional), sub-rotinas (opcional) e o corpo principal
(`begin ... end`). `<programa>` é o símbolo de partida.

#### 4.2 Declaração de variáveis — requisito 1

```
<secao_variaveis> ::= "var" <declaracao_variaveis> ";" <mais_declaracoes>
                    | ε
<mais_declaracoes> ::= <declaracao_variaveis> ";" <mais_declaracoes>
                     | ε
<declaracao_variaveis>  ::= <lista_identificadores> ":" <tipo>
<lista_identificadores> ::= ID <mais_identificadores>
<mais_identificadores>  ::= "," ID <mais_identificadores>
                          | ε
<tipo> ::= "integer" | "boolean"
```

Exemplo: `var x, y: integer; achou: boolean;`

- Se o próximo *token* é `var`, há variáveis; senão (ε), a seção não existe.
- `<mais_declaracoes>` continua enquanto aparecer um `ID` e para quando aparecer
  `procedure`, `function` ou `begin`.

#### 4.3 Procedimentos e funções — requisito 2

```
<secao_subrotinas> ::= <declaracao_subrotina> <secao_subrotinas> | ε
<declaracao_subrotina> ::= <declaracao_procedimento> | <declaracao_funcao>

<declaracao_procedimento> ::= "procedure" ID <parametros_formais> ";" <corpo_subrotina> ";"
<declaracao_funcao>       ::= "function" ID <parametros_formais> ":" <tipo> ";" <corpo_subrotina> ";"

<corpo_subrotina>    ::= <secao_variaveis> <comando_composto>
<parametros_formais> ::= "(" <lista_parametros> ")"
<lista_parametros>   ::= <parametro> <mais_parametros> | ε
<mais_parametros>    ::= "," <parametro> <mais_parametros> | ε
<parametro>          ::= ID ":" <tipo>
```

Exemplos:

```
procedure linha();                                { sem parâmetros }
procedure mostrar(v: integer);                    { com parâmetro }
function dez(): integer;                          { função sem parâmetros }
function maior(a: integer, b: integer): boolean;  { função com parâmetros }
```

- **Procedimento** não retorna valor; **função** declara o tipo de retorno após `:`.
- Os parênteses são **sempre obrigatórios**, mesmo vazios: assim a declaração tem a
  mesma forma da chamada (ver 4.5).
- Sub-rotinas podem ter variáveis locais, mas não sub-rotinas aninhadas
  (`<corpo_subrotina>` não contém `<secao_subrotinas>`).
- Conferir se o número de argumentos de uma chamada bate com o de parâmetros não é
  papel da gramática: o livro mostra que isso nem pode ser expresso por uma gramática
  livre de contexto e fica para a análise semântica (Exemplo 4.12, p. 80).

#### 4.4 Comandos

```
<comando_composto> ::= "begin" <lista_comandos> "end"
<lista_comandos>   ::= <comando> <lista_comandos> | ε

<comando> ::= <comando_identificador> ";"
            | <comando_condicional>
            | <comando_enquanto>
            | <comando_retorno> ";"
            | <comando_desvio> ";"
            | <comando_escrita> ";"
            | <comando_composto>
```

**Regra do ponto e vírgula:** comandos simples (atribuição, chamada, `return`,
`break`, `continue`, `print`) **terminam** com `;`. Comandos estruturados (`if`,
`while`, `begin...end`) terminam com `end` e **não** levam `;`.

Como no exemplo do livro (p. 81-82), em que as palavras-chave `if`, `while` e `begin`
indicam qual alternativa de *cmd* usar, cada alternativa de `<comando>` começa com um
*token* diferente:

| Próximo *token* | Comando escolhido |
|---|---|
| `ID` | atribuição ou chamada de procedimento |
| `if` | condicional |
| `while` | laço |
| `return` | retorno |
| `break` / `continue` | desvio incondicional |
| `print` | impressão |
| `begin` | bloco composto |
| `end` | acabou a lista de comandos (ε em `<lista_comandos>`) |

#### 4.5 Atribuição e chamada de procedimento — requisitos 3 e 4

```
<comando_identificador>       ::= ID <resto_comando_identificador>
<resto_comando_identificador> ::= ":=" <expressao>
                                | <argumentos>
<argumentos>       ::= "(" <lista_argumentos> ")"
<lista_argumentos> ::= <expressao> <mais_argumentos> | ε
<mais_argumentos>  ::= "," <expressao> <mais_argumentos> | ε
```

Exemplos: `x := y + 1;` `mostrar(x);` `linha();`

Atribuição e chamada **começam com o mesmo *token* (`ID`)**. Escrevendo do jeito
"natural", a gramática não seria LL(1):

```
<comando> ::= ID ":=" <expressao>      { as duas começam com ID: }
            | ID "(" ... ")"           { com 1 token não dá para escolher }
```

Solução: **fatoração à esquerda** (Algoritmo 4.2, p. 80). O prefixo comum `ID` sai em
evidência e a decisão é adiada para o *token* seguinte (`:=` ou `(`).

#### 4.6 Condicional (if / else) — requisito 5

```
<comando_condicional> ::= "if" <expressao> "then" <comando_composto> <parte_senao>
<parte_senao> ::= "else" <bloco_senao> | ε
<bloco_senao> ::= <comando_composto> | <comando_condicional>
```

Exemplos:

```
if x > 0 then begin print(x); end

if x == 0 then begin ... end
else begin ... end

if x < 0 then begin ... end
else if x == 0 then begin ... end      { "else if" é permitido }
else begin ... end
```

**Por que o corpo exige `begin ... end`?** O livro mostra (p. 78) que a gramática
`cmd → if expr then cmd | if expr then cmd else cmd | outro` é **ambígua**: a sentença
`if E1 then if E2 then S1 else S2` tem duas árvores gramaticais (Fig. 4.6), porque não
se sabe a qual `then` o `else` pertence. Mesmo depois de fatorada
(`S → iEtSS' | a`, `S' → eS | ε`), ela continua sem ser LL(1): a tabela tem duas
produções na entrada `M[S', e]` (Exemplo 4.19, p. 85).

Exigindo `begin ... end` no corpo, o `else` só pode aparecer logo depois de um `end`
que fecha o `then`, então pertence sem ambiguidade a esse `if`. Formalmente, `else`
não está em SEGUINTE(`<parte_senao>`) (ver tabela da seção 5.4).

#### 4.7 Laço while — requisito 6

```
<comando_enquanto> ::= "while" <expressao> "do" <comando_composto>
```

Exemplo: `while i < 10 do begin i := i + 1; end`

#### 4.8 Retorno, break e continue — requisitos 7 e 8

```
<comando_retorno> ::= "return" <expressao>
<comando_desvio>  ::= "break" | "continue"
```

- `return <expressao>;` devolve o valor de uma função.
- `break;` sai do laço; `continue;` vai para a próxima iteração.
- A gramática só verifica a **forma**. Regras como "`break` só dentro de `while`" ou
  "`return` só dentro de função" ficam para a análise semântica.

#### 4.9 Impressão — requisito 9

```
<comando_escrita> ::= "print" "(" <expressao> ")"
```

Como `<expressao>` inclui constantes e variáveis, valem `print(10);`, `print(true);`,
`print(x);` e até `print(x + 1);`.

#### 4.10 Expressões — requisitos 10 e 11

```
<expressao>           ::= <expressao_simples> <resto_expressao>
<resto_expressao>     ::= <operador_relacional> <expressao_simples> | ε
<operador_relacional> ::= "==" | "!=" | ">" | ">=" | "<" | "<="

<expressao_simples>       ::= <termo> <resto_expressao_simples>
<resto_expressao_simples> ::= <operador_aditivo> <termo> <resto_expressao_simples> | ε
<operador_aditivo>        ::= "+" | "-"

<termo>                   ::= <fator> <resto_termo>
<resto_termo>             ::= <operador_multiplicativo> <fator> <resto_termo> | ε
<operador_multiplicativo> ::= "*" | "/"

<fator> ::= ID <resto_fator>
          | NUM
          | "true"
          | "false"
          | "(" <expressao> ")"
          | "-" <fator>
<resto_fator> ::= <argumentos> | ε
```

É a mesma estrutura da gramática de expressões do livro, `E → TE'`, `E' → +TE' | ε`,
`T → FT'`, `T' → *FT' | ε`, `F → (E) | id` (Exemplo 4.8, p. 79), com um nível a mais
para os operadores relacionais:

| Livro (4.11) | Nossa gramática |
|---|---|
| `E` | `<expressao_simples>` |
| `E'` | `<resto_expressao_simples>` |
| `T` | `<termo>` |
| `T'` | `<resto_termo>` |
| `F` | `<fator>` |

**Precedência** (quem está mais "embaixo" na gramática é calculado primeiro):

| Nível | Operadores | Produção |
|---|---|---|
| 1 (maior) | parênteses, `-` unário, chamada de função | `<fator>` |
| 2 | `*` `/` | `<termo>` |
| 3 | `+` `-` | `<expressao_simples>` |
| 4 (menor) | `==` `!=` `>` `>=` `<` `<=` | `<expressao>` |

Assim, `a + b * c > 10` é lido como `(a + (b * c)) > 10`.

- O relacional aparece **no máximo uma vez** por expressão: `a < b < c` não é aceito
  (com parênteses é: `(a < b) == ok`).
- Em `<fator>`, `ID` sozinho é variável e `ID(...)` é chamada de função. De novo,
  resolvido por fatoração (`<resto_fator>`).
- `-` aparece como unário em `<fator>` (`-x`) e como binário em `<operador_aditivo>`
  (`a - b`). Não há conflito: o binário só é esperado **depois** de um termo; o
  unário, **no início** de um fator.

#### 4.11 Tokens ID e NUM

O livro explica (Seção 4.3, p. 77) que a estrutura léxica (identificadores, constantes,
palavras-chave) é descrita por expressões regulares, e a gramática trabalha sobre os
*tokens*. Por isso, como no Exemplo 4.11 (p. 80), identificadores e números aparecem na
gramática como os *tokens* `ID` e `NUM`, com a seguinte forma:

```
ID       ::= <letra> { <letra> | <digito> | "_" }
NUM      ::= <digito> { <digito> }
<letra>  ::= a | ... | z | A | ... | Z
<digito> ::= 0 | 1 | ... | 9
```

- Identificadores: `x`, `soma_total`, `a1`. As palavras reservadas (`program var
  integer boolean procedure function begin end if then else while do return break
  continue print true false`) não podem ser usadas como identificador.
- Números: `0`, `42`.
- Comentários ficam entre `{` e `}` e são ignorados.

---

### 5. Por que a gramática é LL(1)

O livro define (p. 85): uma gramática é **LL(1)** quando a sua tabela sintática
preditiva (Algoritmo 4.4) não tem entradas multiplamente definidas. O primeiro "L" é a
leitura da esquerda para a direita, o segundo "L" é a derivação mais à esquerda, e o
"1" é o único símbolo de *lookahead* usado em cada decisão. Gramáticas LL(1) podem ser
analisadas por um analisador **preditivo** de descendência recursiva, sem retrocesso
(p. 81).

O livro também observa que **nenhuma gramática ambígua ou recursiva à esquerda pode
ser LL(1)** (p. 85). Por isso, a construção seguiu três passos: eliminar a recursão à
esquerda (5.1), fatorar à esquerda (5.2), eliminar a ambiguidade do `if` (5.3). Por
fim, as condições LL(1) foram conferidas com PRIMEIRO e SEGUINTE (5.4).

#### 5.1 Sem recursão à esquerda

Uma gramática é recursiva à esquerda se existe `A ⇒ Aα`. Um analisador de descendência
recursiva entra em **laço infinito** nela: para expandir `A`, chama `A` de novo sem
consumir nenhum símbolo da entrada (p. 81).

A forma "natural" das expressões tem esse problema (gramática 4.10 do livro):

```
<expressao_simples> ::= <expressao_simples> "+" <termo> | <termo>     { recursiva à esquerda }
```

Aplicamos a transformação do livro (p. 79): `A → Aα | β` vira `A → βA'` e
`A' → αA' | ε`:

```
<expressao_simples>       ::= <termo> <resto_expressao_simples>
<resto_expressao_simples> ::= "+" <termo> <resto_expressao_simples> | ε
```

O mesmo foi feito em `<termo>`/`<resto_termo>` e em todas as listas
(`mais_identificadores`, `mais_parametros`, `mais_argumentos`, `mais_declaracoes`,
`lista_comandos`). Nenhuma produção da gramática começa, direta ou indiretamente, pelo
próprio não-terminal.

#### 5.2 Fatorada à esquerda

Pelo Algoritmo 4.2 (p. 80), se duas alternativas têm prefixo comum
(`A → αβ1 | αβ2`), elas viram `A → αA'` e `A' → β1 | β2`. Pontos onde isso foi feito:

| Situação | Antes (não LL(1)) | Depois |
|---|---|---|
| Atribuição × chamada de procedimento | `ID ":=" ...` \| `ID "(" ...` | `ID <resto_comando_identificador>` |
| Variável × chamada de função | `ID` \| `ID "(" ...` | `ID <resto_fator>` |
| `if` com e sem `else` | `"if" ...` \| `"if" ... "else" ...` | `"if" ... <parte_senao>` |

#### 5.3 Sem ambiguidade

A única fonte de ambiguidade comum nesse tipo de linguagem é o `if-then-else` (p. 78).
Ela foi eliminada exigindo `begin ... end` no corpo do `if` e do `else` (seção 4.6). As
expressões não são ambíguas porque a precedência está codificada nos níveis
`<expressao>` → `<expressao_simples>` → `<termo>` → `<fator>` (p. 77, Exemplo 4.6).

#### 5.4 Conferência com PRIMEIRO e SEGUINTE

Definições do livro (p. 84):

- **PRIMEIRO(α)**: conjunto dos terminais que começam as cadeias derivadas de α (inclui
  ε se α ⇒ ε).
- **SEGUINTE(A)**: conjunto dos terminais que podem aparecer imediatamente à direita
  de A em alguma forma sentencial (inclui `$`, o fim da entrada, se A pode ser o último
  símbolo).

Condições do livro para LL(1) (p. 85). Para cada par de produções distintas
`A → α | β`:

1. α e β não derivam cadeias começando pelo mesmo terminal;
2. no máximo um dos dois, α ou β, deriva a cadeia vazia;
3. se β ⇒ ε, então α não deriva cadeia começando por um terminal em SEGUINTE(A).

As condições 1 e 2 se verificam direto nas produções. Todas as alternativas de cada
não-terminal começam com terminais diferentes, e nenhum não-terminal tem duas
alternativas que geram ε. A condição 3 é a que exige cálculo: vale para os
não-terminais que têm alternativa ε, pois neles o analisador precisa saber **quando
parar**. A tabela abaixo mostra que, em todos eles, PRIMEIRO da alternativa não vazia
e SEGUINTE do não-terminal não têm nenhum terminal em comum:

| Não-terminal | PRIMEIRO da alternativa não vazia | SEGUINTE (usa ε) |
|---|---|---|
| `<secao_variaveis>` | { `var` } | { `begin`, `function`, `procedure` } |
| `<mais_declaracoes>` | { `ID` } | { `begin`, `function`, `procedure` } |
| `<mais_identificadores>` | { `,` } | { `:` } |
| `<secao_subrotinas>` | { `function`, `procedure` } | { `begin` } |
| `<lista_parametros>` | { `ID` } | { `)` } |
| `<mais_parametros>` | { `,` } | { `)` } |
| `<lista_comandos>` | { `ID`, `begin`, `break`, `continue`, `if`, `print`, `return`, `while` } | { `end` } |
| `<lista_argumentos>` | { `(`, `-`, `ID`, `NUM`, `false`, `true` } | { `)` } |
| `<mais_argumentos>` | { `,` } | { `)` } |
| `<parte_senao>` | { `else` } | { `ID`, `begin`, `break`, `continue`, `end`, `if`, `print`, `return`, `while` } |
| `<resto_expressao>` | { `!=`, `<`, `<=`, `==`, `>`, `>=` } | { `)`, `,`, `;`, `do`, `then` } |
| `<resto_expressao_simples>` | { `+`, `-` } | { `!=`, `)`, `,`, `;`, `<`, `<=`, `==`, `>`, `>=`, `do`, `then` } |
| `<resto_termo>` | { `*`, `/` } | { `!=`, `)`, `+`, `,`, `-`, `;`, `<`, `<=`, `==`, `>`, `>=`, `do`, `then` } |
| `<resto_fator>` | { `(` } | { `!=`, `)`, `*`, `+`, `,`, `-`, `/`, `;`, `<`, `<=`, `==`, `>`, `>=`, `do`, `then` } |

Leitura de uma linha: em `<mais_identificadores>`, se o próximo *token* for `,`, o
analisador usa `"," ID <mais_identificadores>`; se for `:`, usa ε. Como `,` ≠ `:`, a
decisão é única. Na tabela do Algoritmo 4.4, isso significa que a linha de
`<mais_identificadores>` tem, no máximo, uma produção em cada coluna.

Repare na linha de `<parte_senao>`: `else` **não** está em SEGUINTE. É justamente o
contrário do Exemplo 4.19 do livro, em que `e` (else) está em SEGUINTE(S') e causa a
entrada dupla na tabela.

---

### 6. Como cada requisito da atividade é atendido

| # | Requisito | Produções | Exemplo |
|---|---|---|---|
| 1 | Variáveis inteiro e booleano | `<secao_variaveis>`, `<tipo>` | `var x: integer; ok: boolean;` |
| 2 | Procedimentos e funções, sem e com parâmetros | `<declaracao_procedimento>`, `<declaracao_funcao>`, `<parametros_formais>` | `function f(a: integer): integer;` |
| 3 | Atribuição | `<resto_comando_identificador> ::= ":=" <expressao>` | `x := 1;` |
| 4 | Chamada de procedimentos e funções | `<argumentos>` em comando e em `<resto_fator>` | `p(x);` `y := f(2);` |
| 5 | if / else | `<comando_condicional>`, `<parte_senao>` | `if ... then ... else ...` |
| 6 | while | `<comando_enquanto>` | `while x > 0 do ...` |
| 7 | Retorno de valor | `<comando_retorno>` | `return x * 2;` |
| 8 | break e continue | `<comando_desvio>` | `break;` `continue;` |
| 9 | Impressão de constante e variável | `<comando_escrita>` | `print(10);` `print(x);` |
| 10 | `+ - * /` | `<operador_aditivo>`, `<operador_multiplicativo>` | `a + b * c` |
| 11 | `== != > >= < <=` | `<operador_relacional>` | `x >= 0` |

---

### Referência

AHO, Alfred V.; SETHI, Ravi; ULLMAN, Jeffrey D. *Compiladores: Princípios, Técnicas e
Ferramentas*. Rio de Janeiro: LTC. Capítulo 2 (Seção 2.2) e Capítulo 4 (Seções 4.3 e 4.4).

---

## Parte 2 — Analisadores Léxico e Sintático

Implementação, em Python 3 (sem bibliotecas externas), do analisador léxico e do
analisador sintático para a gramática LL(1) da dupla (`../gramatica/gramatica.bnf`).
Cada decisão também está explicada nos comentários do próprio código.

### Sumário

1. [Como executar](#1-como-executar)
2. [Arquivos](#2-arquivos)
3. [Visão geral](#3-visão-geral)
4. [Como construímos o analisador léxico](#4-como-construímos-o-analisador-léxico)
5. [Como construímos o analisador sintático](#5-como-construímos-o-analisador-sintático)
6. [Exemplo passo a passo](#6-exemplo-passo-a-passo)
7. [O que fica para a análise semântica](#7-o-que-fica-para-a-análise-semântica)
8. [Como verificamos](#8-como-verificamos)

---

### 1. Como executar

Dentro da pasta `compilador`:

```bash
python main.py ../exemplos/validos/valido.txt              # analisa o programa
python main.py ../exemplos/validos/valido.txt --tokens     # + lista de tokens
python main.py ../exemplos/validos/valido.txt --arvore     # + árvore de derivação
python main.py ../exemplos/validos/valido.txt --simbolos   # + tabela de símbolos
python ../tests/testes.py                                     # roda todos os testes
```

Saída para um programa correto:

```
../exemplos/validos/valido.txt: programa aceito (léxica e sintaticamente correto)
```

Saída para um programa com erro (o analisador para no primeiro erro):

```
programa.txt: Erro léxico (linha 5, coluna 5): '=' sozinho não existe: use ':=' para atribuição ou '==' para comparação
programa.txt: Erro sintático (linha 5, coluna 17): esperado 'begin', encontrado 'x'
```

---

### 2. Arquivos

| Arquivo | Conteúdo |
|---|---|
| `tokens.py` | Tipos de token, tabela de palavras reservadas e tabela de símbolos |
| `erros.py` | Exceções `ErroLexico` e `ErroSintatico` (com linha e coluna) |
| `lexico.py` | **Analisador léxico**: transforma o texto em tokens |
| `sintatico.py` | **Analisador sintático** descendente recursivo preditivo |
| `main.py` | Programa principal (lê o arquivo e chama os analisadores) |
| `../tests/testes.py` | Testes: um programa aceito para cada requisito, erros léxicos, erros sintáticos e os exemplos de `../exemplos` |

---

### 3. Visão geral

```
código-fonte ──► AnalisadorLexico ──(um token por vez)──► AnalisadorSintatico ──► aceito / erro
                  proximo_token()                          um método por não-terminal
```

- O **léxico** lê caracteres e os agrupa em *tokens*, como `ID(x)`, `:=` e `NUM(10)`.
  Ele descarta espaços e comentários.
- O **sintático** confere se a sequência de tokens segue a gramática.
- O sintático pede um token de cada vez ao léxico (`proximo_token()`), como na Fig. 3.1
  do livro. O token atual é o **lookahead**: o único token que o sintático olha para
  decidir o que fazer.

Essa divisão segue o livro (Seção 4.3, p. 77). A estrutura léxica (identificadores,
números, palavras-chave) é simples e é tratada no léxico. A gramática trabalha só com
tokens, por isso aparecem nela `ID` e `NUM` no lugar dos caracteres.

---

### 4. Como construímos o analisador léxico

#### Passo 1 — Levantar os tokens a partir da gramática (`tokens.py`)

Listamos todos os **terminais** de `gramatica.bnf` e criamos um tipo de token para cada
um (`TipoToken`):

| Grupo | Tokens |
|---|---|
| Com lexema variável | `ID`, `NUM` |
| Palavras reservadas | `program var integer boolean procedure function begin end if then else while do return break continue print true false` |
| Símbolos de 2 caracteres | `:=  ==  !=  >=  <=` |
| Símbolos de 1 caractere | `>  <  +  -  *  /  (  )  ,  ;  :  .` |
| Fim da entrada | `EOF` (o `$` do livro) |

**Decisão:** cada terminal tem o seu próprio tipo, em vez de tipos genéricos como
"OPERADOR". Assim o sintático compara tipos diretamente, do mesmo jeito que estão nas
produções.

Cada token guarda `tipo`, `lexema` (o texto lido), `linha` e `coluna`. A linha e a
coluna servem para as mensagens de erro. Os tokens `ID` e os de palavra reservada
guardam também a `entrada` correspondente na tabela de símbolos (Passo 7).

#### Passo 2 — Definir a forma de cada token

São as definições regulares da seção 6 de `gramatica.bnf`:

```
ID   = letra ( letra | dígito | "_" )*
NUM  = dígito dígito*
```

Palavras reservadas e símbolos têm forma fixa. Espaços em branco (espaço, tabulação,
quebra de linha) e comentários `{ ... }` não são tokens: são descartados.

#### Passo 3 — Decidir o token pelo primeiro caractere

Como num diagrama de transições (livro, Seção 3.4), o primeiro caractere já diz que tipo
de token está começando. É a lógica de `proximo_token()`:

```
               ┌─ letra ──► lê letras, dígitos e "_" ──► consulta a tabela ──► palavra reservada ou ID
               │
pula espaços   ├─ dígito ─► lê dígitos ──► NUM   (erro se vier letra logo depois: "12abc")
e comentários ─┤
               ├─ outro ──► olha 2 caracteres: ":=" "==" "!=" ">=" "<=" ?
               │              sim ──► símbolo de 2 caracteres
               │              não ──► símbolo de 1 caractere?  sim ──► símbolo
               │                                               não ──► ERRO LÉXICO
               │
               └─ fim do texto ──► EOF
```

#### Passo 4 — Regras que resolvem os casos ambíguos

- **Maior lexema possível.** O léxico sempre lê o token mais longo que consegue.
  - `:=` vira um token só, e não `:` seguido de `=`. Por isso os símbolos de 2
    caracteres são testados antes dos de 1.
  - `whilex` é o identificador `whilex`, e não `while` seguido de `x`. Por isso o léxico
    lê o identificador inteiro antes de olhar a tabela.
- **Palavras reservadas pela tabela de símbolos** (livro, Seções 2.7 e 3.4). Palavras
  reservadas e identificadores são lidos pelo mesmo código. No fim, o lexema é
  procurado na tabela de símbolos, que já nasce com as palavras reservadas: se a
  entrada for de uma palavra reservada, o token tem o tipo dela; senão, é `ID`. Isso
  evita um autômato separado para cada palavra-chave.
- **Maiúsculas e minúsculas são diferentes.** `begin` é palavra reservada; `Begin` é
  identificador.
- **Comentários não são aninhados.** O primeiro `}` fecha o comentário, como no Pascal.

#### Passo 5 — Posição e erros

- `_avancar()` consome um caractere e atualiza `linha` e `coluna`. Cada `\n` soma 1 na
  linha e volta a coluna para 1.
- Antes de ler um token, o léxico anota onde ele começa. Essa posição vai para o token.
- **Erros léxicos** (o léxico para e mostra linha e coluna):

| Situação | Exemplo |
|---|---|
| Caractere fora da linguagem | `@`, `#`, `ç` fora de comentário |
| `=` ou `!` sozinhos | `x = 1` (o certo é `:=` ou `==`) |
| Número colado em letra | `12abc` |
| Identificador começando com `_` | `_x` |
| Comentário aberto e não fechado | `{ sem fim` (aponta a linha do `{`) |
| `}` sem `{` | `x := 1; }` |

As letras são conferidas manualmente (`a`-`z`, `A`-`Z`), e não com `isalpha()` do
Python, que aceitaria letras acentuadas.

#### Passo 6 — Ligação com o sintático

O léxico tem dois métodos públicos:

- `proximo_token()` lê e devolve **um** token. É o que o sintático usa: o texto é
  percorrido uma única vez, sob demanda.
- `tokenizar()` devolve a lista inteira de tokens. Só é usado para exibir os tokens
  (`--tokens`).

#### Passo 7 — Tabela de símbolos (`tokens.py`)

A tabela de símbolos guarda o que o compilador sabe sobre cada **nome** do programa
(livro, Seções 2.7 e 3.1). É a classe `TabelaSimbolos`, que o léxico cria e preenche
(`lexico.tabela`).

| Decisão | Motivo |
|---|---|
| As 19 palavras reservadas entram na tabela quando ela é criada | O léxico faz uma única consulta para saber se um lexema é palavra reservada ou identificador |
| Um identificador entra na **primeira** vez em que aparece; nas outras, só se atualiza a entrada | Cada nome tem uma única linha na tabela, mesmo aparecendo várias vezes |
| `NUM` e símbolos (`:=`, `+`...) não entram | Não são nomes |
| Dicionário do Python (tabela de dispersão) | Buscar e inserir em tempo praticamente constante; mantém a ordem de inserção |
| Maiúsculas e minúsculas são lexemas diferentes | A linguagem diferencia: `Begin` é um identificador, `begin` é palavra reservada |

Cada entrada (`EntradaSimbolo`) tem: `indice` (ordem de inserção), `lexema`, `tipo`
(`ID` ou o tipo da palavra reservada), `ocorrencias`, posição da primeira vez
(`primeira_linha`, `primeira_coluna`) e as `linhas` onde aparece. O token devolvido
pelo léxico aponta para a sua entrada (`token.entrada`).

Para ver a tabela de um programa aceito: `python main.py <arquivo> --simbolos`.

```
   #  lexema          categoria      ocorr.  1ª vez  linhas
   6  begin           reservada          12  8:1     8, 14, 20, ...
  20  x               identificador      11  3:5     3, 46, 47, ...
```

**O que a tabela ainda não tem:** tipo do dado (`integer`/`boolean`), categoria
(variável, procedimento, função) e escopo. Essas informações só se descobrem lendo as
declarações, então são preenchidas pela análise semântica (seção 7).

---

### 5. Como construímos o analisador sintático

#### Passo 1 — Partir da gramática LL(1)

O ponto de partida é `gramatica.bnf`, que já está:

- **sem recursão à esquerda.** Senão, um método chamaria a si mesmo sem consumir nada:
  laço infinito (livro, p. 81).
- **fatorada à esquerda.** Senão, duas alternativas começariam com o mesmo token e não
  daria para escolher.
- **sem ambiguidade.**

Por isso basta **1 token de lookahead** e o analisador nunca precisa voltar atrás
(retrocesso).

#### Passo 2 — Calcular PRIMEIRO e SEGUINTE

Os conjuntos da tabela da seção 5.4 da Parte 1 (gramática) viraram constantes no topo
de `sintatico.py` (`PRIMEIRO_COMANDO`, `PRIMEIRO_EXPRESSAO`, `SEGUINTE_LISTA_COMANDOS`,
...). Eles são usados para decidir as alternativas ε (passo 4).

#### Passo 3 — Traduzir cada produção em um método

Regra de tradução usada em **todas** as produções (livro, Seção 2.4 e 4.4):

| Na produção | No código |
|---|---|
| Não-terminal `<x>` | Um método `x()`; usar `<x>` no lado direito = chamar `self.x()` |
| Terminal `"t"` | `self._consumir(T.T)`: confere se o token atual é `t` e pede o próximo ao léxico |
| Alternativas que começam com terminais diferentes | `if`/`elif` olhando o token atual (`self.atual.tipo`) |
| Alternativa ε | `if self._usa_alternativa(PRIMEIRO, SEGUINTE):` (passo 4) |

Exemplo, lado a lado:

```
<comando_enquanto> ::= "while" <expressao> "do" <comando_composto>
```

```python
def comando_enquanto(self):
    self._consumir(T.WHILE)
    self.expressao()
    self._consumir(T.DO)
    self.comando_composto()
```

Exemplo com alternativas diferentes:

```
<tipo> ::= "integer" | "boolean"
```

```python
def tipo(self):
    if self.atual.tipo == T.INTEGER:
        self._consumir(T.INTEGER)
    elif self.atual.tipo == T.BOOLEAN:
        self._consumir(T.BOOLEAN)
    else:
        self._erro({T.INTEGER, T.BOOLEAN})
```

São 43 não-terminais e 43 métodos. A produção de cada um está copiada no comentário do
método, então o código pode ser lido lado a lado com `gramatica.bnf`.

#### Passo 4 — Decidir as alternativas ε com PRIMEIRO e SEGUINTE

Em uma produção `A ::= α | ε`, o método `_usa_alternativa(primeiro, seguinte)` faz o
mesmo que a tabela sintática do Algoritmo 4.4 do livro:

| Token atual | Decisão |
|---|---|
| está em PRIMEIRO(α) | segue α |
| está em SEGUINTE(A) | usa ε (não consome nada) |
| qualquer outro | **erro**, listando PRIMEIRO ∪ SEGUINTE como esperados |

Exemplo:

```
<resto_termo> ::= <operador_multiplicativo> <fator> <resto_termo> | ε
```

```python
def resto_termo(self):
    if self._usa_alternativa(OPERADORES_MULTIPLICATIVOS, SEGUINTE_RESTO_TERMO):
        self.operador_multiplicativo()
        self.fator()
        self.resto_termo()
```

**Decisão:** conferir o SEGUINTE, em vez de simplesmente usar ε sempre que o token não
estiver em PRIMEIRO, faz o erro ser detectado no ponto mais cedo possível e com a lista
exata do que era esperado.

As listas (`<mais_identificadores>`, `<lista_comandos>`, ...) são implementadas com
recursão **à direita**, igual à gramática. Isso não causa laço infinito, porque cada
chamada consome pelo menos um token antes de chamar a si mesma.

#### Passo 5 — Pontos que dependem da fatoração e da ambiguidade

| Situação | Como o código resolve |
|---|---|
| Atribuição × chamada de procedimento (ambas começam com `ID`) | `comando_identificador()` consome o `ID`; `resto_comando_identificador()` decide pelo próximo token: `:=` é atribuição, `(` é chamada |
| Variável × chamada de função (ambas começam com `ID`) | `fator()` consome o `ID`; `resto_fator()` decide: `(` é chamada, senão é variável (ε) |
| `else` pendente | o corpo do `if` é sempre `comando_composto()` (`begin ... end`), então o `else` só pode vir depois do `end` deste `if` |
| `a < b < c` | `resto_expressao()` aceita **um** relacional e não chama a si mesma; o segundo `<` não está em SEGUINTE, então é erro |
| `-` unário × `-` binário | o unário fica em `fator()` (início de fator); o binário em `resto_expressao_simples()` (depois de um termo) |

#### Passo 6 — Início, fim e erros

- `analisar()` chama `programa()` (o símbolo de partida) e depois exige `EOF`. Assim,
  nada pode vir depois do `.` final.
- Em qualquer erro, `_erro()` lança `ErroSintatico` com a linha e a coluna do token
  atual, o token encontrado e os tokens que eram esperados.
- **Decisão:** parar no primeiro erro. Mantém o código simples e a mensagem sempre
  correta. O livro descreve recuperação de erros (Seção 4.4, "modalidade do
  desespero"), que poderia ser acrescentada depois.
- O erro é apontado **onde é descoberto**, que às vezes é depois de onde está o engano.
  Num `;` esquecido no fim da linha 4, o erro aparece no primeiro token da linha 5.

#### Passo 7 — Rastreamento (árvore de derivação)

Cada método é envolvido por `with self._regra("<nome>"):`. Com `--arvore`, isso imprime
cada não-terminal expandido, cada terminal consumido e cada ε, com recuo. O resultado é
a árvore de derivação que o analisador percorre. Serve para entender e apresentar o
funcionamento.

---

### 6. Exemplo passo a passo

Analisando o comando `x := a + 1;` dentro de um `begin ... end`:

| Token atual | Método | Decisão |
|---|---|---|
| `ID(x)` | `lista_comandos()` | `ID` está em PRIMEIRO(`<comando>`), então há mais um comando |
| `ID(x)` | `comando()` | `ID` escolhe a alternativa `<comando_identificador> ";"` |
| `ID(x)` | `comando_identificador()` | consome `x` |
| `:=` | `resto_comando_identificador()` | `:=` indica atribuição; consome `:=` |
| `ID(a)` | `expressao()` → `expressao_simples()` → `termo()` → `fator()` | `ID`: consome `a` |
| `+` | `resto_fator()` | `+` está em SEGUINTE e não é `(`, então usa ε (é variável, não chamada) |
| `+` | `resto_termo()` | `+` não é `*` nem `/`, mas está em SEGUINTE, então usa ε |
| `+` | `resto_expressao_simples()` | `+` está em PRIMEIRO, então consome `+` e chama `termo()` |
| `NUM(1)` | `fator()` | `NUM`: consome `1` |
| `;` | `resto_termo()`, `resto_expressao_simples()`, `resto_expressao()` | `;` está no SEGUINTE de todos, então usam ε |
| `;` | `comando()` | consome o `;` que termina o comando simples |

Para ver isso na tela, rode com `--arvore`.

---

### 7. O que fica para a análise semântica

A gramática e o sintático verificam só a **forma** do programa. Estas verificações
precisam de informações que uma gramática livre de contexto não guarda (livro, Exemplo
4.12) e ficam para a próxima etapa:

- variável ou sub-rotina declarada antes do uso (a tabela de símbolos já tem os nomes;
  falta guardar tipo, categoria e escopo e consultá-los);
- tipos compatíveis (ex.: somar `boolean` com `integer`);
- número de argumentos igual ao de parâmetros;
- `return` só dentro de função;
- `break` e `continue` só dentro de `while`;
- valor de um número cabe em um inteiro.

---

### 8. Como verificamos

- **`testes.py`:** um programa aceito para cada um dos 11 requisitos, além de casos de
  erro léxico, casos de erro sintático, um teste da tabela de símbolos (palavras
  reservadas, ocorrências e primeira posição) e os exemplos de `../exemplos` (o
  válido deve ser aceito e os inválidos rejeitados).
- **Comparação com um analisador gerado da gramática:** geramos automaticamente, a
  partir de `gramatica.bnf`, um analisador de tabela LL(1) (Algoritmos 4.3 e 4.4 do
  livro). Criamos 3000 programas alterando aleatoriamente o `valido.txt` e passamos
  todos pelos dois analisadores. Os dois aceitaram e rejeitaram exatamente os mesmos
  programas, o que indica que o analisador escrito à mão segue fielmente a gramática.
