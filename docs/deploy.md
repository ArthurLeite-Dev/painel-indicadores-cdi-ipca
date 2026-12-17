# Plano de deploy em homologação

Usa a infraestrutura de `docs/infraestrutura.md`: Terraform, a função `coleta` (Cloud Run functions), o serviço `painel` (Cloud Run), as variáveis de ambiente de homologação e as métricas `FalhaDaFonte` e `ErroInterno`. Tudo no projeto de homologação, em `southamerica-east1`.

## 1. Preparar

- Testes locais passando: `python -m unittest -v`.
- Terraform válido: `terraform validate`.
- Revisar o `terraform plan -var-file=hml.tfvars` e conferir as variáveis de homologação: URL da fonte, horário da coleta do CDI, calendário do IPCA e intervalos das novas tentativas.
- Anotar a revisão da `coleta` e do `painel` que está no ar antes do deploy (`gcloud run revisions list`). É para ela que eu volto se der errado.

## 2. Publicar

- `terraform apply -var-file=hml.tfvars` no projeto de homologação, com a imagem da versão nova.
- Cada deploy cria uma revisão nova da `coleta` e do `painel` no Cloud Run, e ela passa a receber o tráfego. A revisão anterior continua guardada.
- Assim, voltar à versão anterior é só mandar 100% do tráfego para a revisão anotada no passo 1. Não precisa de um deploy novo.

## 3. Verificar

- **Coleta:** disparar a coleta manualmente com uma `dataColeta` conhecida e conferir no log que ela terminou sem `ErroInterno`.
- **Consulta:** chamar a consulta do `painel` e conferir que ela devolve valor, unidade, referência e status de cada série.
- **Painel:** abrir o painel com um usuário de teste autorizado no IAP e conferir que a tabela aparece.

## 4. Quando voltar à versão anterior

Volto se, depois do deploy, acontecer qualquer um destes:

- `ErroInterno` acima de zero;
- uma das verificações do passo 3 falhou;
- a consulta está devolvendo erro 5xx.

Não volto se só `FalhaDaFonte` subir. Isso indica problema na fonte, e voltar a versão não resolve.

Para voltar o código: `gcloud run services update-traffic <serviço> --to-revisions=<revisão anotada>=100` para a `coleta` e para o `painel`. Depois disso, o Terraform precisa apontar para a mesma versão antes do próximo apply, para não publicar de novo a versão com problema.

Se o deploy também mudou a infraestrutura no Terraform (coleções, variáveis, agendamento ou permissões), trocar o tráfego não basta. Nesse caso volto com um novo `terraform apply` a partir do commit anterior do repositório.

## 5. Checagem: falha da fonte ou problema na versão?

Quando a coleta falha logo depois de um deploy, preciso saber de quem é a culpa.

1. Executo a versão publicada da `coleta` com uma resposta gravada e conhecida no lugar da fonte: os arquivos de `exemplos/`. A função aceita, num evento de teste, uma resposta já pronta no mesmo formato dos arquivos de exemplos/ (requisicao, status e corpo). Nesse modo ela não chama a fonte e grava em coleções separadas, para não misturar com os dados de homologação.
2. Comparo o resultado com a saída esperada do fim do dia 2 em `docs/design.md`: CDI 0,04 %, referência 2026-06-10, atrasado; IPCA 0,35 %, referência 2026-05, vigente.
   - **Resultado certo:** o código publicado está bom. O problema é a fonte.
   - **Resultado errado:** o problema é a versão. Mando o tráfego de volta para a revisão anterior.
3. Junto, olho no log da coleta real o status HTTP que a fonte devolveu. Um 503 ou timeout confirma a falha da fonte.
