from apresentacao import formatar_questoes
from conftest import questao_valida


def test_formata_numero_alternativas_resposta_e_justificativa():
    texto = formatar_questoes([questao_valida("B")])
    assert "Questão 1" in texto
    assert "  A) Tecido" in texto
    assert "  D) Organismo" in texto
    assert "Resposta correta: B" in texto
    assert "Justificativa:" in texto


def test_alternativas_saem_em_ordem_mesmo_embaralhadas():
    q = questao_valida()
    q["alternativas"] = {"D": "quarta", "B": "segunda", "A": "primeira", "C": "terceira"}
    linhas = [l.strip() for l in formatar_questoes([q]).splitlines() if l.strip()[:2] in ("A)", "B)", "C)", "D)")]
    assert [l[0] for l in linhas] == ["A", "B", "C", "D"]


def test_sem_justificativa_nao_quebra():
    q = questao_valida()
    del q["justificativa"]
    assert "Justificativa" not in formatar_questoes([q])


def test_duas_questoes_sao_numeradas():
    texto = formatar_questoes([questao_valida(), questao_valida()])
    assert "Questão 1" in texto and "Questão 2" in texto
