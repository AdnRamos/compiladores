"""
tokens.py
=========
Definição dos TOKENS da linguagem: o "vocabulário" que o analisador léxico
entrega ao analisador sintático.

Decisão: cada palavra reservada e cada símbolo tem o SEU PRÓPRIO tipo de token
(em vez de um tipo genérico "PALAVRA_RESERVADA" ou "OPERADOR"). Assim, cada
terminal da gramática (gramatica/gramatica.bnf) corresponde a exatamente um
tipo de token, e o analisador sintático compara tipos diretamente, como nas
produções. Os únicos tokens que carregam um valor variável são ID e NUM
(livro, Seção 3.1: o token é a classe; o lexema é o texto lido).
"""

from dataclasses import dataclass, field
from enum import Enum


class TipoToken(Enum):
    """Tipos de token. O valor de cada membro é o texto do terminal na
    gramática, usado nas mensagens de erro (ex.: "esperado ':='")."""

    # --- Tokens com lexema variável -------------------------------------
    ID = "identificador"
    NUM = "número"

    # --- Palavras reservadas (gramática, seções 1 a 5) -----------------
    PROGRAM = "program"
    VAR = "var"
    INTEGER = "integer"
    BOOLEAN = "boolean"
    PROCEDURE = "procedure"
    FUNCTION = "function"
    BEGIN = "begin"
    END = "end"
    IF = "if"
    THEN = "then"
    ELSE = "else"
    WHILE = "while"
    DO = "do"
    RETURN = "return"
    BREAK = "break"
    CONTINUE = "continue"
    PRINT = "print"
    TRUE = "true"
    FALSE = "false"

    # --- Símbolos com 2 caracteres -------------------------------------
    ATRIBUICAO = ":="
    IGUAL = "=="
    DIFERENTE = "!="
    MAIOR_IGUAL = ">="
    MENOR_IGUAL = "<="

    # --- Símbolos com 1 caractere --------------------------------------
    MAIOR = ">"
    MENOR = "<"
    MAIS = "+"
    MENOS = "-"
    VEZES = "*"
    DIVIDIDO = "/"
    ABRE_PAR = "("
    FECHA_PAR = ")"
    VIRGULA = ","
    PONTO_VIRGULA = ";"
    DOIS_PONTOS = ":"
    PONTO = "."

    # --- Fim da entrada -----------------------------------------------
    # Corresponde ao "$" do livro (Seção 4.4): marca que o texto acabou.
    EOF = "fim do arquivo"


# Tabela de palavras reservadas.
# Decisão (livro, Seção 3.4): o léxico lê palavras-chave e identificadores
# com o MESMO procedimento (letra seguida de letras/dígitos/_) e, ao final,
# consulta esta tabela. Se o lexema estiver aqui, é palavra reservada; senão,
# é ID. Isso evita escrever um autômato separado para cada palavra-chave.
PALAVRAS_RESERVADAS = {
    "program": TipoToken.PROGRAM,
    "var": TipoToken.VAR,
    "integer": TipoToken.INTEGER,
    "boolean": TipoToken.BOOLEAN,
    "procedure": TipoToken.PROCEDURE,
    "function": TipoToken.FUNCTION,
    "begin": TipoToken.BEGIN,
    "end": TipoToken.END,
    "if": TipoToken.IF,
    "then": TipoToken.THEN,
    "else": TipoToken.ELSE,
    "while": TipoToken.WHILE,
    "do": TipoToken.DO,
    "return": TipoToken.RETURN,
    "break": TipoToken.BREAK,
    "continue": TipoToken.CONTINUE,
    "print": TipoToken.PRINT,
    "true": TipoToken.TRUE,
    "false": TipoToken.FALSE,
}

# Símbolos de 2 caracteres. São testados ANTES dos de 1 caractere para
# garantir a regra do "maior lexema possível" (ver lexico.py).
SIMBOLOS_DUPLOS = {
    ":=": TipoToken.ATRIBUICAO,
    "==": TipoToken.IGUAL,
    "!=": TipoToken.DIFERENTE,
    ">=": TipoToken.MAIOR_IGUAL,
    "<=": TipoToken.MENOR_IGUAL,
}

SIMBOLOS_SIMPLES = {
    ">": TipoToken.MAIOR,
    "<": TipoToken.MENOR,
    "+": TipoToken.MAIS,
    "-": TipoToken.MENOS,
    "*": TipoToken.VEZES,
    "/": TipoToken.DIVIDIDO,
    "(": TipoToken.ABRE_PAR,
    ")": TipoToken.FECHA_PAR,
    ",": TipoToken.VIRGULA,
    ";": TipoToken.PONTO_VIRGULA,
    ":": TipoToken.DOIS_PONTOS,
    ".": TipoToken.PONTO,
}


