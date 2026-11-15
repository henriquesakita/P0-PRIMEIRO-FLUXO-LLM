import os
from dotenv import load_dotenv

load_dotenv()

TEMPERATURE = 0.3
MAX_TOKENS = 3000
TIMEOUT_SEGUNDOS = 60
VARIAVEIS_OBRIGATORIAS = ["NVIDIA_API_KEY", "NVIDIA_BASE_URL", "MODEL_NAME"]

def variaveis_faltando():
    faltando = []
    for nome in VARIAVEIS_OBRIGATORIAS:
        if not os.getenv(nome):
            faltando.append(nome)
    return faltando

def url_valida():
    return os.getenv("NVIDIA_BASE_URL", "").startswith("https://")



