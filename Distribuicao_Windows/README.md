# Distribuição Windows

Esta pasta é reservada aos arquivos da versão Windows empacotada com PyInstaller.

## Conteúdo da versão distribuída

Use o modo `--onedir`. A pasta gerada pelo PyInstaller deve ser distribuída inteira, incluindo:

- `PreenchimentoPAV.exe`;
- `_internal/`, com o runtime Python, Tkinter e PyMuPDF empacotados;
- `Modelos_Formularios_PDF_Editaveis/`, com os PDFs de formulário;
- `assets/app_icon.png`, usado como ícone da janela.

Não distribua apenas o `.exe`: no modo `--onedir`, ele depende dos arquivos e pastas ao lado.

## Gerar o executável

No Windows, com o ambiente virtual do projeto ativado e as dependências instaladas:

Na saÃ­da gerada, o `.exe` fica em `PreenchimentoPAV/` e os recursos de execuÃ§Ã£o ficam em `PreenchimentoPAV/_internal/`, incluindo os 14 PDFs e `assets/app_icon.png`. Copie a pasta `PreenchimentoPAV/` inteira para distribuir o programa.

```powershell
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --onedir `
  --name PreenchimentoPAV `
  --distpath Distribuicao_Windows `
  --collect-all pymupdf `
  --add-data "Modelos_Formularios_PDF_Editaveis;Modelos_Formularios_PDF_Editaveis" `
  --add-data "assets;assets" `
  app/__main__.py
```

O resultado ficará em `Distribuicao_Windows/PreenchimentoPAV/`. A compilação deve ser feita no Windows para produzir um executável Windows.
