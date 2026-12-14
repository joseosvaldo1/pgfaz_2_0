"""Interface para preencher os campos dos modelos PDF editáveis."""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from app.services.document_validator import (
    DocumentValidationError,
    format_cnpj,
    format_cpf,
)
from app.services.pdf_service import PdfField, PdfService, PdfServiceError


PROJECT_DIR = Path(__file__).resolve().parents[2]
MODELS_DIR = PROJECT_DIR / "Modelos_Formularios_PDF_Editaveis"
ICON_PATH = PROJECT_DIR / "assets" / "app_icon.png"


class MainWindow(tk.Tk):
    """Janela principal com formulário construído a partir do PDF escolhido."""

    def __init__(self) -> None:
        super().__init__()
        self._app_icon = tk.PhotoImage(file=str(ICON_PATH))
        self.iconphoto(True, self._app_icon)
        self.title("Preenchimento de formulários PDF")
        self.geometry("920x760")
        self.minsize(680, 520)

        self.pdf_service = PdfService(MODELS_DIR)
        self.models: list[Path] = []
        self.selected_model: Path | None = None
        self.fields: list[PdfField] = []
        self.values: dict[str, tk.Variable] = {}
        self._last_checklist_section: str | None = None
        self._build_interface()
        self._load_models()

    def _build_interface(self) -> None:
        container = ttk.Frame(self, padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=1)
        container.rowconfigure(2, weight=1)

        ttk.Label(
            container, text="Escolha o serviço", font=("TkDefaultFont", 12, "bold")
        ).grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.model_combo = ttk.Combobox(container, state="readonly")
        self.model_combo.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        self.model_combo.bind("<<ComboboxSelected>>", self._on_model_selected)

        form_frame = ttk.LabelFrame(container, text="Dados do formulário", padding=8)
        form_frame.grid(row=2, column=0, sticky="nsew")
        form_frame.rowconfigure(0, weight=1)
        form_frame.columnconfigure(0, weight=1)
        self.form_canvas = tk.Canvas(form_frame, highlightthickness=0)
        self.form_canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar = ttk.Scrollbar(
            form_frame, orient="vertical", command=self.form_canvas.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.form_canvas.configure(yscrollcommand=scrollbar.set)
        self.form_content = ttk.Frame(self.form_canvas)
        self.form_window = self.form_canvas.create_window(
            (0, 0), window=self.form_content, anchor="nw"
        )
        self.form_content.bind("<Configure>", self._update_scroll_region)
        self.form_canvas.bind("<Configure>", self._resize_form)
        self.form_canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        footer = ttk.Frame(container)
        footer.grid(row=3, column=0, sticky="ew", pady=(12, 0))
        footer.columnconfigure(0, weight=1)
        self.status_label = ttk.Label(footer, text="Selecione um serviço.")
        self.status_label.grid(row=0, column=0, sticky="w")
        self.clear_button = ttk.Button(
            footer, text="Limpar dados", command=self._clear_form,
            state="disabled",
        )
        self.clear_button.grid(row=0, column=1, sticky="e", padx=(0, 8))
        self.save_button = ttk.Button(
            footer, text="Salvar PDF preenchido", command=self._save_pdf,
            state="disabled",
        )
        self.save_button.grid(row=0, column=2, sticky="e")

    def _update_scroll_region(self, _event: tk.Event | None = None) -> None:
        self.form_canvas.configure(scrollregion=self.form_canvas.bbox("all"))

    def _resize_form(self, event: tk.Event) -> None:
        self.form_canvas.itemconfigure(self.form_window, width=event.width)

    def _on_mousewheel(self, event: tk.Event) -> None:
        if self.form_canvas.winfo_height() < self.form_content.winfo_height():
            self.form_canvas.yview_scroll(int(-event.delta / 120), "units")

    def _load_models(self) -> None:
        try:
            self.models = self.pdf_service.list_models()
        except PdfServiceError as exc:
            messagebox.showerror("Pasta de modelos", str(exc), parent=self)
            self.status_label.configure(text="Pasta de modelos indisponível.")
            return
        self.model_combo["values"] = [path.stem for path in self.models]
        self.status_label.configure(
            text=(f"{len(self.models)} modelos editáveis disponíveis."
                  if self.models else "Nenhum PDF editável encontrado.")
        )

    def _on_model_selected(self, _event: tk.Event | None = None) -> None:
        index = self.model_combo.current()
        if not 0 <= index < len(self.models):
            return
        self.selected_model = self.models[index]
        try:
            self.fields = self.pdf_service.get_fields(self.selected_model)
        except PdfServiceError as exc:
            messagebox.showerror("Erro ao abrir PDF", str(exc), parent=self)
            self.clear_button.configure(state="disabled")
            self.save_button.configure(state="disabled")
            return
        self._render_form()
        self.clear_button.configure(state="normal")
        self.save_button.configure(state="normal")
        self.status_label.configure(
            text=f"{len(self.fields)} campos carregados do modelo editável."
        )

    def _render_form(self) -> None:
        for child in self.form_content.winfo_children():
            child.destroy()
        self.values.clear()
        priority = {
            "numero_acordo_tres_digitos": 0,
            "ano_acordo_dois_digitos": 1,
            "municipio_acordo": 2,
        }
        ordered_fields = sorted(
            enumerate(self.fields),
            key=lambda item: (
                3 if item[1].name in {
                    "nome_completo_ente_parceiro",
                    "matricula_ente_parceiro",
                    "observacoes",
                }
                else 2 if item[1].name.startswith(("ddd_telefone_", "telefone_contato_"))
                else 0 if item[1].name in priority else 1,
                priority.get(item[1].name, item[0]),
            ),
        )
        previous_page: int | None = None
        showing_phone_section = False
        row = 0
        for _original_index, field in ordered_fields:
            if field.name == "municipio_solicitante":
                # One PAV municipality input fills both locations in the PDF.
                self.values[field.name] = self.values["municipio_acordo"]
                continue
            display_label = {
                "numero_acordo_tres_digitos": "Número do Acordo de Cooperação Técnica (ACT)",
                "ano_acordo_dois_digitos": "Ano de Assinatura do ACT (só dois dígitos)",
                "municipio_acordo": "Município do Ponto de Atendimento Virtual (PAV)",
            }.get(field.name, field.label)
            is_phone_field = field.name.startswith(("ddd_telefone_", "telefone_contato_"))
            if is_phone_field and not showing_phone_section:
                ttk.Label(
                    self.form_content,
                    text="Telefones para contato",
                    font=("TkDefaultFont", 9, "bold"),
                ).grid(row=row, column=0, columnspan=2, sticky="w", pady=(8, 2))
                row += 1
                showing_phone_section = True
            elif not is_phone_field and field.page_number != previous_page:
                ttk.Label(
                    self.form_content,
                    text=f"Página {field.page_number + 1}",
                    font=("TkDefaultFont", 10, "bold"),
                ).grid(row=row, column=0, columnspan=2, sticky="w", pady=(8, 5))
                row += 1
                previous_page = field.page_number
            if field.name.startswith("conferencia_"):
                section = self._checklist_section(field)
                if section and section != self._last_checklist_section:
                    ttk.Label(
                        self.form_content,
                        text=section,
                        font=("TkDefaultFont", 9, "bold"),
                    ).grid(row=row, column=0, columnspan=2, sticky="w", pady=(8, 2))
                    row += 1
                    self._last_checklist_section = section
                ttk.Label(
                    self.form_content,
                    text=display_label,
                    wraplength=400,
                    justify="left",
                ).grid(
                    row=row, column=0, sticky="nw", padx=(0, 12), pady=4
                )
                variable = tk.StringVar(
                    value=field.value.upper() if field.value.upper() in {"S", "N", "NA"} else ""
                )
                choices = ttk.Frame(self.form_content)
                choices.grid(row=row, column=1, sticky="w", pady=4)
                for choice in ("S", "N", "NA"):
                    ttk.Radiobutton(
                        choices, text=choice, value=choice, variable=variable
                    ).pack(side="left", padx=(0, 10))
                self.values[field.name] = variable
            elif field.name in {
                "nome_completo_ente_parceiro",
                "matricula_ente_parceiro",
                "observacoes",
            }:
                ttk.Label(
                    self.form_content,
                    text=display_label,
                    wraplength=400,
                    justify="left",
                ).grid(row=row, column=0, sticky="nw", padx=(0, 12), pady=4)
                variable = tk.StringVar(value=field.value)
                if field.is_multiline:
                    widget = tk.Text(self.form_content, height=3, wrap="word")
                    widget.insert("1.0", field.value)
                    self.values[f"{field.name}__widget"] = widget
                else:
                    widget = ttk.Entry(self.form_content, textvariable=variable)
                widget.grid(row=row, column=1, sticky="ew", pady=4)
                self.values[field.name] = variable
            elif field.is_checkbox:
                variable = tk.BooleanVar(value=field.value not in ("", "Off", "0"))
                widget = ttk.Checkbutton(
                    self.form_content,
                    text=field.label,
                    variable=variable,
                )
                widget.grid(row=row, column=0, columnspan=2, sticky="w", pady=3)
            else:
                ttk.Label(
                    self.form_content,
                    text=display_label,
                    wraplength=400,
                    justify="left",
                ).grid(
                    row=row, column=0, sticky="nw", padx=(0, 12), pady=4
                )
                variable = tk.StringVar(value=field.value)
                if field.is_multiline:
                    widget = tk.Text(self.form_content, height=3, wrap="word")
                    widget.insert("1.0", field.value)
                    self.values[field.name] = variable
                    self.values[f"{field.name}__widget"] = widget
                else:
                    widget = ttk.Entry(self.form_content, textvariable=variable)
                widget.grid(row=row, column=1, sticky="ew", pady=4)
                self.values[field.name] = variable
            if field.is_checkbox:
                self.values[field.name] = variable
            row += 1
        self.form_content.columnconfigure(0, weight=0)
        self.form_content.columnconfigure(1, weight=1)
        self._last_checklist_section = None
        self._update_scroll_region()
        self.form_canvas.yview_moveto(0)

    def _clear_form(self) -> None:
        """Clear all entered values and reset the selected form."""
        if self.selected_model is None:
            return
        for field in self.fields:
            variable = self.values.get(field.name)
            if isinstance(variable, tk.BooleanVar):
                variable.set(False)
            elif variable is not None:
                variable.set("")
            if field.is_multiline:
                widget = self.values.get(f"{field.name}__widget")
                if isinstance(widget, tk.Text):
                    widget.delete("1.0", "end")
        self.status_label.configure(text="Dados do formulário limpos.")

    def _checklist_section(self, field: PdfField) -> str | None:
        """Adds the case heading above related CPF checklist items."""
        if self.selected_model is None or "11 - CPF" not in self.selected_model.name.upper():
            return None
        if field.page_number == 1:
            return "Se for o caso: Titular falecido"
        label = field.label.casefold()
        if any(word in label for word in ("procurador", "procuração", "representante")):
            return "Se for o caso: Representado por procurador"
        return None

    def _collect_values(self) -> dict[str, str | bool]:
        result: dict[str, str | bool] = {}
        for field in self.fields:
            if field.is_checkbox:
                result[field.name] = bool(self.values[field.name].get())
            elif field.is_multiline:
                widget = self.values[f"{field.name}__widget"]
                result[field.name] = widget.get("1.0", "end-1c").strip()
            else:
                result[field.name] = str(self.values[field.name].get()).strip()
        return result

    def _validate_values(self, values: dict[str, str | bool]) -> None:
        for field in self.fields:
            value = values[field.name]
            if not isinstance(value, str) or not value:
                continue
            if field.name in {"cpf_solicitante", "procurador_cpf"}:
                values[field.name] = format_cpf(value)
            elif field.name == "contribuinte_cpf_cnpj":
                digits = "".join(character for character in value if character.isdigit())
                values[field.name] = (
                    format_cpf(value) if len(digits) == 11 else format_cnpj(value)
                )
            elif field.name.startswith("ddd_telefone_"):
                digits = "".join(character for character in value if character.isdigit())
                if len(digits) != 2:
                    raise DocumentValidationError("O DDD deve conter dois dígitos.")
                values[field.name] = digits
            elif field.name == "dia_data":
                digits = "".join(character for character in value if character.isdigit())
                if not digits.isdigit() or not 1 <= int(digits) <= 31:
                    raise DocumentValidationError("O dia deve estar entre 01 e 31.")
                values[field.name] = f"{int(digits):02d}"
            elif field.name == "ano_data":
                if not value.isdigit() or len(value) != 4 or int(value) <= 2020:
                    raise DocumentValidationError(
                        "O ano deve ter quatro dígitos e ser posterior a 2020."
                    )
            elif field.name == "numero_acordo_tres_digitos":
                if not value.isdigit() or len(value) != 3:
                    raise DocumentValidationError(
                        "O número do acordo deve conter três algarismos."
                    )
            elif field.name == "ano_acordo_dois_digitos":
                if not value.isdigit() or len(value) != 2:
                    raise DocumentValidationError(
                        "O ano do acordo deve conter dois algarismos."
                    )
            elif field.name.startswith("conferencia_"):
                normalized = value.strip().upper()
                if normalized not in {"S", "N", "NA"}:
                    raise DocumentValidationError(
                        "Os campos de conferência aceitam S, N ou NA."
                    )
                values[field.name] = normalized

    def _save_pdf(self) -> None:
        if self.selected_model is None:
            return
        values = self._collect_values()
        try:
            self._validate_values(values)
        except DocumentValidationError as exc:
            messagebox.showerror("Verifique os dados", str(exc), parent=self)
            return
        output_path = filedialog.asksaveasfilename(
            parent=self,
            title="Salvar PDF preenchido",
            initialfile=f"{self.selected_model.stem}_preenchido.pdf",
            defaultextension=".pdf",
            filetypes=[("Documento PDF", "*.pdf")],
        )
        if not output_path:
            return
        destination = Path(output_path)
        if destination.resolve() == self.selected_model.resolve():
            messagebox.showerror(
                "Destino inválido",
                "Escolha outro nome para preservar o modelo editável original.",
                parent=self,
            )
            return
        try:
            self.pdf_service.save_filled(
                self.selected_model, destination, values
            )
        except PdfServiceError as exc:
            messagebox.showerror("Erro ao salvar PDF", str(exc), parent=self)
            return
        self.status_label.configure(text=f"Arquivo salvo: {destination.name}")
        messagebox.showinfo(
            "PDF salvo", f"O formulário foi salvo em:\n{output_path}", parent=self
        )
