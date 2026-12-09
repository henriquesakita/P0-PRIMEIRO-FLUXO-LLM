import pytest

from entrada import obter_caminho, ler_texto
from erros import ErroAplicacao


def test_obter_caminho_devolve_o_primeiro_argumento():
    assert obter_caminho(["main.py", "texto.txt"]) == "texto.txt"


def test_sem_argumento_pede_o_arquivo():
    with pytest.raises(ErroAplicacao, match="Informe o arquivo"):
        obter_caminho(["main.py"])


def test_le_texto_normal(tmp_path):
    arquivo = tmp_path / "texto.txt"
    arquivo.write_text("  A célula é a unidade da vida.  \n", encoding="utf-8")
    assert ler_texto(str(arquivo)) == "A célula é a unidade da vida."


def test_arquivo_inexistente(tmp_path):
    with pytest.raises(ErroAplicacao, match="não encontrado"):
        ler_texto(str(tmp_path / "nao_existe.txt"))


def test_arquivo_vazio_e_bloqueado(tmp_path):
    arquivo = tmp_path / "vazio.txt"
    arquivo.write_text("", encoding="utf-8")
    with pytest.raises(ErroAplicacao, match="vazio"):
        ler_texto(str(arquivo))


def test_arquivo_so_com_espacos_e_bloqueado(tmp_path):
    arquivo = tmp_path / "espacos.txt"
    arquivo.write_text("   \n\n  ", encoding="utf-8")
    with pytest.raises(ErroAplicacao, match="vazio"):
        ler_texto(str(arquivo))


def test_pasta_no_lugar_de_arquivo(tmp_path):
    with pytest.raises(ErroAplicacao, match="pasta"):
        ler_texto(str(tmp_path))


def test_arquivo_fora_de_utf8(tmp_path):
    arquivo = tmp_path / "binario.txt"
    arquivo.write_bytes(b"\xff\xfe\xfa\xfb")
    with pytest.raises(ErroAplicacao, match="UTF-8"):
        ler_texto(str(arquivo))
