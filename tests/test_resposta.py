import pytest
from types import SimpleNamespace

from erros import ErroAplicacao
from resposta import extrair_texto, interpretar_json, validar_questoes
from conftest import questao_valida, resposta_falsa


# --- extrair_texto ---------------------------------------------------

def test_extrai_o_texto_da_resposta():
    assert extrair_texto(resposta_falsa('  {"a": 1}  ')) == '{"a": 1}'


@pytest.mark.parametrize("conteudo", ["", "   ", None])
def test_resposta_vazia(conteudo):
    with pytest.raises(ErroAplicacao, match="vazia"):
        extrair_texto(resposta_falsa(conteudo))


def test_resposta_cortada_pelo_limite_de_tokens():
    with pytest.raises(ErroAplicacao, match="cortada"):
        extrair_texto(resposta_falsa("{", finish_reason="length"))


def test_resposta_sem_choices():
    with pytest.raises(ErroAplicacao, match="sem conteúdo"):
        extrair_texto(SimpleNamespace(choices=[]))


def test_resposta_nula():
    with pytest.raises(ErroAplicacao, match="sem conteúdo"):
        extrair_texto(None)


# --- interpretar_json -------------------------------------------------

def test_json_valido():
    assert interpretar_json('{"questoes": []}') == {"questoes": []}


def test_json_embrulhado_em_marcas_de_codigo():
    texto = '```json\n{"questoes": []}\n```'
    assert interpretar_json(texto) == {"questoes": []}


def test_texto_que_nao_e_json():
    with pytest.raises(ErroAplicacao, match="JSON válido"):
        interpretar_json("isto não é json")


# --- validar_questoes -------------------------------------------------

def test_questao_valida_passa():
    questoes = validar_questoes({"questoes": [questao_valida()]}, 1)
    assert len(questoes) == 1


def test_quantidade_diferente_da_pedida():
    with pytest.raises(ErroAplicacao, match="pedidas 3"):
        validar_questoes({"questoes": [questao_valida()]}, 3)


@pytest.mark.parametrize("dados", [{"x": 1}, {"questoes": "texto"}, [], None])
def test_estrutura_sem_campo_questoes(dados):
    with pytest.raises(ErroAplicacao, match="campo 'questoes'"):
        validar_questoes(dados, 1)


def test_questao_sem_enunciado():
    q = dict(questao_valida(), enunciado="  ")
    with pytest.raises(ErroAplicacao, match="sem enunciado"):
        validar_questoes({"questoes": [q]}, 1)


def test_menos_de_quatro_alternativas():
    q = questao_valida()
    del q["alternativas"]["D"]
    with pytest.raises(ErroAplicacao, match="exatamente A, B, C e D"):
        validar_questoes({"questoes": [q]}, 1)


def test_letras_de_alternativas_erradas():
    q = dict(questao_valida(), alternativas={"A": "a", "B": "b", "C": "c", "E": "e"})
    with pytest.raises(ErroAplicacao, match="exatamente A, B, C e D"):
        validar_questoes({"questoes": [q]}, 1)


def test_alternativas_repetidas():
    q = questao_valida()
    q["alternativas"]["A"] = q["alternativas"]["B"]
    with pytest.raises(ErroAplicacao, match="repetidas"):
        validar_questoes({"questoes": [q]}, 1)


def test_alternativa_vazia():
    q = questao_valida()
    q["alternativas"]["C"] = ""
    with pytest.raises(ErroAplicacao, match="vazias"):
        validar_questoes({"questoes": [q]}, 1)


def test_resposta_correta_fora_de_a_ate_d():
    with pytest.raises(ErroAplicacao, match="resposta correta"):
        validar_questoes({"questoes": [questao_valida("E")]}, 1)


def test_mensagem_cita_o_numero_da_questao_com_problema():
    ruim = dict(questao_valida(), resposta_correta="Z")
    with pytest.raises(ErroAplicacao, match="Questão 2"):
        validar_questoes({"questoes": [questao_valida(), ruim]}, 2)
