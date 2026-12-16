"""
main.py
=======
Programa principal: lê um arquivo-fonte e executa os analisadores.

Uso (dentro da pasta analisador):
    python main.py <arquivo>               analisa o programa
    python main.py <arquivo> --tokens      mostra também a lista de tokens
    python main.py <arquivo> --arvore      mostra também a árvore de derivação
    python main.py <arquivo> --simbolos    mostra também a tabela de símbolos

Exemplo:
    python main.py ../exemplos/validos/valido.txt --tokens

Saída: "programa aceito" ou a mensagem de erro com linha e coluna.
Código de saída: 0 se o programa foi aceito, 1 se houve erro (útil em scripts).
"""

import sys

from erros import ErroCompilacao
from lexico import AnalisadorLexico
from sintatico import AnalisadorSintatico


def mostrar_trecho_erro(codigo, linha, coluna):
    """Imprime a linha onde o erro ocorreu, apontando para a coluna."""
    linhas = codigo.splitlines()
    if 1 <= linha <= len(linhas):
        texto_linha = linhas[linha - 1]
        espacos = "".join("\t" if c == "\t" else " " for c in texto_linha[:coluna - 1])
        print(f"{linha:>4} | {texto_linha}")
        print(f"{'':>4} | {espacos}^")


def main(argumentos):
    arquivos = [a for a in argumentos if not a.startswith("--")]
    if len(arquivos) != 1:
        print(__doc__)
        return 1
    caminho = arquivos[0]

    try:
        with open(caminho, encoding="utf-8") as f:
            codigo = f.read()
    except OSError as e:
        print(f"Não foi possível ler '{caminho}': {e.strerror}")
        return 1

    try:
        # 1) Lista de tokens (opcional). Usa um léxico separado, para que o
        #    sintático comece a ler o arquivo do início.
        if "--tokens" in argumentos:
            print("TOKENS (linha:coluna  tipo  lexema)")
            for token in AnalisadorLexico(codigo).tokenizar():
                print(" ", token)
            print()

        # 2) Análise sintática. O sintático chama o léxico sob demanda, então
        #    erros léxicos também aparecem aqui, na ordem em que ocorrem.
        if "--arvore" in argumentos:
            print("ÁRVORE DE DERIVAÇÃO")
        sintatico = AnalisadorSintatico(AnalisadorLexico(codigo),
                                        rastrear="--arvore" in argumentos)
        sintatico.analisar()
    except ErroCompilacao as erro:
        print(f"{caminho}: {erro}")
        mostrar_trecho_erro(codigo, erro.linha, erro.coluna)
        return 1

    print(f"{caminho}: programa aceito (léxica e sintaticamente correto)")

    # 3) Tabela de símbolos (opcional): a que o léxico preencheu durante a
    #    análise sintática.
    if "--simbolos" in argumentos:
        print()
        print(sintatico.lexico.tabela.formatar())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
