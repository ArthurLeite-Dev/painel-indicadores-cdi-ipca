# Painel de indicadores CDI e IPCA

Case técnico: um painel que mostra, para a equipe comercial, o último valor confiável do CDI e do IPCA, com unidade, referência e um status de atualização (atualizado, atrasado ou vigente).

## Pré-requisitos

- Python 3.7 ou mais novo. É a menor versão que o código suporta, porque usa `date.fromisoformat`. Testei no Python 3.14.
- Só a biblioteca padrão. Não há nada para instalar.

## Como rodar

A partir de uma cópia do repositório:

```
git clone https://github.com/ArthurLeite-Dev/painel-indicadores-cdi-ipca.git
cd painel-indicadores-cdi-ipca
python -m src.painel
python -m unittest -v
```

- `python -m src.painel` processa os exemplos da API dia por dia e mostra o painel no fim do dia 2.
- `python -m unittest -v` roda as duas verificações automatizadas.

No Windows, pode ser `py` no lugar de `python`.

Se o comando python não for encontrado, instale o Python em python.org e marque a opção Add Python to PATH na instalação.

## Saída esperada

`python -m src.painel`:

```
Dia 1 (2026-06-10)
  cdi_2026-06-10_200.json: 1 nova(s), 1 repetida(s) ignorada(s)
  ipca_2026-06-10_200.json: 1 nova(s), 0 repetida(s) ignorada(s)

Dia 2 (2026-06-11)
  cdi_2026-06-11_503.json: falha FONTE_INDISPONIVEL (HTTP 503), último valor mantido

Painel no fim de 2026-06-11
  Série  Valor  Unidade  Referência  Status
  CDI    0,04   %        2026-06-10  atrasado
  IPCA   0,35   %        2026-05     vigente

  CDI: referência esperada 2026-06-11 não chegou; última coleta falhou (FONTE_INDISPONIVEL)
  IPCA: próxima divulgação esperada em 2026-07-10

Para o cliente
  CDI: O último CDI disponível é 0,04% ao dia, de 10/06/2026. O dado de 11/06 ainda não foi publicado pela fonte.
  IPCA: O IPCA mais recente é 0,35%, referente a maio de 2026. O próximo deve ser divulgado em 10/07/2026.
```

`python -m unittest -v`:

```
test_frase_do_cdi_fala_do_atraso (tests.test_extras.TestExtras.test_frase_do_cdi_fala_do_atraso) ... ok
test_json_tem_as_duas_series (tests.test_extras.TestExtras.test_json_tem_as_duas_series) ... ok
test_pagina_mostra_as_duas_series (tests.test_extras.TestExtras.test_pagina_mostra_as_duas_series) ... ok
test_falha_conserva_ultimo_cdi_com_atraso_e_ipca_segue_vigente (tests.test_painel.TestPainel.test_falha_conserva_ultimo_cdi_com_atraso_e_ipca_segue_vigente) ... ok
test_registro_repetido_nao_duplica_observacao (tests.test_painel.TestPainel.test_registro_repetido_nao_duplica_observacao) ... ok

----------------------------------------------------------------------
Ran 5 tests in 0.010s

OK
```

## Como ler o painel

- Valor, unidade e referência: o último dado confiável de cada indicador e a que dia (CDI) ou mês (IPCA) ele se refere.
- atualizado: o dado esperado para hoje já chegou.
- atrasado: o dado esperado não chegou, por exemplo porque a fonte ficou fora do ar. O painel continua mostrando o último valor confiável, e a linha de baixo diz o motivo.
- vigente: o IPCA é mensal. O último valor continua valendo até a próxima divulgação, e a data dela aparece na linha de baixo.

## Estrutura do repositório

```
src/painel/   lógica: regras, processamento, armazenamento, consulta e o comando
exemplos/     as 3 respostas da API do anexo do PDF, usadas como entrada
tests/        as duas verificações automatizadas
docs/         documentos do case
```

## Onde encontrar

- Diagrama do caminho dos dados e decisões de arquitetura: [docs/design.md](docs/design.md)
- Proposta de infraestrutura, com diagrama: [docs/infraestrutura.md](docs/infraestrutura.md)
- Plano de deploy: [docs/deploy.md](docs/deploy.md)
- Registro de uso de IA: [docs/registro-ia.md](docs/registro-ia.md)
- Lista do que o PDF pede: [docs/requisitos.md](docs/requisitos.md)
- Verificações manuais de cada etapa: [docs/verificacoes-manuais.md](docs/verificacoes-manuais.md)

Planejei o trabalho antes de começar e usei IA durante o desenvolvimento; o registro está em docs/registro-ia.md.

## Extras desta branch

Esta branch tem extras além do que o case pede. Detalhes em [docs/iniciativa.md](docs/iniciativa.md).

```
python -m src.painel --html painel.html
python -m src.painel --json
```

- `--html painel.html` gera uma página com o painel, que abre direto no navegador.
- `--json` mostra só o resultado da consulta, em JSON.
- No Windows, dois cliques em `abrir_painel.bat` geram a página e abrem no navegador.
- O terminal e a página também mostram uma frase pronta para usar com o cliente.
- `python -m unittest -v` roda as duas verificações do case e mais três dos extras.