# ============================================================================
# TABELA DE SÍMBOLOS
# ============================================================================
# Livro, Seções 2.7 e 3.1. É a estrutura onde o compilador guarda tudo o que
# sabe sobre cada NOME do programa. Nesta etapa (análise léxica) ela guarda:
#   - as palavras reservadas, que já entram na tabela quando ela é criada;
#   - os identificadores, que entram na tabela na PRIMEIRA vez em que o léxico
#     os encontra; nas vezes seguintes o léxico apenas acha a entrada.
# Os números (NUM) e os símbolos (:=, +, ...) NÃO entram: não são nomes.
#
# Decisão: uma entrada por lexema (distingue maiúsculas de minúsculas, como a
# linguagem). A tabela é plana, sem escopos: tipo, categoria (variável,
# função...) e escopo serão preenchidos pela análise semântica, que é a etapa
# que descobre o que cada nome significa (ver README, seção 7).

@dataclass
class EntradaSimbolo:
    """Uma linha da tabela de símbolos.

    indice          : ordem de inserção na tabela (0, 1, 2, ...)
    lexema          : o texto do nome ("soma", "while")
    tipo            : TipoToken.ID para identificadores; para palavras
                      reservadas, o tipo da própria palavra (ex.: TipoToken.WHILE)
    ocorrencias     : quantas vezes o lexema aparece no programa
    primeira_linha, primeira_coluna : onde ele apareceu pela primeira vez
    linhas          : linhas em que aparece (sem repetir, em ordem)
    """

    indice: int
    lexema: str
    tipo: TipoToken
    ocorrencias: int = 0
    primeira_linha: int = 0
    primeira_coluna: int = 0
    linhas: list = field(default_factory=list)

    @property
    def reservada(self):
        return self.tipo != TipoToken.ID


class TabelaSimbolos:
    """Tabela de símbolos: lexema -> EntradaSimbolo.

    Usa um dicionário do Python (tabela de dispersão): buscar e inserir levam
    tempo praticamente constante, e a ordem de inserção é preservada.
    """

    def __init__(self):
        self._entradas = {}
        # As palavras reservadas entram na criação da tabela (livro, Seção 2.7).
        # Assim o léxico tem UMA só consulta para decidir se o lexema lido é
        # palavra reservada ou identificador.
        for lexema, tipo in PALAVRAS_RESERVADAS.items():
            self._criar(lexema, tipo)

    def _criar(self, lexema, tipo):
        entrada = EntradaSimbolo(len(self._entradas), lexema, tipo)
        self._entradas[lexema] = entrada
        return entrada

    def buscar(self, lexema):
        """Devolve a entrada do lexema, ou None se ele nunca apareceu."""
        return self._entradas.get(lexema)

    def registrar(self, lexema, linha, coluna):
        """Chamado pelo léxico a cada nome lido. Se o lexema ainda não está na
        tabela, ele é um identificador novo e é inserido. Em qualquer caso,
        atualiza a contagem e a posição, e devolve a entrada."""
        entrada = self._entradas.get(lexema)
        if entrada is None:
            entrada = self._criar(lexema, TipoToken.ID)
        if entrada.ocorrencias == 0:
            entrada.primeira_linha, entrada.primeira_coluna = linha, coluna
        entrada.ocorrencias += 1
        if not entrada.linhas or entrada.linhas[-1] != linha:
            entrada.linhas.append(linha)
        return entrada

    def __len__(self):
        return len(self._entradas)

    def __iter__(self):
        return iter(self._entradas.values())

    def utilizadas(self):
        """Entradas que realmente apareceram no programa."""
        return [e for e in self if e.ocorrencias > 0]

    def formatar(self):
        """Texto da tabela para exibir (--simbolos). Mostra só o que apareceu
        no programa; as palavras reservadas não usadas ficam de fora."""
        usadas = self.utilizadas()
        n_ids = sum(not e.reservada for e in usadas)
        n_res = len(usadas) - n_ids
        linhas = [f"TABELA DE SÍMBOLOS ({len(self)} entradas; no programa: "
                  f"{n_ids} identificadores e {n_res} palavras reservadas)",
                  f"{'#':>4}  {'lexema':<16}{'categoria':<15}{'ocorr.':>6}  {'1ª vez':<8}linhas"]
        for e in usadas:
            onde = ", ".join(map(str, e.linhas[:10])) + (", ..." if len(e.linhas) > 10 else "")
            linhas.append(f"{e.indice:>4}  {e.lexema:<16}"
                          f"{'reservada' if e.reservada else 'identificador':<15}"
                          f"{e.ocorrencias:>6}  {f'{e.primeira_linha}:{e.primeira_coluna}':<8}{onde}")
        return "\n".join(linhas)


@dataclass
class Token:
    """Um token reconhecido no código-fonte.

    tipo    : classe do token (TipoToken)
    lexema  : texto exato lido do código (ex.: "soma", "42", ":=")
    linha   : linha onde o token começa (a partir de 1)
    coluna  : coluna onde o token começa (a partir de 1)
    entrada : entrada da tabela de símbolos (só para ID e palavras reservadas;
              None nos demais tokens)

    Linha e coluna existem só para as mensagens de erro apontarem o local
    exato do problema.
    """

    tipo: TipoToken
    lexema: str
    linha: int
    coluna: int
    entrada: EntradaSimbolo = None

    def __str__(self):
        return f"{self.linha:>4}:{self.coluna:<4} {self.tipo.name:<14} {self.lexema}"
