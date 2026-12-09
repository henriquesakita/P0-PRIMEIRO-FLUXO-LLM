"""Apoio compartilhado pelos testes simulados.

Nenhum teste desta pasta chama a API real: a resposta e os erros
do serviço são simulados com objetos falsos.
"""
import json
from types import SimpleNamespace

import pytest

try:  # o openai recente depende do pacote httpx2; versões antigas, do httpx
    import httpx2 as httpx
except ImportError:
    import httpx


def questao_valida(letra_correta="B"):
    return {
        "enunciado": "Qual é a unidade básica da vida?",
        "alternativas": {"A": "Tecido", "B": "Célula", "C": "Órgão", "D": "Organismo"},
        "resposta_correta": letra_correta,
        "justificativa": "O texto afirma que a célula é a unidade básica da vida.",
    }


def resposta_falsa(conteudo, finish_reason="stop"):
    """Imita o objeto que a biblioteca openai devolve."""
    mensagem = SimpleNamespace(content=conteudo)
    escolha = SimpleNamespace(finish_reason=finish_reason, message=mensagem)
    return SimpleNamespace(choices=[escolha])


def json_de_questoes(quantidade):
    return json.dumps({"questoes": [questao_valida() for _ in range(quantidade)]})


def resposta_http(status):
    pedido = httpx.Request("POST", "https://exemplo.test/v1/chat/completions")
    return httpx.Response(status, request=pedido)


def pedido_http():
    return httpx.Request("POST", "https://exemplo.test/v1/chat/completions")


class ClienteFalso:
    """Cliente que devolve uma resposta pronta ou levanta um erro."""

    def __init__(self, resposta=None, erro=None):
        self._resposta = resposta
        self._erro = erro
        self.chamadas = []
        completions = SimpleNamespace(create=self._create)
        self.chat = SimpleNamespace(completions=completions)

    def _create(self, **kwargs):
        self.chamadas.append(kwargs)
        if self._erro is not None:
            raise self._erro
        return self._resposta


@pytest.fixture
def ambiente_completo(monkeypatch):
    """Define as três variáveis do .env com valores falsos."""
    monkeypatch.setenv("NVIDIA_API_KEY", "chave-falsa-de-teste")
    monkeypatch.setenv("NVIDIA_BASE_URL", "https://exemplo.test/v1")
    monkeypatch.setenv("MODEL_NAME", "modelo/de-teste")
