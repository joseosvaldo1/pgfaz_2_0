# Distribuição Windows

Esta pasta contém a versão Windows empacotada com PyInstaller e a documentação da arquitetura da aplicação. A distribuição é destinada a Windows 10 ou superior, em computadores de 64 bits.

## Conteúdo

- `PreenchimentoPAV/`: aplicação empacotada no modo `onedir`.
  - `PreenchimentoPAV.exe`: executável da aplicação.
  - `_internal/`: runtime Python, Tkinter, PyMuPDF, ícone e os 14 PDFs editáveis.
- `docs/`: diagramas Mermaid e PlantUML e descrição da arquitetura.

Distribua a pasta `PreenchimentoPAV/` inteira. O executável depende dos arquivos em `_internal/` e não deve ser copiado sozinho.

## Reconstruir a distribuição

No Windows, com as dependências do projeto instaladas:

```powershell
python -m PyInstaller --noconfirm --clean --distpath Distribuicao_Windows PreenchimentoPAV.spec
Copy-Item docs Distribuicao_Windows/docs -Recurse -Force
```

O PyInstaller deve ser executado no Windows para gerar um executável Windows.
