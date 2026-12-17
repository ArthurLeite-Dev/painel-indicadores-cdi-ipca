# Extras da branch iniciativa

Estes extras não fazem parte do que o case pede. Ficam numa branch separada para não misturar com a entrega. Nenhum deles muda a lógica de `src/painel` nem os dois testes originais: todos usam o resultado da mesma consulta.

## Página HTML

- **O que é:** uma página com um cartão por série (valor, unidade, referência, status e motivo), uma legenda de atualizado, atrasado e vigente, e a data e hora em que foi gerada. Abre direto do arquivo, sem servidor e sem internet.
- **Problema que resolve:** quem é da equipe comercial não precisa ler a saída do terminal. A página mostra o mesmo resultado de um jeito que dá para olhar rápido antes de falar com o cliente.
- **Como usar:** `python -m src.painel --html painel.html` e abrir o `painel.html` no navegador.
- **Código:** `src/painel/pagina.py`.

## Atalho de dois cliques no Windows

- **O que é:** o arquivo `abrir_painel.bat`, na raiz. Gera o `painel.html` e abre no navegador padrão. Se o Python não estiver instalado, mostra uma mensagem dizendo onde baixar e que é preciso marcar "Add Python to PATH".
- **Problema que resolve:** ninguém precisa abrir um terminal nem lembrar de comando.
- **Como usar:** dar dois cliques em `abrir_painel.bat`. O `painel.html` gerado fica fora do Git (`.gitignore`).

## Frase pronta para o cliente

- **O que é:** uma frase por série, em português simples, com datas no formato brasileiro e vírgula decimal. Aparece no terminal e na página. Exemplo com o CDI atrasado: "O último CDI disponível é 0,04% ao dia, de 10/06/2026. O dado de 11/06 ainda não foi publicado pela fonte."
- **Problema que resolve:** o status "atrasado" e o motivo técnico não são o que se fala para o cliente. A frase já traz o que dá para dizer, sem precisar traduzir.
- **Como usar:** aparece sozinha em "Para o cliente", no terminal e em cada cartão da página.
- **Código:** `src/painel/frase.py`.

## Saída em JSON

- **O que é:** a opção `--json`, que imprime só o resultado da consulta em JSON, com as duas séries.
- **Problema que resolve:** facilita usar o resultado em outra ferramenta (uma planilha, outro sistema) sem copiar da tela.
- **Como usar:** `python -m src.painel --json`.

## Verificações

`tests/test_extras.py` tem uma verificação simples para cada extra:

- a página contém os valores das duas séries;
- a frase do CDI fala do atraso;
- o JSON tem as duas séries.

`python -m unittest -v` roda as duas verificações do case e essas três.
