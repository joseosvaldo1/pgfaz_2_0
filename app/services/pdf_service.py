"""Leitura e preenchimento dos campos AcroForm dos modelos PDF."""

from dataclasses import dataclass
from pathlib import Path

import pymupdf


class PdfServiceError(Exception):
    """Erro legível relacionado à leitura ou edição de um PDF."""


@dataclass(frozen=True)
class PdfField:
    """Metadados necessários para construir o formulário da interface."""

    page_number: int
    name: str
    label: str
    value: str
    is_checkbox: bool
    is_multiline: bool


class PdfService:
    """Localiza os modelos e salva os valores nos respectivos campos PDF."""

    def __init__(self, models_dir: Path) -> None:
        self.models_dir = models_dir

    def list_models(self) -> list[Path]:
        """Retorna os PDFs disponíveis, ordenados pelo nome do serviço."""
        if not self.models_dir.is_dir():
            raise PdfServiceError(
                f"A pasta de modelos editáveis não foi encontrada:\n{self.models_dir}"
            )
        return sorted(
            (path for path in self.models_dir.iterdir()
             if path.is_file() and path.suffix.lower() == ".pdf"),
            key=lambda path: path.name.casefold(),
        )

    @staticmethod
    def get_fields(model_path: Path) -> list[PdfField]:
        """Lê os campos AcroForm do PDF, mantendo página e ordem do modelo."""
        try:
            fields: list[PdfField] = []
            with pymupdf.open(model_path) as document:
                for page_number, page in enumerate(document):
                    for widget in page.widgets() or []:
                        is_checkbox = widget.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX
                        flags = widget.field_flags or 0
                        fields.append(PdfField(
                            page_number=page_number,
                            name=widget.field_name,
                            label=widget.field_label or widget.field_name,
                            value=str(widget.field_value or ""),
                            is_checkbox=is_checkbox,
                            is_multiline=bool(flags & pymupdf.PDF_TX_FIELD_IS_MULTILINE),
                        ))
            if not fields:
                raise PdfServiceError("O modelo selecionado não possui campos editáveis.")
            return fields
        except PdfServiceError:
            raise
        except Exception as exc:
            raise PdfServiceError(f"Não foi possível ler os campos do PDF:\n{exc}") from exc

    @staticmethod
    def save_filled(
        model_path: Path,
        output_path: Path,
        values: dict[str, str | bool],
    ) -> None:
        """Preenche os widgets do modelo e salva uma nova cópia do documento."""
        try:
            with pymupdf.open(model_path) as document:
                seen: set[str] = set()
                for page in document:
                    for widget in page.widgets() or []:
                        name = widget.field_name
                        if name not in values:
                            continue
                        value = values[name]
                        if widget.field_type == pymupdf.PDF_WIDGET_TYPE_CHECKBOX:
                            widget.field_value = widget.on_state() if value else "Off"
                        else:
                            widget.field_value = str(value)
                        widget.update()
                        seen.add(name)
                missing = set(values) - seen
                if missing:
                    raise PdfServiceError(
                        "Não foi possível localizar campos do modelo: "
                        + ", ".join(sorted(missing))
                    )
                document.save(output_path, garbage=4, deflate=True)
        except PdfServiceError:
            raise
        except Exception as exc:
            raise PdfServiceError(f"Não foi possível salvar o PDF:\n{exc}") from exc
