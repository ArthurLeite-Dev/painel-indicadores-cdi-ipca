# Requisitos do case

Lista do que o PDF do case pede, item por item.

## Objetivo

Uma equipe comercial consulta CDI e IPCA antes de conversar com clientes. Preciso propor a arquitetura do painel e implementar a lógica que determina o último valor confiável de cada indicador.

## Critério geral da entrega

Outra pessoa precisa conseguir entender as decisões, navegar pelo código e executar as verificações.

## Cenário

- O CDI tem referência diária.
- O IPCA tem referência mensal.
- No dia 2, a atualização do CDI já deveria ter ocorrido, mas a fonte falhou.
- O painel continuou disponível.
- No dia 2 ainda não se espera um novo IPCA.
- Os dados são fictícios e vêm da tabela abaixo e do contrato da API no anexo.

| Momento | Série | Referência | Valor | Resultado da coleta |
|---|---|---|---|---|
| Dia 1 | CDI diário | 10/06/2026 | 0,040% | Registro recebido |
| Dia 1 | CDI diário | 10/06/2026 | 0,040% | Mesmo registro recebido de novo |
| Dia 1 | IPCA mensal | Maio de 2026 | 0,35% | Registro recebido |
| Dia 2 | CDI diário | 11/06/2026 | — | Fonte indisponível |

## Entregáveis

### 1. System design de alto nível (30%)

- [ ] Desenhar o caminho da fonte até o painel.
- [ ] Mostrar as responsabilidades de coleta, validação, armazenamento e consulta.
- [ ] Explicar quando cada série é atualizada.
- [ ] Explicar como a coleta é retomada após falhas.
- [ ] Justificar duas decisões de arquitetura.

### 2. Implementação local (20%)

- [ ] Usar os exemplos do anexo como entradas locais.
- [ ] Identificar registros repetidos.
- [ ] Gerar a saída do fim do dia 2.
- [ ] Para cada série, mostrar: último valor válido, unidade, referência e status de atualização.
- [ ] A saída pode ser no terminal.
- [ ] Verificação automatizada 1: o registro repetido não duplica a observação.
- [ ] Verificação automatizada 2: a falha conserva o último CDI válido com aviso de atraso, e o IPCA segue vigente.
- [ ] Asserções simples são suficientes.

### 3. Organização do repositório (10%)

- [ ] Repositório próprio.
- [ ] Linguagem livre, organização proporcional ao tamanho da solução.
- [ ] Deixar claro onde ficam a lógica, os exemplos da API, as verificações e os documentos.
- [ ] README com pré-requisitos.
- [ ] README com comandos para rodar a solução e as verificações a partir de uma cópia do repositório.
- [ ] Histórico Git com etapas coerentes do trabalho.

### 4. Proposta de infraestrutura (15%)

- [ ] Escolher um provedor.
- [ ] Indicar os serviços que executam a coleta, armazenam os dados e hospedam o painel.
- [ ] Explicar como tratar acessos.
- [ ] Explicar como tratar configurações.
- [ ] Explicar como diagnosticar falhas.
- [ ] Estimar o custo inicial.
- [ ] Formato: diagrama anotado ou lista curta.

### 5. Planejamento de deploy (15%)

- [ ] Sequência de publicação em homologação.
- [ ] O que preparar, o que publicar e o que verificar.
- [ ] Quando voltar à versão anterior.
- [ ] Uma checagem que ajude a distinguir falha da fonte de problema na versão publicada.

### 6. Uso de IA (10%)

- [ ] Registrar um episódio de uso de IA.
- [ ] Incluir o contexto dado, a sugestão recebida, a decisão tomada e como verifiquei com o código ou com o cenário.

## Entrega

- [ ] Enviar o link do repositório com acesso para avaliação.
- [ ] O README deve indicar onde estão o diagrama, a proposta de infraestrutura, o plano de deploy e o registro de IA.
- Tempo sugerido: 2 a 3 horas.
- A execução exigida é local.

## Contrato da API fonte (anexo)

API fictícia. Os corpos de resposta e os códigos HTTP são as entradas locais do programa. As datas da tabela são os dias da coleta simulada.

`GET /v1/series/{indicador}/observacoes`

- `indicador` (path, obrigatório): `cdi` ou `ipca`.
- `dataColeta` (query, obrigatório): formato `AAAA-MM-DD`, identifica a coleta simulada.
- Respostas em `application/json`.

**200, CDI com uma observação repetida**

`GET /v1/series/cdi/observacoes?dataColeta=2026-06-10`

```json
[
  {"referencia":"2026-06-10","valor":0.04,"unidade":"%"},
  {"referencia":"2026-06-10","valor":0.04,"unidade":"%"}
]
```

**200, IPCA com referência mensal**

`GET /v1/series/ipca/observacoes?dataColeta=2026-06-10`

```json
[
  {"referencia":"2026-05","valor":0.35,"unidade":"%"}
]
```

**503, fonte temporariamente indisponível**

`GET /v1/series/cdi/observacoes?dataColeta=2026-06-11`

```json
{"codigo":"FONTE_INDISPONIVEL","mensagem":"Tente novamente mais tarde."}
```

Campos de uma observação:

- `referencia`: texto, `AAAA-MM-DD` para CDI e `AAAA-MM` para IPCA.
- `valor`: numérico, já na unidade indicada.
- `unidade`: unidade do valor.

No dia 2, somente o CDI tem coleta prevista.

## Regras a definir no design

O PDF não define estas regras. Preciso decidir cada uma e registrar a decisão.

1. **O que identifica um registro repetido.** No exemplo, as duas observações do CDI têm a mesma referência, o mesmo valor e a mesma unidade. Falta decidir se a chave é só série + referência ou série + referência + valor + unidade, e o que fazer se chegar a mesma referência com valor diferente.
2. **O que é um valor válido.** Falta decidir o que uma observação precisa ter para ser aceita: formato da referência de acordo com a série, valor numérico, unidade preenchida. Também o que fazer com uma observação inválida.
3. **Quando o CDI está atrasado.** No dia 2 já se esperava o CDI de 11/06/2026 e a coleta deu 503. Falta decidir a regra geral: comparar a última referência guardada com a referência esperada para a data da coleta.
4. **Quando o IPCA está vigente.** No dia 2 não se espera um novo IPCA, e o de maio de 2026 continua valendo. Falta decidir até quando uma referência mensal continua vigente antes de virar atraso.
5. **O que acontece quando a coleta falha.** No dia 2 a fonte respondeu 503. Falta decidir como a falha fica registrada sem apagar nem sobrescrever o último valor válido, e como a coleta é retomada depois.
