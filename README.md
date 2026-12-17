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
```

`python -m unittest -v`:

```
test_falha_conserva_ultimo_cdi_com_atraso_e_ipca_segue_vigente (tests.test_painel.TestPainel.test_falha_conserva_ultimo_cdi_com_atraso_e_ipca_segue_vigente) ... ok
test_registro_repetido_nao_duplica_observacao (tests.test_painel.TestPainel.test_registro_repetido_nao_duplica_observacao) ... ok

----------------------------------------------------------------------
Ran 2 tests in 0.010s

OK
```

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
