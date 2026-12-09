def formatar_questoes(questoes):
    blocos = []
    for numero, q in enumerate(questoes, start=1):
        linhas = [f"Questão {numero}", q["enunciado"], ""]
        for letra in "ABCD":
            linhas.append(f"  {letra}) {q['alternativas'][letra]}")
        linhas.append("")
        linhas.append(f"Resposta correta: {q['resposta_correta']}")
        justificativa = q.get("justificativa")
        if justificativa:
            linhas.append(f"Justificativa: {justificativa}")
        blocos.append("\n".join(linhas))
    return "\n\n".join(blocos)
