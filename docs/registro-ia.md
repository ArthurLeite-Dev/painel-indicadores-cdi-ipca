# Registro de uso de IA

## Episódio principal

O PDF pede um episódio. Escolhi este porque mostra uma sugestão da IA que contradizia uma decisão minha e que conferi contra o código.

**Contexto dado:** pedi ao Claude Code uma proposta de infraestrutura na AWS a partir do docs/design.md, com diagnóstico de falhas que separasse problema da fonte de problema na versão publicada.

**Sugestão recebida:** separar duas métricas, FalhaDaFonte e ErroInterno, e classificar uma resposta 200 com conteúdo ilegível como ErroInterno. O argumento era que isso costuma ser bug de leitura depois de um deploy.

**Decisão tomada:** aceitei as duas métricas, mas recusei a classificação. A regra 5 do design diz que uma resposta que não dá para ler é falha da fonte. Um bug de leitura no nosso código vira exceção, e exceção já conta como ErroInterno. Mudei a resposta ilegível para FalhaDaFonte.

**Como verifiquei:** abri src/painel/processamento.py. A função erro_da_resposta já trata uma resposta 200 que não é lista como RESPOSTA_INVALIDA e registra como falha da coleta, sem tocar no último valor. A infraestrutura passou a seguir o mesmo critério do código e do design. Rodei os testes de novo e continuaram passando.

Depois troquei o provedor da proposta para Google Cloud (ver etapa 9). A separação entre FalhaDaFonte e ErroInterno e este critério continuaram iguais.

Abaixo fica o diário de cada etapa.

## Etapa 1: estrutura inicial
**O que pedi:** passei o PDF do case ao Claude Code e pedi só o esqueleto em Python, sem lógica, com pastas separadas para lógica, exemplos da API, testes e documentos.

**O que ele fez:** criou as pastas, colocou `__init__.py` (o Git não guarda pasta vazia) e já preencheu os 3 exemplos da API, o que foi além do que pedi. Também sugeriu um `.gitignore` para o cache do Python.

**O que revisei:** conferi cada exemplo com o anexo do PDF. O conteúdo estava certo, mas o código HTTP ficou só no nome do arquivo. O enunciado pede o corpo *e* o código HTTP como entrada, então o programa teria que adivinhar o status pelo nome.

**Decisão:** mantive a estrutura e aceitei o `.gitignore`. Recusei o formato dos exemplos: cada arquivo passa a guardar a requisição, o status e o corpo juntos.

**Como verifiquei:** git log e git status, comparação manual com o anexo (ver docs/verificacoes-manuais.md).

## Etapa 2: lista de requisitos
**O que pedi:** uma lista de tudo que o PDF pede, item por item, com uma seção das regras que o PDF não define. Pedi para listar as regras sem decidir nenhuma.

**O que ele fez:** organizou a lista na ordem do PDF e transformou cada exigência em um item marcável. Copiou o contrato da API e listou quatro regras em aberto.

**O que revisei:** comparei com o PDF página por página. A lista estava quase completa, mas faltava o critério geral da página 2. Nas regras, faltava a mais importante para o caso: uma falha da fonte não pode apagar o último valor bom.

**Decisão:** mantive o formato de checklist, porque vou usá-lo na conferência final. Acrescentei o critério e a quinta regra.

**Como verifiquei:** leitura lado a lado com o PDF (ver docs/verificacoes-manuais.md).

## Etapa 3: design
**O que pedi:** defini as cinco regras (repetido, válido, atrasado, vigente e falha) e pedi um documento com o caminho dos dados, quando cada série atualiza, como a coleta retoma, duas decisões justificadas e um diagrama.

**O que ele fez:** escreveu as regras com exemplos do cenário e uma tabela com a saída esperada do dia 2. Desenhou o diagrama e propôs as duas decisões: o painel lê do armazenamento, e o status é calculado na consulta. Escolheu sozinho alguns detalhes, como a data da próxima divulgação do IPCA e o intervalo entre tentativas, e avisou quais eram.

