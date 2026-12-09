import sys

import config
from erros import ErroAplicacao
from entrada import obter_caminho, ler_texto
from prompt import montar_mensagens
from llm_client import chamar_modelo
from resposta import extrair_texto, interpretar_json, validar_questoes
from apresentacao import formatar_questoes

QUANTIDADE = 3


def executar(argumentos):
    faltando = config.variaveis_faltando()
    if faltando:
        raise ErroAplicacao("Defina no arquivo .env: " + ", ".join(faltando))
    if not config.url_valida():
        raise ErroAplicacao("O NVIDIA_BASE_URL no .env é inválido. Ele deve começar com https://")

    caminho = obter_caminho(argumentos)
    texto = ler_texto(caminho)
    mensagens = montar_mensagens(texto, QUANTIDADE)
    resposta = chamar_modelo(mensagens)
    conteudo = extrair_texto(resposta)
    dados = interpretar_json(conteudo)
    questoes = validar_questoes(dados, QUANTIDADE)
    return formatar_questoes(questoes)


def main():
    try:
        print(executar(sys.argv))
    except ErroAplicacao as erro:
        sys.exit(f"Erro: {erro}")


if __name__ == "__main__":
    main()