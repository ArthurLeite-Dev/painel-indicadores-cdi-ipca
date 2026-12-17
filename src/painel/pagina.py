from datetime import date
from html import escape

from .formato import data_br, numero_br
from .frase import frase_para_cliente
from .regras import proxima_divulgacao_do_ipca, referencia_esperada_do_cdi

ESTILO = """
:root {
  --escuro: #1C1B18;
  --destaque: #B07A3E;
  --fundo: #F7F6F3;
  --borda: #E6E6E6;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: var(--fundo);
  color: var(--escuro);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
  line-height: 1.4;
}
header {
  background: var(--escuro);
  color: #FFFFFF;
  padding: 20px 32px;
  border-bottom: 3px solid var(--destaque);
}
header h1 { margin: 0; font-size: 22px; font-weight: 600; }
header p { margin: 4px 0 0; font-size: 14px; }
main { max-width: 900px; margin: 0 auto; padding: 24px 32px; }
.cartoes { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; }
.cartao { background: #FFFFFF; border: 1px solid var(--borda); padding: 20px; }
.topo { display: flex; justify-content: space-between; align-items: center; }
.topo h2 { margin: 0; font-size: 18px; }
.selo { font-size: 13px; padding: 2px 10px; border: 1px solid var(--escuro); }
.selo-atrasado { background: var(--destaque); border-color: var(--destaque); color: #FFFFFF; }
.valor { font-size: 32px; font-weight: 600; margin: 16px 0 4px; }
.unidade { font-size: 18px; font-weight: 400; }
.referencia { margin: 0 0 12px; }
.motivo { margin: 0; font-size: 14px; }
.cliente { margin: 16px 0 0; padding-left: 12px; border-left: 3px solid var(--destaque); }
.cliente span { display: block; font-size: 12px; color: var(--destaque); margin-bottom: 2px; }
.legenda { margin-top: 24px; font-size: 14px; }
.legenda h2 { font-size: 15px; color: var(--destaque); margin: 0 0 8px; }
.legenda ul { margin: 0; padding-left: 20px; }
.gerado { margin-top: 24px; font-size: 13px; }
"""

LEGENDA = [
    ("atualizado", "o dado esperado para hoje já chegou."),
    ("atrasado", "o dado esperado não chegou. O cartão mostra o último valor confiável e o motivo."),
    ("vigente", "o IPCA é mensal. O último valor continua valendo até a próxima divulgação."),
]


def gerar_pagina(painel, data_atual, gerado_em):
    cartoes = "\n".join(cartao(serie, situacao, data_atual) for serie, situacao in painel.items())
    legenda = "\n".join(
        f"<li><strong>{escape(status)}</strong>: {escape(texto)}</li>" for status, texto in LEGENDA
    )
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Painel de indicadores</title>
<style>{ESTILO}</style>
</head>
<body>
<header>
<h1>Painel de indicadores</h1>
<p>Situação no fim de {data_br(data_atual)}</p>
</header>
<main>
<section class="cartoes">
{cartoes}
</section>
<section class="legenda">
<h2>Como ler</h2>
<ul>
{legenda}
</ul>
</section>
<p class="gerado">Página gerada em {data_br(gerado_em)} às {gerado_em:%H:%M}.</p>
</main>
</body>
</html>
"""


def cartao(serie, situacao, data_atual):
    status = situacao["status"]
    classe_do_selo = "selo selo-" + status.replace(" ", "-")
    valor = numero_br(situacao["valor"])
    unidade = escape(situacao["unidade"] or "")
    referencia = escape(referencia_br(situacao["referencia"]))
    motivo = escape(motivo_simples(serie, situacao, data_atual))
    frase = escape(frase_para_cliente(serie, situacao, data_atual))
    return f"""<article class="cartao">
<div class="topo"><h2>{escape(serie.upper())}</h2><span class="{classe_do_selo}">{escape(status)}</span></div>
<p class="valor">{valor} <span class="unidade">{unidade}</span></p>
<p class="referencia">Referência: {referencia}</p>
<p class="motivo">{motivo}</p>
<p class="cliente"><span>Para o cliente</span>{frase}</p>
</article>"""


def referencia_br(referencia):
    if referencia is None:
        return "-"
    partes = referencia.split("-")
    return "/".join(reversed(partes))


def motivo_simples(serie, situacao, data_atual):
    # Texto para quem não programa, montado a partir do status e do detalhe da consulta.
    status = situacao["status"]
    if status == "sem dados":
        return "Ainda não há dado confiável."
    if status == "atualizado":
        return "O dado esperado para hoje já chegou."

    if serie == "cdi":
        esperada = data_br(date.fromisoformat(referencia_esperada_do_cdi(data_atual)))
        faltou = f"O dado de {esperada} não chegou"
    else:
        proxima = data_br(proxima_divulgacao_do_ipca(situacao["referencia"]))
        if status == "vigente":
            return f"Vale até a próxima divulgação, prevista para {proxima}."
        faltou = f"A divulgação prevista para {proxima} não chegou"

    detalhe = situacao["detalhe"]
    if "FONTE_INDISPONIVEL" in detalhe:
        texto = f"{faltou} porque a fonte estava fora do ar."
    elif "falhou" in detalhe:
        texto = f"{faltou} porque a coleta deu erro."
    elif "nenhuma coleta registrada" in detalhe:
        texto = f"{faltou} porque a coleta do dia não rodou."
    else:
        texto = f"{faltou}."
    if "conflito" in detalhe:
        texto += " A fonte mandou um valor diferente para um dado já guardado, e o primeiro foi mantido."
    return texto
