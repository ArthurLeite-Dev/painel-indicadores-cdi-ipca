from .regras import proxima_divulgacao_do_ipca, referencia_esperada_do_cdi


def consultar(armazenamento, data_atual):
    return {
        "cdi": situacao_do_cdi(armazenamento, data_atual),
        "ipca": situacao_do_ipca(armazenamento, data_atual),
    }


def situacao_do_cdi(armazenamento, data_atual):
    ultima = armazenamento.ultima_observacao("cdi")
    if ultima is None:
        return sem_dados()

    esperada = referencia_esperada_do_cdi(data_atual)
    # Atrasado quando a referência esperada para o dia não chegou.
    if ultima["referencia"] >= esperada:
        status = "atualizado"
        detalhe = f"referência esperada {esperada} recebida"
    else:
        status = "atrasado"
        motivo = motivo_do_atraso(armazenamento, "cdi", data_atual)
        detalhe = f"referência esperada {esperada} não chegou; {motivo}"
    return montar_situacao(armazenamento, "cdi", ultima, status, detalhe)


def situacao_do_ipca(armazenamento, data_atual):
    ultima = armazenamento.ultima_observacao("ipca")
    if ultima is None:
        return sem_dados()

    proxima = proxima_divulgacao_do_ipca(ultima["referencia"]).isoformat()
    # Vigente até a data esperada da próxima divulgação, inclusive.
    if data_atual.isoformat() <= proxima:
        status = "vigente"
        detalhe = f"próxima divulgação esperada em {proxima}"
    else:
        status = "atrasado"
        motivo = motivo_do_atraso(armazenamento, "ipca", data_atual)
        detalhe = f"divulgação esperada em {proxima} não chegou; {motivo}"
    return montar_situacao(armazenamento, "ipca", ultima, status, detalhe)


def motivo_do_atraso(armazenamento, serie, data_atual):
    tentativa = armazenamento.ultima_tentativa(serie, data_atual.isoformat())
    if tentativa is None:
        return f"nenhuma coleta registrada em {data_atual.isoformat()}"
    if tentativa["erro"]:
        return f"última coleta falhou ({tentativa['erro']})"
    return "a coleta do dia não trouxe a referência esperada"


def montar_situacao(armazenamento, serie, observacao, status, detalhe):
    referencias_em_conflito = sorted(
        {conflito["referencia"] for conflito in armazenamento.conflitos if conflito["serie"] == serie}
    )
    if referencias_em_conflito:
        detalhe += f"; conflito na fonte para {', '.join(referencias_em_conflito)}, valor guardado mantido"
    return {
        "valor": observacao["valor"],
        "unidade": observacao["unidade"],
        "referencia": observacao["referencia"],
        "status": status,
        "detalhe": detalhe,
    }


def sem_dados():
    return {
        "valor": None,
        "unidade": None,
        "referencia": None,
        "status": "sem dados",
        "detalhe": "nenhuma observação válida guardada",
    }