**O que revisei:** conferi a retomada contra o contrato da API. Ele escreveu que a coleta pede todas as referências que faltam, mas a API só aceita uma data de coleta por chamada. Também notei que as decisões não diziam o custo de cada escolha.

**Decisão:** aceitei as regras e as duas decisões. Corrigi a retomada para chamar a API uma vez para cada data pendente e acrescentei o custo de cada decisão.

**Como verifiquei:** comparei o design com a página 3 do PDF (contrato) e conferi que a saída esperada bate com o cenário da página 1.

## Etapa 4: exemplos da API
**O que pedi:** conferir os 3 exemplos contra o anexo do PDF, sem mudar nada.

**O que ele fez:** mostrou os arquivos e escreveu um script que compara cada campo com os valores do anexo. Disse que os três batem.

**O que revisei:** o script comparava os arquivos com valores que a própria IA tinha lido do PDF. Isso não é uma conferência independente, então não aceitei como prova e comparei eu mesmo com a página 3.

**Decisão:** mantive os arquivos como estão e acrescentei um README na pasta explicando o formato.

**Como verifiquei:** comparação manual com o anexo (ver docs/verificacoes-manuais.md).

## Etapa 5: verificações automatizadas
**O que pedi:** as duas verificações do PDF com unittest, usando os exemplos como entrada, antes de existir a lógica.

**O que ele fez:** escreveu os dois testes e definiu os nomes da interface que a lógica vai ter que seguir: `Armazenamento`, `processar_resposta` e `consultar`. Rodou e mostrou os dois falhando.

**O que revisei:** li cada asserção. O teste 1 só olhava o resultado final e não a entrada. Ele passaria mesmo se o exemplo não tivesse o registro repetido.

**Decisão:** aceitei a interface e o teste 2. No teste 1, acrescentei uma checagem da entrada e um reprocessamento do dia 1, para provar também que repetir a coleta não duplica nada (regra do design).

**Como verifiquei:** rodei os testes e conferi que continuam falhando só pela falta da lógica.

## Etapa 6: lógica
**O que pedi:** a lógica seguindo o design e a interface dos testes, com uma saída no terminal. Depois pedi uma revisão para o código ficar mais fácil de ler, com funções curtas e comentários só onde explicam uma regra.

**O que ele fez:** separou o código em regras, processamento, armazenamento e consulta. Na revisão, quebrou a validação em uma função por campo e tirou abstrações que não ajudavam. Comparou a saída antes e depois da revisão com um script de casos extras (conflito, erro 500, data inválida, virada de ano).

**O que revisei:** rodei os testes e o comando eu mesmo e conferi a saída contra o design. Li cada arquivo procurando as cinco regras.

**Decisão:** aceitei o código. Não transformei os casos extras em testes, porque o PDF pede duas verificações e quero manter o escopo pedido.

**Como verifiquei:** testes e saída do terminal rodados por mim (ver docs/verificacoes-manuais.md).

## Etapa 7: infraestrutura
**O que pedi:** uma proposta curta na AWS cobrindo os pontos do item 4, com cada parte do design mapeada para um serviço.

**O que ele fez:** propôs serviços sem servidor (Scheduler, Step Functions, Lambda, DynamoDB, S3 com CloudFront, API Gateway e Cognito), separou as métricas FalhaDaFonte e ErroInterno e estimou o custo em menos de US$ 5 por mês por ambiente. Avisou que os preços não foram consultados.

**O que revisei:** comparei com o design. Ele classificou uma resposta 200 ilegível como erro interno, o contrário da regra 5 do design. Também dizia que as Lambdas eram o código local, sem considerar que o armazenamento local é em memória.

**Decisão:** aceitei a arquitetura. Corrigi a classificação para seguir o design e deixei claro o que é reaproveitado e o que seria código novo. Mantive o custo marcado como estimativa.

