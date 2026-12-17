"""Processa exemplos/ dia por dia e mostra o painel no fim do último dia.

Uso, na raiz do repositório: python -m src.painel
"""

import json
from datetime import date
from pathlib import Path

from . import Armazenamento, consultar, processar_resposta

PASTA_EXEMPLOS = Path(__file__).resolve().parents[2] / "exemplos"


def carregar_respostas_por_dia():
    por_dia = {}
    for caminho in sorted(PASTA_EXEMPLOS.glob("*.json")):
        resposta = json.loads(caminho.read_text(encoding="utf-8"))
        dia = resposta["requisicao"]["dataColeta"]
        por_dia.setdefault(dia, []).append((caminho.name, resposta))
    return dict(sorted(por_dia.items()))


def descrever_resumo(nome, resumo):
    if resumo["erro"]:
        return f"{nome}: falha {resumo['erro']} (HTTP {resumo['status']}), último valor mantido"
    partes = [f"{resumo['novas']} nova(s)", f"{resumo['repetidas']} repetida(s) ignorada(s)"]
    if resumo["conflitos"]:
        partes.append(f"{resumo['conflitos']} conflito(s)")
    if resumo["rejeitadas"]:
        partes.append(f"{resumo['rejeitadas']} rejeitada(s)")
    return f"{nome}: " + ", ".join(partes)


def formatar_valor(valor):
    return "-" if valor is None else str(valor).replace(".", ",")


def imprimir_painel(painel, data_atual):
    print(f"Painel no fim de {data_atual.isoformat()}")
    linhas = [("Série", "Valor", "Unidade", "Referência", "Status")]
    for serie, situacao in painel.items():
        linhas.append(
            (
                serie.upper(),
                formatar_valor(situacao["valor"]),
                situacao["unidade"] or "-",
                situacao["referencia"] or "-",
                situacao["status"],
            )
        )
    larguras = [max(len(linha[coluna]) for linha in linhas) for coluna in range(5)]
    for linha in linhas:
        celulas = [texto.ljust(largura) for texto, largura in zip(linha, larguras)]
        print("  " + "  ".join(celulas).rstrip())
    print()
    for serie, situacao in painel.items():
        print(f"  {serie.upper()}: {situacao['detalhe']}")


def main():
    armazenamento = Armazenamento()
    respostas_por_dia = carregar_respostas_por_dia()

    for numero, (dia, respostas) in enumerate(respostas_por_dia.items(), start=1):
        print(f"Dia {numero} ({dia})")
        for nome, resposta in respostas:
            resumo = processar_resposta(armazenamento, resposta)
            print("  " + descrever_resumo(nome, resumo))
        print()

    ultimo_dia = date.fromisoformat(max(respostas_por_dia))
    imprimir_painel(consultar(armazenamento, ultimo_dia), ultimo_dia)


if __name__ == "__main__":
    main()
