# Exemplos da API

Cada arquivo representa uma resposta da API do anexo do PDF. Tem três campos:

- `requisicao`: o `indicador` e a `dataColeta` da chamada.
- `status`: o código HTTP da resposta.
- `corpo`: a resposta da API.

O nome do arquivo segue o padrão `{indicador}_{dataColeta}_{status}.json`. Exemplo: `cdi_2026-06-11_503.json`.

Não existe arquivo de IPCA para 2026-06-11. Pelo PDF, no dia 2 só o CDI tem coleta prevista.
