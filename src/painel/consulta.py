"""Consulta: último valor válido e status de cada série, calculados na hora."""

from .regras import cdi_referencia_esperada, ipca_proxima_divulgacao


def consultar(armazenamento, data_atual):
    """Devolve, por série, valor, unidade, referência, status e um detalhe do status."""
    return {
        "cdi": _situacao_cdi(armazenamento, data_atual),
        "ipca": _situacao_ipca(armazenamento, data_atual),
    }


def _base(armazenamento, serie):
    ultima = armazenamento.ultima_observacao(serie)
    if ultima is None:
        return None, {
            "valor": None,
            "unidade": None,
            "referencia": None,
            "status": "sem dados",
            "detalhe": "nenhuma observação válida guardada",
        }
    return ultima, {
        "valor": ultima["valor"],
        "unidade": ultima["unidade"],
        "referencia": ultima["referencia"],
    }


def _situacao_cdi(armazenamento, data_atual):
    ultima, situacao = _base(armazenamento, "cdi")
    if ultima is None:
        return situacao

    # Regra 3: atrasado quando a referência esperada no dia da coleta não chegou.
    esperada = cdi_referencia_esperada(data_atual)
    if ultima["referencia"] >= esperada:
        situacao["status"] = "atualizado"
        situacao["detalhe"] = f"referência esperada {esperada} recebida"
    else:
        situacao["status"] = "atrasado"
        situacao["detalhe"] = f"referência esperada {esperada} não chegou; " + _motivo_atraso(
            armazenamento, "cdi", data_atual.isoformat()
        )
    return _com_conflitos(armazenamento, "cdi", situacao)


def _situacao_ipca(armazenamento, data_atual):
    ultima, situacao = _base(armazenamento, "ipca")
    if ultima is None:
        return situacao

    # Regra 4: vigente até a data esperada da próxima divulgação.
    proxima = ipca_proxima_divulgacao(ultima["referencia"])
    if data_atual <= proxima:
        situacao["status"] = "vigente"
        situacao["detalhe"] = f"próxima divulgação esperada em {proxima.isoformat()}"
    else:
        situacao["status"] = "atrasado"
        situacao["detalhe"] = f"divulgação esperada em {proxima.isoformat()} não chegou; " + _motivo_atraso(
            armazenamento, "ipca", data_atual.isoformat()
        )
    return _com_conflitos(armazenamento, "ipca", situacao)


def _motivo_atraso(armazenamento, serie, data_coleta):
    tentativas = armazenamento.tentativas_do_dia(serie, data_coleta)
    if not tentativas:
        return f"nenhuma coleta registrada em {data_coleta}"
    ultima = tentativas[-1]
    if ultima["erro"]:
        return f"última coleta falhou ({ultima['erro']})"
    return "a coleta do dia não trouxe a referência esperada"


def _com_conflitos(armazenamento, serie, situacao):
    conflitos = armazenamento.conflitos_da_serie(serie)
    if conflitos:
        referencias = ", ".join(sorted({conflito["referencia"] for conflito in conflitos}))
        situacao["detalhe"] += f"; conflito na fonte para {referencias}, valor guardado mantido"
    return situacao
