"""Testes SIMULADOS do fluxo completo (main.executar e main.main).

A chamada ao LLM é substituída por um cliente falso. Os cenários de
credencial ausente e inválida também têm uma demonstração REAL,
descrita no README.
"""
import sys

import openai
import pytest

import llm_client
import main
from erros import ErroAplicacao
from conftest import ClienteFalso, json_de_questoes, resposta_falsa, resposta_http


@pytest.fixture
def texto_de_entrada(tmp_path):
    arquivo = tmp_path / "texto.txt"
    arquivo.write_text("A célula é a unidade básica da vida.", encoding="utf-8")
    return str(arquivo)


def usar_cliente(monkeypatch, cliente):
    monkeypatch.setattr(llm_client, "criar_cliente", lambda: cliente)


def test_fluxo_normal_gera_questoes_formatadas(ambiente_completo, monkeypatch, texto_de_entrada):
    resposta = resposta_falsa(json_de_questoes(main.QUANTIDADE))
    usar_cliente(monkeypatch, ClienteFalso(resposta=resposta))
    saida = main.executar(["main.py", texto_de_entrada])
    assert "Questão 1" in saida
    assert f"Questão {main.QUANTIDADE}" in saida
    assert "Resposta correta: B" in saida


def test_credencial_ausente(ambiente_completo, monkeypatch, texto_de_entrada):
    monkeypatch.delenv("NVIDIA_API_KEY")
    with pytest.raises(ErroAplicacao, match="NVIDIA_API_KEY"):
        main.executar(["main.py", texto_de_entrada])


def test_credencial_ausente_nao_chama_a_api(ambiente_completo, monkeypatch, texto_de_entrada):
    monkeypatch.delenv("NVIDIA_API_KEY")
    cliente = ClienteFalso(resposta=resposta_falsa("x"))
    usar_cliente(monkeypatch, cliente)
    with pytest.raises(ErroAplicacao):
        main.executar(["main.py", texto_de_entrada])
    assert cliente.chamadas == []


def test_credencial_invalida(ambiente_completo, monkeypatch, texto_de_entrada):
    erro_da_api = openai.AuthenticationError("x", response=resposta_http(401), body=None)
    usar_cliente(monkeypatch, ClienteFalso(erro=erro_da_api))
    with pytest.raises(ErroAplicacao, match="inválida ou expirada"):
        main.executar(["main.py", texto_de_entrada])


def test_configuracao_de_url_invalida(ambiente_completo, monkeypatch, texto_de_entrada):
    monkeypatch.setenv("NVIDIA_BASE_URL", "sem-https.exemplo")
    with pytest.raises(ErroAplicacao, match="NVIDIA_BASE_URL"):
        main.executar(["main.py", texto_de_entrada])


def test_entrada_vazia_nao_chama_a_api(ambiente_completo, monkeypatch, tmp_path):
    vazio = tmp_path / "vazio.txt"
    vazio.write_text("", encoding="utf-8")
    cliente = ClienteFalso(resposta=resposta_falsa("x"))
    usar_cliente(monkeypatch, cliente)
    with pytest.raises(ErroAplicacao, match="vazio"):
        main.executar(["main.py", str(vazio)])
    assert cliente.chamadas == []


def test_servico_indisponivel(ambiente_completo, monkeypatch, texto_de_entrada):
    erro_da_api = openai.InternalServerError("x", response=resposta_http(503), body=None)
    usar_cliente(monkeypatch, ClienteFalso(erro=erro_da_api))
    with pytest.raises(ErroAplicacao, match="indisponível"):
        main.executar(["main.py", texto_de_entrada])


def test_resposta_do_modelo_fora_de_json(ambiente_completo, monkeypatch, texto_de_entrada):
    usar_cliente(monkeypatch, ClienteFalso(resposta=resposta_falsa("não sou json")))
    with pytest.raises(ErroAplicacao, match="JSON válido"):
        main.executar(["main.py", texto_de_entrada])


def test_resposta_vazia_do_modelo(ambiente_completo, monkeypatch, texto_de_entrada):
    usar_cliente(monkeypatch, ClienteFalso(resposta=resposta_falsa("")))
    with pytest.raises(ErroAplicacao, match="vazia"):
        main.executar(["main.py", texto_de_entrada])


def test_main_encerra_com_mensagem_limpa(ambiente_completo, monkeypatch, texto_de_entrada):
    erro_da_api = openai.AuthenticationError("x", response=resposta_http(401), body=None)
    usar_cliente(monkeypatch, ClienteFalso(erro=erro_da_api))
    monkeypatch.setattr(sys, "argv", ["main.py", texto_de_entrada])
    with pytest.raises(SystemExit) as saida:
        main.main()
    assert str(saida.value).startswith("Erro: ")
    assert "chave-falsa-de-teste" not in str(saida.value)
