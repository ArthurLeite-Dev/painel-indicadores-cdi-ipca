import math
from datetime import date, datetime

FORMATO_DA_REFERENCIA = {"cdi": "%Y-%m-%d", "ipca": "%Y-%m"}

# Na simulação, o IPCA sai no dia 10 do mês seguinte ao de referência.
DIA_DE_DIVULGACAO_DO_IPCA = 10


def motivo_da_rejeicao(serie, observacao):
    if not isinstance(observacao, dict):
        return "observação não é um objeto"
    if not referencia_valida(serie, observacao.get("referencia")):
        return f"referência inválida para {serie}: {observacao.get('referencia')!r}"
    if not valor_numerico(observacao.get("valor")):
        return f"valor não é numérico: {observacao.get('valor')!r}"
    if not unidade_presente(observacao.get("unidade")):
        return "unidade ausente"
    return None


def referencia_valida(serie, referencia):
    # AAAA-MM-DD no CDI, AAAA-MM no IPCA, e a data precisa existir.
    formato = FORMATO_DA_REFERENCIA[serie]
    try:
        return datetime.strptime(referencia, formato).strftime(formato) == referencia
    except (TypeError, ValueError):
        return False


def valor_numerico(valor):
    if isinstance(valor, bool):
        return False
    return isinstance(valor, (int, float)) and math.isfinite(valor)


def unidade_presente(unidade):
    return isinstance(unidade, str) and unidade.strip() != ""


def referencia_esperada_do_cdi(data):
    # A coleta de um dia traz o CDI daquele mesmo dia.
    return data.isoformat()


def proxima_divulgacao_do_ipca(referencia):
    # O IPCA de maio sai em 10/06, então o de junho é esperado em 10/07.
    ano, mes = (int(parte) for parte in referencia.split("-"))
    total_de_meses = ano * 12 + (mes - 1) + 2
    return date(total_de_meses // 12, total_de_meses % 12 + 1, DIA_DE_DIVULGACAO_DO_IPCA)
