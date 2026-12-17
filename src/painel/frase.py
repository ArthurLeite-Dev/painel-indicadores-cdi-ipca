from datetime import date

from .formato import data_br, numero_br
from .regras import proxima_divulgacao_do_ipca, referencia_esperada_do_cdi

MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]


def frase_para_cliente(serie, situacao, data_atual):
    if situacao["valor"] is None:
        return f"Ainda não há um valor confiável do {serie.upper()} para informar."
    if serie == "cdi":
        return frase_do_cdi(situacao, data_atual)
    return frase_do_ipca(situacao)


def frase_do_cdi(situacao, data_atual):
    valor = numero_br(situacao["valor"]) + situacao["unidade"]
    referencia = data_br(date.fromisoformat(situacao["referencia"]))
    if situacao["status"] == "atualizado":
        return f"O CDI de {referencia} é {valor} ao dia."
    esperada = date.fromisoformat(referencia_esperada_do_cdi(data_atual))
    return (
        f"O último CDI disponível é {valor} ao dia, de {referencia}. "
        f"O dado de {esperada:%d/%m} ainda não foi publicado pela fonte."
    )


def frase_do_ipca(situacao):
    valor = numero_br(situacao["valor"]) + situacao["unidade"]
    ano, mes = (int(parte) for parte in situacao["referencia"].split("-"))
    proxima = data_br(proxima_divulgacao_do_ipca(situacao["referencia"]))
    inicio = f"O IPCA mais recente é {valor}, referente a {MESES[mes - 1]} de {ano}."
    if situacao["status"] == "vigente":
        return f"{inicio} O próximo deve ser divulgado em {proxima}."
    return f"{inicio} A divulgação seguinte, prevista para {proxima}, ainda não chegou."
