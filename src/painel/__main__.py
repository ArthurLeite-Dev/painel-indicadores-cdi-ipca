"""Processa exemplos/ dia por dia e mostra o painel no fim do último dia.

Uso, na raiz do repositório:
  python -m src.painel                       saída no terminal
  python -m src.painel --html painel.html    também gera a página HTML
  python -m src.painel --json                só o resultado da consulta, em JSON
"""

import argparse
import json
from datetime import date, datetime
from pathlib import Path

from . import Armazenamento, consultar, processar_resposta
from .formato import numero_br
from .frase import frase_para_cliente
from .pagina import gerar_pagina

PASTA_EXEMPLOS = Path(__file__).resolve().parents[2] / "exemplos"


def carregar_respostas_por_dia():
    por_dia = {}
    for caminho in sorted(PASTA_EXEMPLOS.glob("*.json")):
        resposta = json.loads(caminho.read_text(encoding="utf-8"))
        dia = resposta["requisicao"]["dataColeta"]
        por_dia.setdefault(dia, []).append((caminho.name, resposta))
    return dict(sorted(por_dia.items()))


def processar_exemplos():
    """Devolve o painel no fim do último dia, esse dia e as linhas do processamento."""
    armazenamento = Armazenamento()
    respostas_por_dia = carregar_respostas_por_dia()
    linhas = []

    for numero, (dia, respostas) in enumerate(respostas_por_dia.items(), start=1):
        linhas.append(f"Dia {numero} ({dia})")
        for nome, resposta in respostas:
            resumo = processar_resposta(armazenamento, resposta)
            linhas.append("  " + descrever_resumo(nome, resumo))
        linhas.append("")

    ultimo_dia = date.fromisoformat(max(respostas_por_dia))
    return consultar(armazenamento, ultimo_dia), ultimo_dia, linhas


def descrever_resumo(nome, resumo):
    if resumo["erro"]:
        return f"{nome}: falha {resumo['erro']} (HTTP {resumo['status']}), último valor mantido"
    partes = [f"{resumo['novas']} nova(s)", f"{resumo['repetidas']} repetida(s) ignorada(s)"]
    if resumo["conflitos"]:
        partes.append(f"{resumo['conflitos']} conflito(s)")
    if resumo["rejeitadas"]:
        partes.append(f"{resumo['rejeitadas']} rejeitada(s)")
    return f"{nome}: " + ", ".join(partes)


def imprimir_painel(painel, data_atual):
    print(f"Painel no fim de {data_atual.isoformat()}")
    linhas = [("Série", "Valor", "Unidade", "Referência", "Status")]
    for serie, situacao in painel.items():
        linhas.append(
            (
                serie.upper(),
                numero_br(situacao["valor"]),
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
    print()
    print("Para o cliente")
    for serie, situacao in painel.items():
        print(f"  {serie.upper()}: {frase_para_cliente(serie, situacao, data_atual)}")


def ler_opcoes(argumentos):
    leitor = argparse.ArgumentParser(
        prog="python -m src.painel",
        description="Mostra o painel de CDI e IPCA a partir dos exemplos da API.",
    )
    leitor.add_argument("--html", metavar="ARQUIVO", help="também gera uma página HTML neste arquivo")
    leitor.add_argument("--json", action="store_true", help="mostra só o resultado da consulta, em JSON")
    return leitor.parse_args(argumentos)


def main(argumentos=None):
    opcoes = ler_opcoes(argumentos)
    painel, ultimo_dia, linhas = processar_exemplos()

    if opcoes.json:
        print(json.dumps(painel, ensure_ascii=False, indent=2))
    else:
        for linha in linhas:
            print(linha)
        imprimir_painel(painel, ultimo_dia)

    if opcoes.html:
        caminho = Path(opcoes.html)
        caminho.write_text(gerar_pagina(painel, ultimo_dia, datetime.now()), encoding="utf-8")
        if not opcoes.json:
            print()
            print(f"Página gerada em {caminho}")


if __name__ == "__main__":
    main()
