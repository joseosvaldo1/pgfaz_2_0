# Editor de formulários PDF

## Descrição do projeto

Aplicação desktop desenvolvida em Python e Tkinter para atendentes dos Pontos de Atendimento Virtual (PAV). Ela permite localizar um modelo pelo nome do serviço, preencher dados em um PDF e salvar o resultado em um novo arquivo, preservando o modelo original. A aplicação valida CPF e CNPJ e oferece 14 modelos editáveis de formulários.

## Objetivo do projeto

O projeto tem como objetivo apoiar o preenchimento de formulários PDF pelos atendentes dos Pontos de Atendimento Virtual e organizar sua gestão de riscos. Para isso, busca identificar e analisar riscos, definir respostas para os mais relevantes e comunicar a situação aos stakeholders. Um LLM apoia a identificação dos riscos e a elaboração da comunicação; as avaliações e decisões devem ser revisadas pelos responsáveis pelo projeto.

## Organização do repositório

- `app/`: ponto de entrada, interface e serviços de validação e manipulação de PDFs.
- `Modelos_Formularios_PDF/`: modelos PDF originais.
- `Modelos_Formularios_PDF_Editaveis/`: cópias editáveis usadas pela aplicação.
- `scripts/`: utilitário para gerar cópias editáveis dos modelos.
- `docs/`: arquitetura e diagramas da aplicação.
- `Distribuicao_Windows/`: versão executável empacotada para Windows 10 ou superior (64 bits) e documentação para reconstruí-la. Consulte [Distribuicao_Windows/README.md](Distribuicao_Windows/README.md) para os detalhes de distribuição.
- `projeto-pgfaz_2_0/`: documentos de gestão do projeto.
  - `riscos/`: entregáveis das etapas de identificação, análise e resposta aos riscos.
  - `comunicacao/`: atualização narrativa de status destinada aos stakeholders.

## Gestão de riscos do projeto

Os documentos em `projeto-pgfaz_2_0/riscos/` registram a identificação, a análise qualitativa e as estratégias de resposta. `projeto-pgfaz_2_0/comunicacao/status-stakeholders.md` reúne contexto, riscos, ações e próximos passos. Como não há dados operacionais de cronograma, orçamento ou incidentes neste repositório, os documentos distinguem riscos potenciais de fatos confirmados e indicam onde a equipe precisa validar premissas.

## Executar

1. Instale Python 3.10 ou superior.
2. Instale as dependências: `python -m pip install -r requirements.txt`.
3. Execute `python -m app` na pasta do projeto.

### Versão executável para Windows

O projeto também possui uma distribuição executável para Windows, empacotada com PyInstaller no formato `onedir`. Ela é destinada a Windows 10 ou superior (64 bits). Distribua a pasta `PreenchimentoPAV/` completa, conforme as instruções em [`Distribuicao_Windows/README.md`](Distribuicao_Windows/README.md); o executável depende dos arquivos incluídos em `_internal/`.

Os modelos devem ficar em `Modelos_Formularios_PDF`, ao lado da pasta `app`. Na interface, selecione o serviço e clique na página do PDF para inserir texto livre, CPF ou CNPJ. Os documentos são validados e formatados automaticamente; o resultado é salvo em um PDF de saída escolhido pelo usuário.

## Gerar cópias editáveis dos modelos

Com as dependências instaladas, execute `python scripts/create_editable_models.py`. O programa cria `Modelos_Formularios_PDF_Editaveis` com campos de formulário preenchíveis e mantém intacta a pasta dos originais.
