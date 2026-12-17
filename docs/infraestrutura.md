# Proposta de infraestrutura (AWS)

Escolhi a AWS e serviços gerenciados sem servidor. O volume é muito pequeno: uma coleta de CDI por dia útil e uma de IPCA por mês, mais as novas tentativas. Não faz sentido manter uma máquina ligada para isso.

Cada etapa do `docs/design.md` vira um serviço.

| Etapa do design | Serviço | O que faz |
|---|---|---|
| Agendamento | EventBridge Scheduler | Dispara a coleta do CDI todo dia útil e a do IPCA na data do calendário. |
| Coleta com novas tentativas | Step Functions | Chama a Lambda de coleta. Se falhar, tenta de novo depois de 5, 15 e 45 minutos. |
| Coleta e validação | Lambda `coleta` | Chama a API fonte, valida e grava. Reaproveita as regras de src/painel; o acesso ao DynamoDB e a chamada HTTP à fonte seriam código novo, mantendo a mesma interface do Armazenamento. |
| Armazenamento | DynamoDB | Tabela `observacoes` com chave série + referência. Tabela `coletas` com tentativas, rejeitadas e conflitos. |
| Consulta | API Gateway (HTTP API) + Lambda `consulta` | Lê o DynamoDB e calcula o status na hora. Reaproveita as regras de src/painel; o acesso ao DynamoDB e a chamada HTTP à fonte seriam código novo, mantendo a mesma interface do Armazenamento. |
| Painel | S3 + CloudFront | Página estática que chama a API de consulta. |
| Login da equipe | Cognito | Só quem está no grupo da equipe comercial vê o painel. |

## Diagrama

```mermaid
flowchart LR
    subgraph Agendamento
        EB["EventBridge Scheduler<br/>CDI: dia útil, fim do dia<br/>IPCA: data do calendário"]
    end

    subgraph Coleta
        SF["Step Functions<br/>novas tentativas em 5, 15 e 45 min"]
        LC["Lambda coleta<br/>valida, ignora repetido,<br/>registra falha"]
    end

    FONTE["API fonte<br/>/v1/series"]

    subgraph Dados
        DB[("DynamoDB<br/>observacoes: série + referência<br/>coletas: tentativas, rejeitadas, conflitos")]
    end

    subgraph Painel
        CF["CloudFront + S3<br/>página do painel"]
        AG["API Gateway<br/>exige login do Cognito"]
        LQ["Lambda consulta<br/>último valor + status"]
    end

    USR["Equipe comercial"]

    EB --> SF --> LC
    LC -->|"HTTP, dataColeta"| FONTE
    LC -->|"grava"| DB
    USR -->|"login Cognito"| CF
    CF --> AG --> LQ -->|"só leitura"| DB

    SEC["Secrets Manager<br/>credencial da fonte"] -.-> LC
    PAR["Parameter Store<br/>horários, calendário, URL da fonte"] -.-> LC
    PAR -.-> LQ
    LOG["CloudWatch<br/>logs, métricas, alarmes"] -.-> SNS["SNS<br/>e-mail para o time"]
    LC -.->|"logs"| LOG
    LQ -.->|"logs"| LOG
    SF -.->|"falha final"| LOG
```

O painel nunca chama a API fonte. Se a fonte cair, só a coleta é afetada, e o painel continua mostrando o último valor válido com o aviso de atraso.

## Acessos

- Cada Lambda tem um papel IAM próprio, só com o que precisa:
  - `coleta`: escrever no DynamoDB, ler o segredo da fonte e os parâmetros dela.
  - `consulta`: só ler o DynamoDB e os parâmetros. Não consegue gravar nada.
- A equipe comercial entra pelo Cognito. O API Gateway recusa chamada sem token válido.
- Ninguém da equipe acessa o console da AWS. Quem mantém o sistema entra pelo IAM Identity Center, com MFA.
- Homologação e produção ficam em contas AWS separadas, para um erro em homologação não tocar os dados de produção.

## Configurações e segredos

- **Parameter Store:** o que muda sem mudar código. URL da fonte, horário da coleta do CDI, calendário de divulgação do IPCA, intervalos das novas tentativas. Um prefixo por ambiente: `/painel/hml/...` e `/painel/prd/...`.
- **Secrets Manager:** só a credencial da API fonte, se a fonte real exigir. Nunca fica no código nem no repositório.
- **Infraestrutura como código:** tudo descrito em AWS SAM, no repositório. Assim homologação e produção sobem iguais.

## Diagnóstico de falhas

**Logs.** Cada execução da coleta grava uma linha em JSON no CloudWatch Logs com série, `dataColeta`, status HTTP da fonte, quantas observações foram novas, repetidas, conflito ou rejeitadas, e o erro, se houver.

**Métricas.** A Lambda `coleta` publica duas métricas separadas:

- `FalhaDaFonte`: a fonte respondeu erro (503, timeout) ou mandou uma resposta 200 com conteúdo que não conseguimos ler. O problema está fora do nosso código.
- `ErroInterno`: exceção no nosso código. O problema está do nosso lado.

Essa separação é o que permite distinguir falha da fonte de problema na versão publicada (ver plano de deploy).

**Alarmes**, todos mandando e-mail pelo SNS:

| Alarme | Quando dispara |
|---|---|
| Coleta esgotou as tentativas | A execução do Step Functions terminou em falha depois das 3 novas tentativas. |
| Erro interno | `ErroInterno` maior que zero. |
| Série atrasada | Uma verificação agendada chama a consulta e encontra status `atrasado`. Pega também o caso em que a coleta nem rodou. |
| Erro na consulta | A Lambda `consulta` ou o API Gateway devolvendo erro 5xx. |

## Custo inicial

Estimativa minha para um ambiente, na região de São Paulo (`sa-east-1`), com o volume do case: cerca de 25 coletas por mês, mais novas tentativas, e algumas dezenas de pessoas abrindo o painel por dia. Antes de aprovar, eu conferiria os valores na calculadora de preços da AWS.

| Serviço | Uso esperado | Custo por mês |
|---|---|---|
| Lambda, Step Functions, EventBridge Scheduler | Poucas centenas de execuções | Dentro da cota gratuita |
| DynamoDB sob demanda | Poucos KB e poucas mil leituras | Menos de US$ 1 |
| S3 + CloudFront | Uma página estática | Menos de US$ 1 |
| API Gateway HTTP API | Poucos milhares de chamadas | Menos de US$ 1 |
| Cognito | Algumas dezenas de usuários | Dentro da cota gratuita |
| Secrets Manager | 1 segredo | Cerca de US$ 0,40 |
| CloudWatch | Logs pequenos e 4 alarmes | Menos de US$ 1 |

Total estimado: **menos de US$ 5 por mês por ambiente**. Com homologação e produção, menos de US$ 10. O custo maior seria o tempo de configurar e manter, não os serviços.
