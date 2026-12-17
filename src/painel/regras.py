"""Regras de docs/design.md: formato de cada série, valor válido e datas esperadas."""

import math
import re
from datetime import date, datetime

# Na simulação, o IPCA é divulgado no dia 10 do mês seguinte ao mês de referência.
DIA_DIVULGACAO_IPCA = 10

SERIES = {
    "cdi": {"padrao": re.compile(r"\d{4}-\d{2}-\d{2}"), "formato": "%Y-%m-%d"},
    "ipca": {"padrao": re.compile(r"\d{4}-\d{2}"), "formato": "%Y-%m"},
}


def validar_observacao(serie, observacao):
    """Regra 2. Devolve None se a observação é válida, ou o motivo da rejeição."""
    if not isinstance(observacao, dict):
        return "observação não é um objeto"

    regra = SERIES[serie]
    referencia = observacao.get("referencia")
    if not isinstance(referencia, str) or not regra["padrao"].fullmatch(referencia):
        return f"referência fora do formato da série: {referencia!r}"
    try:
        datetime.strptime(referencia, regra["formato"])
    except ValueError:
        return f"referência não é uma data que existe: {referencia!r}"

    valor = observacao.get("valor")
    if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not math.isfinite(valor):
        return f"valor não é numérico: {valor!r}"

    unidade = observacao.get("unidade")
    if not isinstance(unidade, str) or not unidade.strip():
        return "unidade ausente"

    return None


def cdi_referencia_esperada(data_atual):
    """Regra 3. A referência esperada do CDI é a própria data da coleta."""
    return data_atual.isoformat()


def ipca_proxima_divulgacao(referencia):
    """Regra 4. Data esperada da divulgação do mês seguinte a `referencia` (AAAA-MM).

    O IPCA de maio chega em 10 de junho, então o de junho é esperado em 10 de julho.
    """
    ano, mes = (int(parte) for parte in referencia.split("-"))
    mes += 2
    ano += (mes - 1) // 12
    mes = (mes - 1) % 12 + 1
    return date(ano, mes, DIA_DIVULGACAO_IPCA)
