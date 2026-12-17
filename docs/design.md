# Design do painel

O painel mostra o último valor confiável do CDI e do IPCA para a equipe comercial. Aqui registro as regras que decidi, o caminho dos dados e as decisões de arquitetura.

## Regras decididas

São as cinco regras que estavam em aberto em `docs/requisitos.md`.

### 1. Registro repetido

- A chave de uma observação é **série + referência**.
- Se chega uma observação com a mesma chave, o mesmo valor e a mesma unidade, ela é repetida. Eu ignoro. Não vira uma segunda observação.
- Se chega a mesma chave com valor ou unidade diferente, é um **conflito**. O valor guardado não muda. O conflito fica registrado para alguém conferir.

No exemplo do dia 1, o CDI de 2026-06-10 chega duas vezes igual. Fica uma observação só.

### 2. Valor válido

Uma observação só é aceita se:

- a `referencia` está no formato da série: `AAAA-MM-DD` para CDI e `AAAA-MM` para IPCA, e é uma data que existe;
- o `valor` é numérico;
- a `unidade` está presente e não é vazia.

Uma observação inválida é rejeitada e registrada. Ela não muda nada do que já está guardado.

### 3. CDI atrasado

- A referência esperada do CDI em um dia de coleta é a data da própria coleta. No anexo, a coleta de 2026-06-10 traz a referência 2026-06-10.
- O CDI está **atrasado** quando a referência esperada no dia da coleta não chegou.
- Fica **atualizado** quando a última referência guardada é a esperada.

No dia 2, a referência esperada é 2026-06-11. Ela não chegou, então o CDI está atrasado. O painel continua mostrando 0,04% de 2026-06-10.

Simplificação: considero que todo dia de coleta simulada é dia útil. Um calendário de dias úteis fica para a versão real.

### 4. IPCA vigente

- O IPCA segue **vigente** até a data esperada da próxima divulgação.
- Depois dessa data, se a referência nova não chegou, o IPCA fica **atrasado**.
- A data esperada vem de um calendário de divulgação configurável. Na simulação, uso o dia 10 do mês seguinte, igual ao dia em que o IPCA de maio chegou.

No dia 2 (2026-06-11), a próxima divulgação esperada é 2026-07-10. O IPCA de maio de 2026 segue vigente.

### 5. Falha na coleta

- Uma falha da fonte (503, timeout, resposta que não dá para ler) é registrada como uma tentativa de coleta com erro.
- A falha não apaga nem sobrescreve o último valor válido.
- A série com falha segue as regras 3 e 4. No dia 2, o CDI aparece com o último valor válido e um aviso de atraso.

### Saída esperada no fim do dia 2

| Série | Último valor válido | Unidade | Referência | Status |
|---|---|---|---|---|
| CDI | 0,04 | % | 2026-06-10 | atrasado: esperada 2026-06-11, última coleta falhou (FONTE_INDISPONIVEL) |
| IPCA | 0,35 | % | 2026-05 | vigente: próxima divulgação esperada em 2026-07-10 |

## Caminho dos dados

```mermaid
flowchart LR
    F["Fonte<br/>API /v1/series"] -->|"HTTP"| C["Coleta<br/>agendada por série"]
    C -->|"tentativa ok ou erro"| A[("Armazenamento")]
    C -->|"observações recebidas"| V["Validação<br/>formato, repetido, conflito"]
    V -->|"observações novas"| A
    V -->|"rejeitadas e conflitos"| A
    A --> Q["Consulta<br/>último valor válido + status"]
    Q --> P["Painel<br/>equipe comercial"]

    subgraph A_detalhe["O que fica guardado"]
        O["observacoes<br/>chave: série + referência"]
        T["tentativas de coleta<br/>data, status HTTP, erro"]
        R["rejeitadas e conflitos"]
    end
    A -.- A_detalhe
```

| Etapa | Papel |
|---|---|
| Fonte | API externa com as observações. Pode falhar. Não confio que ela está sempre no ar. |
| Coleta | Chama a fonte no horário de cada série. Registra cada tentativa, com sucesso ou erro. Repete a chamada quando falha. |
| Validação | Aplica as regras 1 e 2. Separa observação nova, repetida, conflito e inválida. |
| Armazenamento | Guarda as observações aceitas, as tentativas de coleta, as rejeitadas e os conflitos. Nunca apaga uma observação válida. |
| Consulta | Lê o armazenamento e, para cada série, devolve o último valor válido, a unidade, a referência e o status (regras 3, 4 e 5). |
| Painel | Mostra o que a consulta devolve. Nunca chama a fonte. |

## Quando cada série é coletada

- **CDI:** uma vez por dia útil, depois do horário em que a fonte costuma publicar o valor do dia. O horário fica em configuração.
- **IPCA:** na data esperada de divulgação, conforme o calendário. Se o valor não chegou nesse dia, a coleta continua uma vez por dia até chegar.

No dia 2 do case, só o CDI tem coleta prevista. Isso bate com o anexo do PDF.

## Como a coleta é retomada depois de uma falha

1. A chamada falhou (por exemplo, 503). A coleta registra a tentativa com o erro.
2. Novas tentativas no mesmo dia, com espera crescente entre elas: 5, 15 e 45 minutos. Depois disso para de tentar naquele dia.
3. Se todas falharem, a série segue atrasada e é gerado um alerta para o time.
4. Na próxima execução, a coleta descobre quais datas de coleta ficaram sem sucesso desde a última referência guardada e chama a API uma vez para cada uma, porque o contrato só aceita um dataColeta por chamada. Assim um dia perdido é recuperado.
5. Repetir uma coleta é seguro. Se a fonte mandar de novo algo que já está guardado, a regra 1 trata como repetido.

## Decisões de arquitetura

### Decisão 1: o painel lê do armazenamento, não da fonte

- **Escolhi:** a coleta grava em um armazenamento próprio e o painel só lê desse armazenamento.
- **Descartei:** o painel chamar a API da fonte a cada acesso.
- **Por quê:** no dia 2 a fonte respondeu 503. Se o painel dependesse dela, ficaria sem CDI justo quando a equipe precisa. Lendo do armazenamento, o painel continua no ar e mostra o último valor válido com aviso de atraso. Também evita chamar a fonte a cada acesso.
- **O que perco:** o painel pode mostrar um valor antigo, e por isso o status de atraso é obrigatório; e passo a manter um armazenamento próprio.

### Decisão 2: o status é calculado na consulta, não gravado pela coleta

- **Escolhi:** a consulta calcula o status na hora, comparando a última referência guardada com a referência esperada para a data atual.
- **Descartei:** a coleta gravar um campo de status ("atualizado", "atrasado") depois de cada execução.
- **Por quê:** se a própria coleta parar de rodar, um status gravado ficaria "atualizado" para sempre. Calculando na consulta, o atraso aparece mesmo sem nenhuma execução da coleta. Isso cobre tanto a falha da fonte quanto a coleta que não rodou.
- **O que perco:** a consulta precisa conhecer a data atual e o calendário de cada série, então essa regra fica concentrada em um só lugar do código.
