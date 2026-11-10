from erros import ErroAplicacao


def obter_caminho(argumentos):
    if len(argumentos) < 2:
        raise ErroAplicacao("Informe o arquivo de texto. Uso: python main.py caminho/do/texto.txt")
    return argumentos[1]


def ler_texto(caminho):
    try:
        with open(caminho, encoding="utf-8") as arquivo:
            texto = arquivo.read().strip()
    except FileNotFoundError:
        raise ErroAplicacao(f"Arquivo '{caminho}' não encontrado.")
    except IsADirectoryError:
        raise ErroAplicacao(f"'{caminho}' é uma pasta, não um arquivo de texto.")
    except UnicodeDecodeError:
        raise ErroAplicacao(f"Não consegui ler '{caminho}' como texto UTF-8. Salve o arquivo nesse formato.")
    except OSError:
        raise ErroAplicacao(f"Não foi possível abrir '{caminho}'. Verifique as permissões do arquivo.")

    if not texto:
        raise ErroAplicacao(f"O arquivo '{caminho}' está vazio. Escreva o conteúdo antes de gerar questões.")
    return texto