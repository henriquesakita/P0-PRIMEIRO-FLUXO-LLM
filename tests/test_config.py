import config


def test_nenhuma_variavel_faltando(ambiente_completo):
    assert config.variaveis_faltando() == []


def test_variavel_ausente_e_listada(ambiente_completo, monkeypatch):
    monkeypatch.delenv("NVIDIA_API_KEY")
    assert config.variaveis_faltando() == ["NVIDIA_API_KEY"]


def test_variavel_vazia_conta_como_faltando(ambiente_completo, monkeypatch):
    monkeypatch.setenv("MODEL_NAME", "")
    assert config.variaveis_faltando() == ["MODEL_NAME"]


def test_url_com_https_e_valida(ambiente_completo):
    assert config.url_valida() is True


def test_url_sem_https_e_invalida(ambiente_completo, monkeypatch):
    monkeypatch.setenv("NVIDIA_BASE_URL", "integrate.api.nvidia.com/v1")
    assert config.url_valida() is False
