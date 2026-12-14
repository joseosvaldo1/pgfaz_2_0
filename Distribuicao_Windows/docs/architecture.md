# Arquitetura da aplicação

A aplicação usa uma arquitetura desktop em camadas, organizada em torno da janela principal. Os PDFs editáveis são os modelos de entrada e os documentos preenchidos são gravados como novos arquivos. Não há banco de dados.

```mermaid
flowchart TD
    Attendant[Atendente do PAV]
    Entry[app/__main__.py<br/>Ponto de entrada]
    UI[app/ui/main_window.py<br/>Interface e fluxo da aplicação]
    Validator[app/services/document_validator.py<br/>Validação e formatação de documentos]
    PdfService[app/services/pdf_service.py<br/>Leitura e preenchimento de PDFs]
    Models[Modelos PDF editáveis<br/>AcroForms]
    Output[PDF preenchido<br/>Novo arquivo de saída]
    Generator[scripts/create_editable_models.py<br/>Geração de modelos editáveis]
    Originals[Modelos PDF originais]

    Attendant --> Entry --> UI
    UI -->|Carrega campos| PdfService
    PdfService -->|Lê campos| Models
    Models -->|Campos do formulário| PdfService
    PdfService -->|Campos para exibição| UI
    UI -->|Valida valores| Validator
    UI -->|Salva valores| PdfService
    PdfService -->|Gera uma cópia preenchida| Output

    Originals --> Generator
    Generator -->|Cria AcroForms| Models
```

## Responsabilidades

- **Interface (`app/ui`)**: inicia e apresenta o formulário, coleta os dados, coordena validações e solicita a gravação.
- **Serviços (`app/services`)**: isolam a validação de CPF/CNPJ e as operações de leitura e gravação dos PDFs.
- **Modelos PDF**: definem os campos que a interface carrega dinamicamente.
- **Gerador (`scripts`)**: transforma os PDFs originais em cópias com campos AcroForm editáveis.

## Público previsto

A aplicação destina-se exclusivamente aos atendentes dos Pontos de Atendimento Virtual (PAV), que selecionam o serviço solicitado, preenchem o formulário e salvam o PDF resultante.

Os diagramas PlantUML complementares estão nos arquivos `use-cases.puml`, `activity-fill-form.puml` e `components.puml` desta pasta.
