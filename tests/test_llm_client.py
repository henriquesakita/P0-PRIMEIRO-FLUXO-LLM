"""Testes SIMULADOS do cliente do LLM.

Nenhum deles usa a rede: o cliente da API é trocado por um falso que
levanta, de propósito, cada erro que o serviço poderia devolver.
"""
import openai
import pytest

import llm_client
from erros import ErroAplicacao
from conftest import ClienteFalso, pedido_http, resposta_http, resposta_falsa

MENSAGENS = [{"role": "user", "content": "oi"}]


def usar_cliente(monkeypatch, cliente):
    monkeypatch.setattr(llm_client, "criar_cliente", lambda: cliente)


def test_chamada_com_sucesso_devolve_a_resposta(ambiente_completo, monkeypatch):
    esperada = resposta_falsa("ok")
    cliente = ClienteFalso(resposta=esperada)
    usar_cliente(monkeypatch, cliente)
    assert llm_client.chamar_modelo(MENSAGENS) is esperada


def test_envia_modelo_e_parametros_configurados(ambiente_completo, monkeypatch):
    cliente = ClienteFalso(resposta=resposta_falsa("ok"))
    usar_cliente(monkeypatch, cliente)
    llm_client.chamar_modelo(MENSAGENS)
    enviado = cliente.chamadas[0]
    assert enviado["model"] == "modelo/de-teste"
    assert enviado["messages"] == MENSAGENS
    assert enviado["temperature"] == llm_client.TEMPERATURE
    assert enviado["max_tokens"] == llm_client.MAX_TOKENS


CASOS_DE_ERRO = [
    (openai.AuthenticationError("x", response=resposta_http(401), body=None), "inválida ou expirada"),
    (openai.PermissionDeniedError("x", response=resposta_http(403), body=None), "permissão"),
    (openai.NotFoundError("x", response=resposta_http(404), body=None), "modelo/de-teste"),
    (openai.RateLimitError("x", response=resposta_http(429), body=None), "Limite de requisições"),
    (openai.InternalServerError("x", response=resposta_http(500), body=None), "indisponível"),
    (openai.InternalServerError("x", response=resposta_http(503), body=None), "indisponível"),
    (openai.BadRequestError("x", response=resposta_http(400), body=None), "código 400"),
    (openai.APITimeoutError(request=pedido_http()), "não respondeu"),
    (openai.APIConnectionError(request=pedido_http()), "conectar"),
]


@pytest.mark.parametrize("erro_da_api, trecho", CASOS_DE_ERRO)
def test_erro_da_api_vira_mensagem_compreensivel(ambiente_completo, monkeypatch, erro_da_api, trecho):
    usar_cliente(monkeypatch, ClienteFalso(erro=erro_da_api))
    with pytest.raises(ErroAplicacao, match=trecho):
        llm_client.chamar_modelo(MENSAGENS)


def test_timeout_nao_e_confundido_com_falha_de_conexao(ambiente_completo, monkeypatch):
    # APITimeoutError herda de APIConnectionError: a ordem dos except importa.
    usar_cliente(monkeypatch, ClienteFalso(erro=openai.APITimeoutError(request=pedido_http())))
    with pytest.raises(ErroAplicacao) as erro:
        llm_client.chamar_modelo(MENSAGENS)
    assert "não respondeu" in str(erro.value)
    assert "conectar" not in str(erro.value)


def test_mensagem_de_erro_nunca_contem_a_chave(ambiente_completo, monkeypatch):
    erro_da_api = openai.AuthenticationError("x", response=resposta_http(401), body=None)
    usar_cliente(monkeypatch, ClienteFalso(erro=erro_da_api))
    with pytest.raises(ErroAplicacao) as erro:
        llm_client.chamar_modelo(MENSAGENS)
    assert "chave-falsa-de-teste" not in str(erro.value)


def test_cliente_real_e_criado_com_timeout_e_sem_retentativas(ambiente_completo):
    cliente = llm_client.criar_cliente()
    assert cliente.timeout == llm_client.TIMEOUT_SEGUNDOS
    assert cliente.max_retries == 0
