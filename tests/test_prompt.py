from prompt import PROMPT_SISTEMA, montar_mensagens


def test_monta_duas_mensagens_na_ordem_certa():
    mensagens = montar_mensagens("texto de teste", 2)
    assert [m["role"] for m in mensagens] == ["system", "user"]
    assert mensagens[0]["content"] == PROMPT_SISTEMA


def test_mensagem_do_usuario_traz_quantidade_e_texto():
    conteudo = montar_mensagens("texto de teste", 2)[1]["content"]
    assert "Crie 2 questões" in conteudo
    assert "texto de teste" in conteudo
