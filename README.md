# Editor de formulários PDF

Aplicação desktop em Python e Tkinter para localizar modelos pelo nome do serviço, inserir textos nas páginas do PDF e salvar o resultado em outro arquivo.

## Executar

1. Instale o Python 3.10 ou superior.
2. Instale a dependência: `python -m pip install -r requirements.txt`.
3. Execute `python -m app` na pasta do projeto.

Os modelos devem ficar em `Modelos_Formularios_PDF`, ao lado da pasta `app`. Os arquivos originais são mantidos: o formulário preenchido é salvo em um PDF de saída escolhido pelo usuário.

Na página do PDF, clique na linha em que deseja inserir o conteúdo. Escolha texto livre, CPF ou CNPJ; documentos são validados pelos dígitos verificadores e formatados automaticamente. Os dados são escritos em preto, acima do ponto clicado. Use os controles de navegação para editar outras páginas. O arquivo original é mantido; o resultado é salvo em um novo PDF.

## Gerar cópias editáveis dos modelos

Com as dependências instaladas, execute `python scripts/create_editable_models.py`. O programa criará `Modelos_Formularios_PDF_Editaveis` com cópias dos modelos e campos de formulário preenchíveis, mantendo a pasta de originais intacta. A data é separada em cidade, dia, mês por extenso e ano. Dia, mês, ano, número do acordo e DDD têm limites e validações em JavaScript para leitores PDF que executem scripts de formulário. Os campos CPF e CNPJ também validam os dígitos verificadores. Cada PDF inclui campos centralizados para nome completo e matrícula do ente parceiro, seguidos pela área de observações de duas linhas.
