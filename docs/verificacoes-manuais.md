# Verificações manuais

## Etapa 1: estrutura inicial

- **Autor do commit (ok):** rodei `git config user.name` e `git config user.email`. Saiu ArthurLeite-Dev, como eu esperava. O commit não tem linha de coautoria.
- **Arquivos fora do repositório (ok):** rodei `git status`. O CLAUDE.md e o PDF do case não aparecem.
- **Exemplos x anexo do PDF (ok):** abri os 3 JSON e comparei com a página 3. Valores, referências e unidades batem. O CDI tem o registro repetido duas vezes.
- **Código HTTP (problema):** o código só está no nome do arquivo (`_200`, `_503`). Ele não aparece no conteúdo. Ver etapa 1 no registro de IA.
