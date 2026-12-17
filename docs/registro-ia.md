# Registro de uso de IA

## Etapa 1: estrutura inicial
**O que pedi:** passei o PDF do case ao Claude Code e pedi só o esqueleto em Python, sem lógica, com pastas separadas para lógica, exemplos da API, testes e documentos.

**O que ele fez:** criou as pastas, colocou `__init__.py` (o Git não guarda pasta vazia) e já preencheu os 3 exemplos da API, o que foi além do que pedi. Também sugeriu um `.gitignore` para o cache do Python.

**O que revisei:** conferi cada exemplo com o anexo do PDF. O conteúdo estava certo, mas o código HTTP ficou só no nome do arquivo. O enunciado pede o corpo *e* o código HTTP como entrada, então o programa teria que adivinhar o status pelo nome.

**Decisão:** mantive a estrutura e aceitei o `.gitignore`. Recusei o formato dos exemplos: cada arquivo passa a guardar a requisição, o status e o corpo juntos.

**Como verifiquei:** git log e git status, comparação manual com o anexo (ver docs/verificacoes-manuais.md).
