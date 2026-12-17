# Verificações manuais

## Etapa 1: estrutura inicial

- **Autor do commit (ok):** rodei `git config user.name` e `git config user.email`. Saiu ArthurLeite-Dev, como eu esperava. O commit não tem linha de coautoria.
- **Arquivos fora do repositório (ok):** rodei `git status`. O CLAUDE.md e o PDF do case não aparecem.
- **Exemplos x anexo do PDF (ok):** abri os 3 JSON e comparei com a página 3. Valores, referências e unidades batem. O CDI tem o registro repetido duas vezes.
- **Código HTTP (problema):** o código só está no nome do arquivo (`_200`, `_503`). Ele não aparece no conteúdo. Ver etapa 1 no registro de IA.

## Etapa 2: lista de requisitos

- **Cobertura do PDF (problema):** li o requisitos.md ao lado das 3 páginas do PDF. Os 6 entregáveis, os pesos, a entrega e o contrato da API estão completos. Faltou a frase de abertura da página 2, que diz que outra pessoa precisa entender as decisões, navegar pelo código e executar as verificações.
- **Contrato da API (ok):** endpoint, parâmetros e as 3 respostas batem com a página 3.
- **Regras a definir (problema):** estão listadas as regras de repetido, válido, atrasado e vigente. Faltou a regra do que fazer quando a coleta falha.

## Etapa 3: design

- **Item 1 do PDF (ok):** o design tem o caminho com coleta, validação, armazenamento e consulta, explica quando cada série atualiza e como a coleta é retomada, e justifica duas decisões.
- **Diagrama (ok):** abri o design.md no GitHub e o Mermaid renderizou.
- **Saída esperada x cenário (ok):** a tabela do fim do dia 2 bate com o PDF. CDI 0,04% de 2026-06-10 atrasado, IPCA 0,35% de 2026-05 vigente.
- **Retomada x contrato da API (problema):** o texto diz que a coleta pede todas as referências que faltam, mas a API só recebe um dataColeta por chamada.
- **Decisões (problema):** cada decisão mostra a alternativa descartada, mas não o que se perde com a escolha.

## Etapa 4: exemplos da API

- **Conteúdo x anexo (ok):** abri os 3 arquivos e comparei com a página 3 do PDF. Requisição, status e corpo batem, e o CDI de 2026-06-10 aparece duas vezes.
- **IPCA no dia 2 (ok):** não existe arquivo de IPCA para 2026-06-11. Isso está certo, porque o PDF diz que no dia 2 só o CDI tem coleta prevista.
- **Documentação da pasta (problema):** a pasta não explica o formato dos arquivos nem a regra de nomes.

## Etapa 5: verificações automatizadas

- **Testes x PDF (ok):** teste 1 cobre o registro repetido e teste 2 cobre a falha do dia 2 com CDI atrasado e IPCA vigente, como pede o item 2.
- **Falham antes da lógica (ok):** rodei `python -m unittest -v`. Os dois falham com ImportError, porque `src/painel` ainda está vazio.
- **Teste 1 (problema):** ele não confere que a entrada tinha duas observações iguais. Se o exemplo perder a linha repetida, o teste continua passando.

## Etapa 6: lógica

- **Testes (ok):** rodei `python -m unittest -v` na raiz. Os 2 testes passam.
- **Saída do fim do dia 2 (ok):** rodei `python -m src.painel`. O CDI aparece com 0,04 %, referência 2026-06-10, status atrasado e motivo FONTE_INDISPONIVEL. O IPCA aparece com 0,35 %, referência 2026-05, status vigente. Bate com a tabela de saída esperada do design.
- **Regras do design no código (ok):** conferi que repetido usa série + referência, que conflito não sobrescreve, que a falha não apaga o último valor e que o status é calculado na consulta.

## Etapa 7: infraestrutura

- **Item 4 do PDF (ok):** provedor, serviços de coleta, dados e painel, acessos, configurações, diagnóstico de falhas, custo inicial e diagrama.
- **Diagrama (ok):** abri no GitHub e o Mermaid renderizou.
- **Coerência com o design (problema):** o design trata resposta ilegível como falha da fonte, e a infraestrutura tratava como erro interno.
- **Reaproveitamento do código (problema):** o documento dizia que as Lambdas eram o código local, mas o armazenamento local é em memória e não há chamada HTTP.
- **Custo (atenção):** os valores são estimativa e precisam ser conferidos na calculadora da AWS.

## Etapa 8: deploy

- **Item 5 do PDF (ok):** sequência em homologação com preparar, publicar e verificar, critério para voltar à versão anterior e checagem que separa falha da fonte de problema na versão.
- **Volta à versão anterior (problema):** o alias só desfaz o código das Lambdas. Uma mudança no template, como tabela, parâmetro ou página do painel, não volta trocando o alias.
- **Checagem com exemplos (problema):** o plano não dizia como a Lambda recebe a resposta gravada no lugar da fonte.
- **Tabela da infraestrutura (problema):** a linha da consulta citava chamada HTTP à fonte, mas a consulta não chama a fonte.

## Etapa 9: troca para Google Cloud e README

- **Infraestrutura e deploy (ok):** os dois documentos não citam mais AWS e mantêm as decisões anteriores: painel só lê do armazenamento, FalhaDaFonte separada de ErroInterno, volta de versão e checagem com exemplos/.
- **Diagrama (ok):** abri o infraestrutura.md no GitHub e o Mermaid novo renderizou.
- **Premissa do IAP (resolvida):** a dúvida era se o IAP funciona direto no Cloud Run sem balanceador. Conferi na documentação do Google Cloud: está em GA desde março de 2026, sem balanceador e sem custo extra, com a condição de os usuários serem da mesma organização.
- **README (ok):** tem pré-requisitos, os comandos para rodar a solução e as verificações, a saída esperada e onde encontrar o diagrama, a infraestrutura, o deploy e o registro de IA, como pede a entrega do PDF.
