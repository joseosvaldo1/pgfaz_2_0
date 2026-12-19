# Etapa 1 — Identificação de riscos

## Contexto

O projeto é um aplicativo desktop Python/Tkinter que carrega modelos PDF, valida dados de documentos e grava formulários preenchidos em novos arquivos. Os riscos abaixo são hipóteses iniciais inferidas da arquitetura e dos fluxos descritos no repositório; devem ser confirmados com atendentes e responsáveis técnicos. A identificação foi estruturada com apoio de LLM e requer validação humana.

## Riscos identificados

| ID | Risco | Descrição | Contexto em que pode ocorrer |
|---|---|---|---|
| R1 | Preenchimento em posição ou campo incorreto | O conteúdo pode ficar desalinhado, sobrepor texto ou ser associado ao campo errado. | Variações de página, tamanho, rotação ou estrutura dos PDFs, ou clique impreciso na interface. |
| R2 | Modelo ausente, desatualizado ou incompatível | O modelo selecionado pode não refletir o procedimento vigente ou pode não carregar corretamente. | Atualização de procedimentos, nomes de arquivos alterados, modelo corrompido ou diferenças entre versões original e editável. |
| R3 | Perda ou exposição de dados pessoais | CPF, CNPJ ou outras informações inseridas podem ser salvos em local inadequado ou divulgados. | Escolha incorreta do destino de saída, compartilhamento do computador/arquivo ou retenção de documentos sem controles definidos. |
| R4 | Validação insuficiente ou falsa rejeição | Um dado inválido pode ser aceito ou um dado correto pode ser recusado. | Erros na validação/formatação, casos de entrada não cobertos ou alterações nos formatos esperados. |
| R5 | Incompatibilidade de execução/empacotamento | O aplicativo pode falhar em alguns computadores ou a distribuição pode não incluir componentes necessários. | Diferenças de Windows, permissões, bibliotecas, caminhos ou cópia incompleta do pacote `onedir`. |
| R6 | Falha ou corrupção na gravação do PDF | O usuário pode não obter um arquivo final íntegro, legível ou no destino esperado. | Interrupção durante gravação, falta de espaço/permissão, arquivo de saída já aberto ou erro na biblioteca PDF. |
| R7 | Uso incorreto ou dependência excessiva de conhecimento informal | Atendentes podem selecionar serviço/modelo inadequado ou não perceber limitações do sistema. | Treinamento insuficiente, interface ambígua, mudança de processo ou ausência de instruções de contingência. |
| R8 | Cobertura de testes e evidências insuficiente | Defeitos podem chegar ao uso sem serem detectados, especialmente em diferentes modelos e cenários. | Alterações sem validação sistemática dos 14 formulários, páginas e casos de entrada. |