**Como verifiquei:** leitura lado a lado com docs/design.md e com src/painel.

## Etapa 8: deploy
**O que pedi:** o plano de publicação em homologação, com critério de volta e a checagem que separa falha da fonte de problema na versão, usando os exemplos gravados.

**O que ele fez:** montou os passos e acrescentou por conta própria três coisas: anotar a versão no ar antes do deploy, usar um alias para voltar sem novo deploy e rodar a checagem num armazenamento separado. Também apontou um erro na frase que eu tinha pedido para a infraestrutura.

**O que revisei:** a volta pelo alias só cobre o código. Uma mudança de infraestrutura não voltaria. E a checagem não dizia como a resposta gravada chega na Lambda.

**Decisão:** aceitei os três acréscimos e a correção que ele apontou. Completei o plano com a volta de infraestrutura e o evento de teste.

**Como verifiquei:** li o plano contra docs/infraestrutura.md e o item 5 do PDF.

## Etapa 9: troca para Google Cloud e README
**O que pedi:** trocar a proposta de AWS para Google Cloud, porque na entrevista a empresa comentou que usa Google Cloud, mantendo todas as decisões já tomadas. Também pedi o README completo, com os comandos testados.

**O que ele fez:** refez a infraestrutura e o deploy com Cloud Scheduler, Workflows, Cloud Run, Firestore e IAP. Escreveu o README depois de clonar o repositório numa pasta temporária e rodar os dois comandos. Corrigiu a versão mínima do Python que eu tinha sugerido (3.9) para 3.7, porque o código só depende de date.fromisoformat. Apontou uma dúvida de custo sobre o IAP e o fato de o episódio principal ainda falar em AWS.

**O que revisei:** conferi a premissa do IAP na documentação oficial e ela se confirmou, então troquei o aviso por um fato. Conferi que o README aponta para arquivos que existem.

**Decisão:** aceitei a troca, a versão 3.7 e o cuidado com o Terraform depois de voltar o tráfego. Acrescentei uma nota no episódio principal sobre a troca de provedor.

**Como verifiquei:** documentação do Google Cloud sobre IAP no Cloud Run e os dois comandos do README rodados de novo.

## Etapa 10: branch de iniciativa
**O que pedi:** numa branch separada da entrega, quatro extras para a equipe comercial: uma página HTML do painel nas cores da 3A Riva, um atalho de dois cliques no Windows, uma frase pronta para usar com o cliente e uma saída em JSON. Sem mudar a lógica de src/painel nem os dois testes do case, com uma verificação simples para cada extra.

**O que ele fez:** criou a página (src/painel/pagina.py), o atalho abrir_painel.bat, a frase (src/painel/frase.py) e a opção --json, cada um em um commit. A frase usa as regras que já existiam para saber a data esperada do CDI e a próxima divulgação do IPCA. Acrescentou três testes em tests/test_extras.py, o docs/iniciativa.md e a seção de extras no README. Por conta própria, acrescentou um .gitattributes para o .bat manter fim de linha do Windows, e atualizou a saída esperada do README desta branch, que passou a ter a frase e 5 testes. Testou o atalho com e sem Python no PATH e conferiu a página numa captura de tela.

**O que revisei:** Rodei a página e conferi os valores com o terminal: CDI 0,04% de 10/06/2026 atrasado e IPCA 0,35% de 05/2026 vigente. Achei as datas em formato técnico e o código FONTE_INDISPONIVEL difícil para quem não programa, e pedi para trocar por datas no formato brasileiro e texto simples.

**Decisão:** deixar os extras fora da main, porque não fazem parte do que o case pede. A main só ganha uma seção no README apontando para esta branch.

**Como verifiquei:** os 5 testes passam nesta branch e os 2 testes do case continuam passando na main. A conferência visual da página e do atalho fica para a minha revisão.
