import json
from erros import ErroAplicacao

LETRAS = ["A", "B", "C", "D"]


def extrair_texto(resposta):
    if not resposta or not getattr(resposta, "choices", None):
        raise ErroAplicacao("O serviço devolveu uma resposta sem conteúdo. Tente de novo.")
    escolha = resposta.choices[0]
    if escolha.finish_reason == "length":
        raise ErroAplicacao("A resposta foi cortada pelo limite de tokens. Aumente MAX_TOKENS no config.py ou peça menos questões.")
    texto = (escolha.message.content or "").strip()
    if not texto:
        raise ErroAplicacao("O modelo devolveu uma resposta vazia. Tente de novo.")
    return texto


def interpretar_json(texto):
    if texto.startswith("```"):
        linhas = [l for l in texto.split("\n") if not l.strip().startswith("```")]
        texto = "\n".join(linhas).strip()
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        raise ErroAplicacao("A resposta do modelo não está em JSON válido. Tente de novo.")


def validar_questoes(dados, quantidade):
    if not isinstance(dados, dict) or not isinstance(dados.get("questoes"), list):
        raise ErroAplicacao("A resposta não tem o campo 'questoes' no formato esperado.")
    questoes = dados["questoes"]
    if len(questoes) != quantidade:
        raise ErroAplicacao(f"Foram pedidas {quantidade} questões, mas vieram {len(questoes)}.")
    for numero, q in enumerate(questoes, start=1):
        if not isinstance(q, dict) or not str(q.get("enunciado", "")).strip():
            raise ErroAplicacao(f"Questão {numero}: sem enunciado.")
        alternativas = q.get("alternativas")
        if not isinstance(alternativas, dict) or sorted(alternativas) != LETRAS:
            raise ErroAplicacao(f"Questão {numero}: as alternativas devem ser exatamente A, B, C e D.")
        textos = [str(t).strip() for t in alternativas.values()]
        if "" in textos or len(set(textos)) != 4:
            raise ErroAplicacao(f"Questão {numero}: há alternativas vazias ou repetidas.")
        if q.get("resposta_correta") not in LETRAS:
            raise ErroAplicacao(f"Questão {numero}: a resposta correta não é uma letra de A a D.")
    return questoes
