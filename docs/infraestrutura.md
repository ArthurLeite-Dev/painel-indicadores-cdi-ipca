# Proposta de infraestrutura (Google Cloud)

Escolhi o Google Cloud, que é o provedor que a empresa usa, com serviços gerenciados sem servidor na região de São Paulo (`southamerica-east1`). O volume é muito pequeno: uma coleta de CDI por dia útil e uma de IPCA por mês, mais as novas tentativas. Não faz sentido manter uma máquina ligada para isso.

Cada etapa do `docs/design.md` vira um serviço.

| Etapa do design | Serviço | O que faz |
|---|---|---|
| Agendamento | Cloud Scheduler | Dispara a coleta do CDI todo dia útil e a do IPCA na data do calendário. |
| Coleta com novas tentativas | Workflows | Chama a função de coleta. Se falhar, tenta de novo depois de 5, 15 e 45 minutos. |
| Coleta e validação | Cloud Run functions (função `coleta`) | Chama a API fonte, valida e grava. Aceita, num evento de teste, uma resposta pronta no formato de `exemplos/`. Reaproveita as regras de src/painel; o acesso ao Firestore e a chamada HTTP à fonte seriam código novo, mantendo a mesma interface do Armazenamento. |
| Armazenamento | Firestore | Coleção `observacoes`, com o documento identificado por série + referência (por exemplo `cdi_2026-06-10`). Coleção `coletas`, com tentativas, rejeitadas e conflitos. |
| Consulta e painel | Cloud Run (serviço `painel`) | Serve a página e a consulta. Lê o Firestore e calcula o status na hora. Só tem permissão de leitura. Reaproveita as regras de src/painel; o acesso ao Firestore seria código novo, mantendo a mesma interface do Armazenamento. |
| Login da equipe | Identity-Aware Proxy (IAP) | Fica na frente do Cloud Run. Só quem está no grupo da equipe comercial abre o painel. |

## Diagrama

```mermaid
flowchart LR
    subgraph Agendamento
        SCH["Cloud Scheduler<br/>CDI: dia útil, fim do dia<br/>IPCA: data do calendário"]
    end

    subgraph Coleta
        WF["Workflows<br/>novas tentativas em 5, 15 e 45 min"]
        FC["Cloud Run functions: coleta<br/>valida, ignora repetido,<br/>registra falha"]
    end

    FONTE["API fonte<br/>/v1/series"]

    subgraph Dados
        FS[("Firestore<br/>observacoes: série + referência<br/>coletas: tentativas, rejeitadas, conflitos")]
    end

    subgraph Painel
        IAP["Identity-Aware Proxy<br/>login da equipe"]
        CR["Cloud Run: painel<br/>página + consulta<br/>último valor + status"]
    end

    USR["Equipe comercial"]

    SCH --> WF --> FC
    FC -->|"HTTP, dataColeta"| FONTE
    FC -->|"grava"| FS
    USR --> IAP --> CR -->|"só leitura"| FS

    SEC["Secret Manager<br/>credencial da fonte"] -.-> FC
    ENV["Variáveis de ambiente por ambiente<br/>horários, calendário, URL da fonte"] -.-> FC
    ENV -.-> CR
    LOG["Cloud Logging + Cloud Monitoring<br/>logs JSON, métricas, alertas"] -.-> MAIL["E-mail para o time"]
    FC -.->|"logs"| LOG
    CR -.->|"logs"| LOG
    WF -.->|"falha final"| LOG
```

O painel nunca chama a API fonte. Se a fonte cair, só a coleta é afetada, e o painel continua mostrando o último valor válido com o aviso de atraso.

## Acessos

- Cada componente roda com uma conta de serviço própria, só com o que precisa:
  - Cloud Scheduler: iniciar o Workflows.
  - Workflows: chamar a função `coleta`.
  - `coleta`: gravar no Firestore e ler o segredo da fonte.
  - `painel`: só ler o Firestore. Não consegue gravar nada.
- A equipe comercial entra pelo IAP com a conta Google da empresa. Quem não está no grupo autorizado não chega ao Cloud Run.
- Quem mantém o sistema entra com a conta Google da empresa, com verificação em duas etapas, e só tem papéis no projeto em que trabalha.
- Homologação e produção ficam em projetos separados do Google Cloud, para um erro em homologação não tocar os dados de produção.

## Configurações e segredos

- **Variáveis de ambiente:** o que muda sem mudar código. URL da fonte, horário da coleta do CDI, calendário de divulgação do IPCA, intervalos das novas tentativas. Cada ambiente tem os seus valores, definidos no Terraform (`hml.tfvars` e `prd.tfvars`).
- **Secret Manager:** só a credencial da API fonte, se a fonte real exigir. Nunca fica no código nem no repositório.
- **Infraestrutura como código:** tudo descrito em Terraform, no repositório. Assim homologação e produção sobem iguais.

## Diagnóstico de falhas

**Logs.** Cada execução da coleta grava uma linha em JSON no Cloud Logging com série, `dataColeta`, status HTTP da fonte, quantas observações foram novas, repetidas, conflito ou rejeitadas, e o erro, se houver.

**Métricas.** Duas métricas baseadas em log, separadas:

- `FalhaDaFonte`: a fonte respondeu erro (503, timeout) ou mandou uma resposta 200 com conteúdo que não conseguimos ler. O problema está fora do nosso código.
- `ErroInterno`: exceção no nosso código. O problema está do nosso lado.

Essa separação é o que permite distinguir falha da fonte de problema na versão publicada (ver plano de deploy).

**Alertas** no Cloud Monitoring, todos mandando e-mail:

| Alerta | Quando dispara |
|---|---|
| Coleta esgotou as tentativas | A execução do Workflows terminou em falha depois das 3 novas tentativas. |
| Erro interno | `ErroInterno` maior que zero. |
| Série atrasada | Uma verificação agendada chama a consulta e encontra status `atrasado`. Pega também o caso em que a coleta nem rodou. |
| Erro na consulta | O serviço `painel` devolvendo erro 5xx. |

## Custo inicial

Estimativa minha para um ambiente, em `southamerica-east1`, com o volume do case: cerca de 25 coletas por mês, mais novas tentativas, e algumas dezenas de pessoas abrindo o painel por dia. Não consultei a tabela de preços atual. Antes de aprovar, eu conferiria os valores na calculadora de preços do Google Cloud.

| Serviço | Uso esperado | Custo por mês |
|---|---|---|
| Cloud Run e Cloud Run functions | Poucas centenas de execuções e alguns milhares de acessos | Dentro da cota gratuita |
| Workflows | Poucas centenas de passos | Dentro da cota gratuita |
| Cloud Scheduler | 3 jobs: CDI, IPCA e verificação de atraso | De US$ 0 a US$ 0,30 |
| Firestore | Poucos KB e poucas mil leituras | Dentro da cota gratuita |
| Secret Manager | 1 segredo | Centavos |
| Cloud Logging e Cloud Monitoring | Logs pequenos, 2 métricas e 4 alertas | De US$ 0 a US$ 2 |
| Artifact Registry | Imagens das versões publicadas | Menos de US$ 1 |

Faixa estimada: **de US$ 0 a US$ 5 por mês por ambiente**. Com homologação e produção, até US$ 10.

O IAP fica ligado direto no Cloud Run, sem balanceador de carga. Esse modo está em GA desde março de 2026 e não tem custo extra. A condição é que os usuários sejam da mesma organização do Google, o que vale para a equipe comercial.
