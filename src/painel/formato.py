def numero_br(valor):
    return "-" if valor is None else str(valor).replace(".", ",")


def data_br(data):
    return data.strftime("%d/%m/%Y")
