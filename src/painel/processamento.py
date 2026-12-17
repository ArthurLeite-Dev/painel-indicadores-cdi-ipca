"""Coleta e validação: recebe uma resposta da API e atualiza o armazenamento."""

from .regras import SERIES, validar_observacao


def processar_resposta(armazenamento, resposta):
    """Processa uma resposta no formato de exemplos/ e devolve um resumo do que aconteceu."""
    requisicao = resposta["requisicao"]
    serie = requisicao["indicador"]
    data_coleta = requisicao["dataColeta"]
    status = resposta["status"]
    corpo = resposta.get("corpo")

    if serie not in SERIES:
        raise ValueError(f"indicador desconhecido: {serie!r}")

    resumo = {
        "serie": serie,
        "data_coleta": data_coleta,
        "status": status,
        "erro": None,
        "novas": 0,
        "repetidas": 0,
        "conflitos": 0,
        "rejeitadas": 0,
    }

    # Regra 5: a falha fica registrada e o que já está guardado não muda.
    if status != 200:
        codigo = corpo.get("codigo") if isinstance(corpo, dict) else None
        resumo["erro"] = codigo or f"HTTP {status}"
        armazenamento.registrar_tentativa(serie, data_coleta, status, resumo["erro"])
        return resumo
    if not isinstance(corpo, list):
        resumo["erro"] = "RESPOSTA_INVALIDA"
        armazenamento.registrar_tentativa(serie, data_coleta, status, resumo["erro"])
        return resumo

    for observacao in corpo:
        # Regra 2: observação inválida é rejeitada e não mexe no que está guardado.
        motivo = validar_observacao(serie, observacao)
        if motivo:
            armazenamento.rejeitadas.append(
                {"serie": serie, "data_coleta": data_coleta, "observacao": observacao, "motivo": motivo}
            )
            resumo["rejeitadas"] += 1
            continue

        # Regra 1: a chave é série + referência.
        guardada = armazenamento.buscar(serie, observacao["referencia"])
        if guardada is None:
            armazenamento.inserir(serie, observacao)
            resumo["novas"] += 1
        elif (guardada["valor"], guardada["unidade"]) == (observacao["valor"], observacao["unidade"]):
            resumo["repetidas"] += 1
        else:
            armazenamento.conflitos.append(
                {
                    "serie": serie,
                    "data_coleta": data_coleta,
                    "referencia": observacao["referencia"],
                    "guardado": dict(guardada),
                    "recebido": dict(observacao),
                }
            )
            resumo["conflitos"] += 1

    armazenamento.registrar_tentativa(serie, data_coleta, status)
    return resumo
