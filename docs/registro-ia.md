# Registro de uso de IA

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
