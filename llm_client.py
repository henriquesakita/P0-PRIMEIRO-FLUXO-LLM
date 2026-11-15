import os
import openai
from openai import OpenAI
from config import TEMPERATURE, MAX_TOKENS, TIMEOUT_SEGUNDOS
from erros import ErroAplicacao


def criar_cliente():
    return OpenAI(
        base_url=os.getenv("NVIDIA_BASE_URL"),
        api_key=os.getenv("NVIDIA_API_KEY"),
        timeout=TIMEOUT_SEGUNDOS,
        max_retries=0,
    )


def chamar_modelo(mensagens):
    cliente = criar_cliente()
    modelo = os.getenv("MODEL_NAME")
    try:
        return cliente.chat.completions.create(
            model=modelo,
            messages=mensagens,
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
        )
    except openai.AuthenticationError:
        raise ErroAplicacao("Chave de API inválida ou expirada. Gere uma nova em build.nvidia.com e atualize o .env.")
    except openai.PermissionDeniedError:
        raise ErroAplicacao("A chave não tem permissão para usar este serviço ou modelo.")
    except openai.NotFoundError:
        raise ErroAplicacao(f"O modelo '{modelo}' não foi encontrado ou não está liberado para a sua chave. Troque o MODEL_NAME no .env.")
    except openai.RateLimitError:
        raise ErroAplicacao("Limite de requisições atingido. Espere um minuto e tente de novo.")
    except openai.APITimeoutError:
        raise ErroAplicacao(f"O serviço não respondeu em {TIMEOUT_SEGUNDOS} segundos. Tente de novo mais tarde.")
    except openai.APIConnectionError:
        raise ErroAplicacao("Não foi possível conectar ao serviço. Verifique a internet e o NVIDIA_BASE_URL.")
    except openai.InternalServerError:
        raise ErroAplicacao("O serviço está indisponível no momento. Tente de novo mais tarde.")
    except openai.APIStatusError as erro:
        raise ErroAplicacao(f"O serviço recusou a solicitação (código {erro.status_code}).")