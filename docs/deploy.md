# Plano de deploy em homologação

Usa a infraestrutura de `docs/infraestrutura.md`: AWS SAM, Lambdas `coleta` e `consulta`, Parameter Store e as métricas `FalhaDaFonte` e `ErroInterno`.

## 1. Preparar

- Testes locais passando: `python -m unittest -v`.
- Template válido: `sam validate`.
- Parâmetros de homologação conferidos no Parameter Store, em `/painel/hml/...`: URL da fonte, horário da coleta do CDI, calendário do IPCA e intervalos das novas tentativas.
- Anotar a versão das Lambdas que está no ar antes do deploy. É para ela que eu volto se der errado.

## 2. Publicar

- `sam deploy` na conta de homologação.
- Cada deploy publica uma versão nova das Lambdas `coleta` e `consulta`, e um alias (`hml`) passa a apontar para ela. O agendamento e o API Gateway chamam sempre o alias, nunca a versão direto.
- Assim, voltar à versão anterior é só apontar o alias para a versão anotada no passo 1. Não precisa de um deploy novo.

## 3. Verificar

- **Coleta:** disparar a coleta manualmente com uma `dataColeta` conhecida e conferir no log que ela terminou sem `ErroInterno`.
- **Consulta:** chamar a API de consulta e conferir que ela devolve valor, unidade, referência e status de cada série.
- **Painel:** abrir o painel com um usuário de teste do Cognito e conferir que a tabela aparece.

## 4. Quando voltar à versão anterior

Volto se, depois do deploy, acontecer qualquer um destes:

- `ErroInterno` acima de zero;
- uma das verificações do passo 3 falhou;
- a consulta está devolvendo erro 5xx.

Não volto se só `FalhaDaFonte` subir. Isso indica problema na fonte, e voltar a versão não resolve.

Se o deploy também mudou o template (tabelas, parâmetros ou a página do painel), trocar o alias não basta. Nesse caso volto com um novo sam deploy a partir do commit anterior do repositório.

## 5. Checagem: falha da fonte ou problema na versão?

Quando a coleta falha logo depois de um deploy, preciso saber de quem é a culpa.

1. Executo a versão publicada (o alias `hml`) com uma resposta gravada e conhecida no lugar da fonte: os arquivos de `exemplos/`. A execução usa um armazenamento separado, para não misturar com os dados de homologação. A Lambda coleta aceita, num evento de teste, uma resposta já pronta no mesmo formato dos arquivos de exemplos/ (requisicao, status e corpo). Nesse modo ela não chama a fonte.
2. Comparo o resultado com a saída esperada do fim do dia 2 em `docs/design.md`: CDI 0,04 %, referência 2026-06-10, atrasado; IPCA 0,35 %, referência 2026-05, vigente.
   - **Resultado certo:** o código publicado está bom. O problema é a fonte.
   - **Resultado errado:** o problema é a versão. Volto o alias para a versão anterior.
3. Junto, olho no log da coleta real o status HTTP que a fonte devolveu. Um 503 ou timeout confirma a falha da fonte.
