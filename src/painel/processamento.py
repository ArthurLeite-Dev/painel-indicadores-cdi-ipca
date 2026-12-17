from .regras import FORMATO_DA_REFERENCIA, motivo_da_rejeicao


def processar_resposta(armazenamento, resposta):
    serie = resposta["requisicao"]["indicador"]
    data_coleta = resposta["requisicao"]["dataColeta"]
    status = resposta["status"]
    corpo = resposta.get("corpo")

    if serie not in FORMATO_DA_REFERENCIA:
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

    erro = erro_da_resposta(status, corpo)
    if erro:
        # A falha fica registrada e o último valor válido continua guardado.
        armazenamento.registrar_tentativa(serie, data_coleta, status, erro)
        resumo["erro"] = erro
        return resumo

    for observacao in corpo:
        resultado = guardar_observacao(armazenamento, serie, data_coleta, observacao)
        resumo[resultado] += 1

    armazenamento.registrar_tentativa(serie, data_coleta, status)
    return resumo


def erro_da_resposta(status, corpo):
    if status != 200:
        codigo = corpo.get("codigo") if isinstance(corpo, dict) else None
        return codigo or f"HTTP {status}"
    if not isinstance(corpo, list):
        return "RESPOSTA_INVALIDA"
    return None


def guardar_observacao(armazenamento, serie, data_coleta, observacao):
    motivo = motivo_da_rejeicao(serie, observacao)
    if motivo:
        armazenamento.rejeitadas.append(
            {"serie": serie, "data_coleta": data_coleta, "observacao": observacao, "motivo": motivo}
        )
        return "rejeitadas"

    guardada = armazenamento.buscar(serie, observacao["referencia"])
    if guardada is None:
        armazenamento.guardar(serie, observacao)
        return "novas"

    # Repetido: mesma série e referência, com o mesmo valor e unidade.
    if guardada["valor"] == observacao["valor"] and guardada["unidade"] == observacao["unidade"]:
        return "repetidas"

    # Mesma referência com outro valor é conflito: fica registrado e o valor guardado não muda.
    armazenamento.conflitos.append(
        {
            "serie": serie,
            "data_coleta": data_coleta,
            "referencia": observacao["referencia"],
            "guardado": dict(guardada),
            "recebido": dict(observacao),
        }
    )
    return "conflitos"
