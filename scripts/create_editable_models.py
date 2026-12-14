"""Gera cópias dos modelos PDF com campos AcroForm editáveis."""

from __future__ import annotations

from pathlib import Path

import pymupdf


PROJECT_DIR = Path(__file__).resolve().parents[1]
SOURCE_DIR = PROJECT_DIR / "Modelos_Formularios_PDF"
OUTPUT_DIR = PROJECT_DIR / "Modelos_Formularios_PDF_Editaveis"


def _page_lines(page: pymupdf.Page) -> tuple[list[tuple[float, float, float]],
                                             list[tuple[float, float, float]]]:
    """Retorna linhas horizontais (y, x0, x1) e verticais (x, y0, y1)."""
    horizontal: list[tuple[float, float, float]] = []
    vertical: list[tuple[float, float, float]] = []

    def add_line(start: pymupdf.Point, end: pymupdf.Point) -> None:
        if abs(start.y - end.y) < 0.8:
            horizontal.append((start.y, min(start.x, end.x), max(start.x, end.x)))
        elif abs(start.x - end.x) < 0.8:
            vertical.append((start.x, min(start.y, end.y), max(start.y, end.y)))

    for drawing in page.get_drawings():
        for item in drawing["items"]:
            if item[0] == "l":
                add_line(item[1], item[2])
            elif item[0] == "re":
                rect = item[1]
                add_line(rect.tl, rect.tr)
                add_line(rect.tr, rect.br)
                add_line(rect.br, rect.bl)
                add_line(rect.bl, rect.tl)

    merged_vertical: list[tuple[float, float, float]] = []
    for x, y0, y1 in sorted(vertical):
        if (
            merged_vertical
            and abs(merged_vertical[-1][0] - x) < 0.8
            and y0 <= merged_vertical[-1][2] + 1
        ):
            old_x, old_y0, old_y1 = merged_vertical[-1]
            merged_vertical[-1] = (old_x, min(old_y0, y0), max(old_y1, y1))
        else:
            merged_vertical.append((x, y0, y1))
    merged_horizontal: list[tuple[float, float, float]] = []
    for y, x0, x1 in sorted(horizontal):
        if (
            merged_horizontal
            and abs(merged_horizontal[-1][0] - y) < 0.8
            and x0 <= merged_horizontal[-1][2] + 1
        ):
            old_y, old_x0, old_x1 = merged_horizontal[-1]
            merged_horizontal[-1] = (old_y, min(old_x0, x0), max(old_x1, x1))
        else:
            merged_horizontal.append((y, x0, x1))
    return merged_horizontal, merged_vertical


def _add_text_field(
    page: pymupdf.Page,
    name: str,
    label: str,
    rect: pymupdf.Rect | tuple[float, float, float, float],
    font_size: float = 8,
    max_length: int | None = None,
    fill_color: tuple[float, float, float] | None = None,
    blur_script: str | None = None,
    multiline: bool = False,
) -> None:
    """Adiciona um campo de texto transparente com fonte preta."""
    field = pymupdf.Widget()
    field.field_name = name
    field.field_label = label
    field.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
    field.rect = pymupdf.Rect(rect)
    field.field_value = ""
    field.text_font = "Helv"
    field.text_fontsize = font_size
    field.text_color = (0, 0, 0)
    field.border_width = 0
    field.border_color = None
    field.fill_color = fill_color
    field.text_maxlen = max_length
    field.script_blur = blur_script
    if multiline:
        field.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE
    page.add_widget(field)


def _add_checkbox_field(
    page: pymupdf.Page,
    name: str,
    label: str,
    rect: pymupdf.Rect | tuple[float, float, float, float],
) -> None:
    """Adiciona uma caixa de seleção interativa."""
    field = pymupdf.Widget()
    field.field_name = name
    field.field_label = label
    field.field_type = pymupdf.PDF_WIDGET_TYPE_CHECKBOX
    field.rect = pymupdf.Rect(rect)
    field.field_value = "Off"
    field.border_color = (0, 0, 0)
    field.border_width = 0.6
    field.text_color = (0, 0, 0)
    field.text_font = "ZaDb"
    field.text_fontsize = 0
    field.fill_color = None
    page.add_widget(field)


def _identity_tables(
    page: pymupdf.Page,
    horizontal: list[tuple[float, float, float]],
    vertical: list[tuple[float, float, float]],
) -> None:
    """Preenche as duas tabelas de identificação do contribuinte e representante."""
    words = page.get_text("words")
    headings = []
    for word in words:
        if word[1] <= 200:
            continue
        value = word[4].upper()
        if value != "CONTRIBUINTE:" and not value.startswith(
            "PROCURADOR/REPRESENTANTE"
        ):
            continue
        same_line = " ".join(
            other[4]
            for other in words
            if abs(other[1] - word[1]) < 1.5
        ).upper()
        if "ENDEREÇO" in same_line:
            continue
        headings.append(word)
    headings = sorted(headings, key=lambda word: word[1])

    for index, heading in enumerate(headings[:2]):
        boundaries = sorted({
            round(y, 2)
            for y, x0, x1 in horizontal
            if x0 < 70 and x1 > 520
            and heading[3] - 1 <= y <= heading[3] + 40
        })
        if len(boundaries) < 3:
            continue
        top, middle, bottom = boundaries[:3]
        table_line = next(
            (line for line in horizontal if abs(line[0] - top) < 1
             and line[1] < 70 and line[2] > 520),
            None,
        )
        if table_line is None:
            continue
        left, right = table_line[1], table_line[2]
        split_candidates = [
            line[0] for line in vertical
            if left + 90 < line[0] < left + 150
            and line[1] <= bottom and line[2] >= top
        ]
        split = split_candidates[0] if split_candidates else left + 117
        role = "contribuinte" if index == 0 else "procurador"
        header_text = " ".join(
            word[4]
            for word in page.get_text("words")
            if left < (word[0] + word[2]) / 2 < split
            and top - 1 <= (word[1] + word[3]) / 2 <= middle + 1
        ).upper()
        if index == 1:
            validation_script = _cpf_or_cnpj_validation_script()
        elif "CPF/CNPJ" not in header_text:
            validation_script = _cpf_validation_script()
        elif "CIB" in header_text:
            validation_script = _cpf_or_cnpj_validation_script(allow_other=True)
        else:
            validation_script = _cpf_or_cnpj_validation_script()
        cpf_field_name = (
            "contribuinte_cpf_cnpj" if index == 0 else "procurador_cpf"
        )
        cpf_label = (
            "CPF/CNPJ do contribuinte" if index == 0
            else "CPF/CNPJ do procurador ou representante legal"
        )
        name_field_name = "contribuinte_nome" if index == 0 else "procurador_nome"
        name_label = (
            "Nome ou razão social do contribuinte" if index == 0
            else "Nome do procurador ou representante legal"
        )
        _add_text_field(
            page, cpf_field_name, cpf_label,
            (left + 1, middle + 1, split - 1, bottom - 1),
            max_length=18,
            blur_script=validation_script,
        )
        _add_text_field(
            page, name_field_name, name_label,
            (split + 1, middle + 1, right - 1, bottom - 1),
        )


def _service_number_field(
    page: pymupdf.Page, vertical: list[tuple[float, float, float]],
    horizontal: list[tuple[float, float, float]],
) -> None:
    """Adiciona um campo ao quadro central do identificador do serviço."""
    candidates: list[tuple[float, float, float, float]] = []
    for left in vertical:
        x0, y0, y1 = left
        if not (150 < x0 < 250 and 450 < y0 < 650 and 20 < y1 - y0 < 45):
            continue
        for right in vertical:
            if (
                180 < right[0] - x0 < 250
                and abs(right[1] - y0) < 1
                and abs(right[2] - y1) < 1
            ):
                candidates.append((x0, right[0], y0, y1))
    if not candidates:
        return

    x0, x1, y0, y1 = min(candidates, key=lambda item: item[2])
    dividers = [line[0] for line in horizontal if x0 - 2 <= line[1] <= x0 + 2
                and x1 - 2 <= line[2] <= x1 + 2 and y0 + 5 < line[0] < y1 - 5]
    data_top = min(dividers) + 1 if dividers else (y0 + y1) / 2
    _add_text_field(
        page, "identificador_servico", "Número ou identificador do serviço",
        (x0 + 1, data_top, x1 - 1, y1 - 1),
    )


def _add_agreement_number_field(page: pymupdf.Page) -> None:
    """Adds the three-digit number before the fixed /20 agreement year."""
    script = (
        "var n=(event.value||'').trim();"
        "if(n&&!/^\\d{3}$/.test(n)){"
        "app.alert('O numero do acordo deve ter tres algarismos.');event.rc=false;}"
    )
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                chars = span.get("chars", [])
                text = "".join(char["c"] for char in chars)
                slash = text.find("/20")
                if slash < 1 or chars[slash - 1]["c"] != "_":
                    continue
                end = slash - 1
                start = end
                while start > 0 and chars[start - 1]["c"] == "_":
                    start -= 1
                x0 = chars[start]["bbox"][0]
                x1 = chars[end]["bbox"][2]
                y0 = min(char["bbox"][1] for char in chars[start:end + 1])
                y1 = max(char["bbox"][3] for char in chars[start:end + 1])
                _add_text_field(
                    page,
                    "numero_acordo_tres_digitos",
                    "N\u00famero do Acordo de Coopera\u00e7\u00e3o T\u00e9cnica (ACT)",
                    (x0, y0, x1, y1),
                    font_size=7,
                    max_length=3,
                    fill_color=(1, 1, 1),
                    blur_script=script,
                )
                return


def _checklist_fields(
    page: pymupdf.Page,
    horizontal: list[tuple[float, float, float]],
    vertical: list[tuple[float, float, float]],
) -> None:
    """Cria campos S/N/NA na coluna de conferência de cada item."""
    words = page.get_text("words")
    heading = next((word for word in words if word[4].upper() == "S/N/NA"), None)
    phone = next((word for word in words if "TELEFONE" in word[4].upper()), None)
    lower_limit = phone[1] if phone else page.rect.height - 25
    if heading:
        region_top = heading[1]
    else:
        continuation_title = next(
            (word for word in words if word[4].upper() == "TITULAR"), None
        )
        if continuation_title is None:
            return
        region_top = continuation_title[1]
    x_lefts = [
        line[0] for line in vertical
        if 45 < line[0] < 75 and line[1] <= lower_limit and line[2] >= region_top
    ]
    x_dividers = [
        line[0] for line in vertical
        if 75 < line[0] < 115 and line[1] <= lower_limit and line[2] >= region_top
    ]
    if not x_lefts or not x_dividers:
        return
    x_left, x_right = min(x_lefts), min(x_dividers)

    row_boundaries = sorted({
        round(y, 2)
        for y, x0, x1 in horizontal
        if x0 < x_left + 8 and x1 > page.rect.width - 70
        and region_top < y < lower_limit
    })
    row_pairs = zip(row_boundaries, row_boundaries[1:])
    for row_number, (top, bottom) in enumerate(row_pairs, 1):
        if bottom - top < 8:
            continue
        height = min(12, bottom - top - 2)
        row_text = " ".join(
            word[4] for word in sorted(
                (word for word in words
                 if top <= (word[1] + word[3]) / 2 <= bottom
                 and word[0] >= x_right + 3),
                key=lambda word: (round(word[1], 1), word[0]),
            )
        ).strip()
        description = row_text or f"Item {row_number}"
        _add_text_field(
            page,
            f"conferencia_pagina_{page.number + 1:02d}_item_{row_number:02d}",
            f"{description} — Conferência (S/N/NA)",
            (x_left + 1, top + 1, x_right - 1, top + 1 + height),
            font_size=6,
        )


def _add_address_fields(
    page: pymupdf.Page,
    horizontal: list[tuple[float, float, float]],
) -> None:
    """Adiciona campos ao quadro de endereço do formulário de CPF."""
    words = page.get_text("words")
    labels = {word[4].upper(): word for word in words}
    if "LOGRADOURO" not in labels or "BAIRRO" not in labels:
        return

    def data_row(label: tuple) -> tuple[float, float] | None:
        boundaries = sorted({
            y for y, x0, x1 in horizontal
            if x0 < 70 and x1 > 520 and y >= label[3] - 0.5
        })
        if len(boundaries) < 2:
            return None
        return boundaries[0], boundaries[1]

    first_row = data_row(labels["LOGRADOURO"])
    second_row = data_row(labels["BAIRRO"])
    if not first_row or not second_row:
        return

    left, first_bottom = first_row
    _add_text_field(
        page, "endereco_logradouro", "Logradouro",
        (58, left + 1, 401, first_bottom - 1),
    )
    _add_text_field(
        page, "endereco_numero", "Número", (404, left + 1, 452, first_bottom - 1)
    )
    _add_text_field(
        page, "endereco_complemento", "Complemento",
        (455, left + 1, 537, first_bottom - 1),
    )

    top, bottom = second_row
    _add_text_field(page, "endereco_bairro", "Bairro", (58, top + 1, 161, bottom - 1))
    _add_text_field(
        page, "endereco_municipio", "Município",
        (164, top + 1, 401, bottom - 1),
    )
    _add_text_field(page, "endereco_uf", "UF", (404, top + 1, 452, bottom - 1))
    _add_text_field(page, "endereco_cep", "CEP", (455, top + 1, 537, bottom - 1))

    rural = labels.get("ZONA")
    if rural:
        _add_checkbox_field(
            page, "endereco_zona_rural", "Zona rural",
            (56, rural[1] - 1, 68, rural[3] + 1),
        )


def _add_yes_no_fields(page: pymupdf.Page) -> None:
    """Converte os quadrados de autorização do formulário de pesquisa em caixas."""
    words = page.get_text("words")
    yes_word = next(
        (word for word in words if word[4].upper() == "AUTORIZO"
         and 420 < word[1] < 470),
        None,
    )
    no_word = next(
        (word for word in words if word[4].upper() == "NÃO"
         and 420 < word[1] < 470),
        None,
    )
    for name, label, word in (
        ("autoriza_comprovantes_sim", "Autoriza envio de comprovantes", yes_word),
        ("autoriza_comprovantes_nao", "Não autoriza envio de comprovantes", no_word),
    ):
        if word:
            _add_checkbox_field(
                page, name, label,
                (word[0] - 19, word[1] - 3.5, word[0] - 1.5, word[3] + 3.5),
            )


def _add_agreement_year_field(page: pymupdf.Page) -> None:
    """Adds a two-digit field after the fixed '20' in the agreement year."""
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                chars = span.get("chars", [])
                text = "".join(char["c"] for char in chars)
                marker = text.find("/20")
                if marker < 0 or marker + 3 >= len(chars):
                    continue
                start = marker + 3
                if chars[start]["c"] != "_":
                    continue
                end = start
                while end + 1 < len(chars) and chars[end + 1]["c"] == "_":
                    end += 1
                x0 = chars[start]["bbox"][0]
                x1 = chars[end]["bbox"][2]
                y0 = min(char["bbox"][1] for char in chars[start:end + 1])
                y1 = max(char["bbox"][3] for char in chars[start:end + 1])
                _add_text_field(
                    page,
                    "ano_acordo_dois_digitos",
                    "Ano de Assinatura do ACT (s\u00f3 dois d\u00edgitos)",
                    (x0, y0, x1, y1),
                    font_size=7,
                    max_length=2,
                    fill_color=(1, 1, 1),
                )
                return


def _add_date_fields(page: pymupdf.Page) -> None:
    """Divide a linha de local/data em cidade, dia, mês e ano."""
    month_names = (
        "janeiro fevereiro março abril maio junho julho agosto setembro "
        "outubro novembro dezembro"
    )
    month_script = (
        "var m=(event.value||'').trim().toLowerCase();"
        f"var valid={month_names.split()!r};"
        "if(valid.indexOf(m)<0){app.alert('Informe o mês por extenso.');"
        "event.rc=false;}else{event.value=m;}"
    )
    day_script = (
        "var d=(event.value||'').trim();"
        "if(!/^\\d{2}$/.test(d)||Number(d)<1||Number(d)>31){"
        "app.alert('Informe o dia com dois dígitos, de 01 a 31.');event.rc=false;}"
    )
    year_script = (
        "var a=(event.value||'').trim();"
        "if(!/^\\d{4}$/.test(a)||Number(a)<=2020){"
        "app.alert('Informe um ano com quatro dígitos, posterior a 2020.');"
        "event.rc=false;}"
    )

    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                chars = span.get("chars", [])
                text = "".join(char["c"] for char in chars)
                comma = text.find(",")
                first_de = text.find("DE", comma + 1)
                second_de = text.find("DE", first_de + 2)
                if min(comma, first_de, second_de) < 0:
                    continue

                def underscore_run(start: int, end: int) -> tuple[int, int] | None:
                    indices = [
                        index for index in range(start, end)
                        if chars[index]["c"] == "_"
                    ]
                    if not indices:
                        return None
                    return indices[0], indices[-1]

                runs = (
                    underscore_run(0, comma),
                    underscore_run(comma + 1, first_de),
                    underscore_run(first_de + 2, second_de),
                    underscore_run(second_de + 2, len(chars)),
                )
                if any(run is None for run in runs):
                    continue

                field_specs = (
                    ("cidade_data", "Cidade", runs[0], 30, None),
                    ("dia_data", "Dia (01 a 31)", runs[1], 2, day_script),
                    ("mes_data", "Mês por extenso", runs[2], 9, month_script),
                    (
                        "ano_data", "Ano (quatro dígitos, posterior a 2020)",
                        runs[3], 4, year_script,
                    ),
                )
                for name, label, run, limit, script in field_specs:
                    start, end = run
                    x0 = chars[start]["bbox"][0]
                    x1 = chars[end]["bbox"][2]
                    y0 = min(char["bbox"][1] for char in chars[start:end + 1])
                    y1 = max(char["bbox"][3] for char in chars[start:end + 1])
                    _add_text_field(
                        page, name, label, (x0, y0, x1, y1),
                        font_size=7, max_length=limit,
                        fill_color=(1, 1, 1), blur_script=script,
                    )
                return


def _add_common_fields(page: pymupdf.Page, include_header: bool = True) -> None:
    """Adiciona campos comuns às folhas de solicitação."""
    words = page.get_text("words")
    if include_header:
        _add_text_field(
            page, "nome_solicitante", "Nome do solicitante", (78, 113, 345, 125)
        )
        _add_text_field(
            page, "cpf_solicitante", "CPF do solicitante", (350, 113, 470, 125),
            max_length=18, blur_script=_cpf_validation_script(),
        )
        _add_text_field(
            page, "municipio_acordo", "Municipio no cabecalho do acordo", (365, 92, 460, 103)
        )
        _add_text_field(
            page, "municipio_solicitante", "Municipio citado no texto de autorizacao",
            (339, 124, 509, 135),
        )
        _add_date_fields(page)

    phone_label = next(
        (word for word in words if "TELEFONE" in word[4].upper()), None
    )
    if phone_label:
        _add_phone_fields(page)


def _cpf_validation_script() -> str:
    """JavaScript de validação e formatação estrita de CPF."""
    return (
        "function cpfOk(d){if(!/^\\d{11}$/.test(d)||/^(\\d)\\1+$/.test(d))return false;"
        "var s=0;for(var i=0;i<9;i++)s+=Number(d.charAt(i))*(10-i);"
        "var a=(s*10)%11;if(a===10)a=0;if(a!==Number(d.charAt(9)))return false;"
        "s=0;for(i=0;i<10;i++)s+=Number(d.charAt(i))*(11-i);"
        "var b=(s*10)%11;if(b===10)b=0;return b===Number(d.charAt(10));}"
        "var raw=(event.value||'').trim();if(!raw)return;"
        "if(!/^[0-9.\\-\\s]+$/.test(raw)){"
        "app.alert('Informe somente os numeros do CPF.');event.rc=false;}"
        "else{var d=raw.replace(/\\D/g,'');if(!cpfOk(d)){"
        "app.alert('CPF inválido. Confira os 11 dígitos.');event.rc=false;}"
        "else{event.value=d.substring(0,3)+'.'+d.substring(3,6)+'.'+"
        "d.substring(6,9)+'-'+d.substring(9);}}"
    )


def _cpf_or_cnpj_validation_script(allow_other: bool = False) -> str:
    """Valida e formata CPF/CNPJ, aceitando outros identificadores se indicado."""
    definitions = (
        "function cpfOk(d){if(!/^\\d{11}$/.test(d)||/^(\\d)\\1+$/.test(d))return false;"
        "var s=0;for(var i=0;i<9;i++)s+=Number(d.charAt(i))*(10-i);"
        "var a=(s*10)%11;if(a===10)a=0;if(a!==Number(d.charAt(9)))return false;"
        "s=0;for(i=0;i<10;i++)s+=Number(d.charAt(i))*(11-i);"
        "var b=(s*10)%11;if(b===10)b=0;return b===Number(d.charAt(10));}"
        "function cnpjOk(d){"
        "if(!/^\\d{14}$/.test(d)||/^(\\d)\\1+$/.test(d))return false;"
        "var w1=[5,4,3,2,9,8,7,6,5,4,3,2],w2=[6,5,4,3,2,9,8,7,6,5,4,3,2];"
        "var s=0;for(var i=0;i<12;i++)s+=Number(d.charAt(i))*w1[i];"
        "var a=s%11<2?0:11-s%11;s=0;for(i=0;i<12;i++)s+=Number(d.charAt(i))*w2[i];"
        "s+=a*2;var b=s%11<2?0:11-s%11;"
        "return a===Number(d.charAt(12))&&b===Number(d.charAt(13));}"
    )
    if allow_other:
        return definitions + (
            "var raw=(event.value||'').trim();if(!raw)return;"
            "if(/^[0-9.\\-\\/\\s]+$/.test(raw)){var d=raw.replace(/\\D/g,'');"
            "if(d.length===11){"
            "if(!cpfOk(d)){app.alert('CPF invalido.');event.rc=false;}"
            "else{event.value=d.substring(0,3)+'.'+d.substring(3,6)+'.'+"
            "d.substring(6,9)+'-'+d.substring(9);}}"
            "else if(d.length===14&&cnpjOk(d)){event.value=d.substring(0,2)+'.'+"
            "d.substring(2,5)+'.'+d.substring(5,8)+'/'+"
            "d.substring(8,12)+'-'+d.substring(12);}}"
        )
    return definitions + (
        "var raw=(event.value||'').trim();if(!raw)return;"
        "if(!/^[0-9.\\-\\/\\s]+$/.test(raw)){"
        "app.alert('Informe somente numeros e a pontuacao usual.');event.rc=false;}"
        "else{var d=raw.replace(/\\D/g,'');"
        "if(d.length===11){if(!cpfOk(d)){app.alert('CPF inválido.');event.rc=false;}"
        "else{event.value=d.substring(0,3)+'.'+d.substring(3,6)+'.'+"
        "d.substring(6,9)+'-'+d.substring(9);}}"
        "else if(d.length===14){"
        "if(!cnpjOk(d)){app.alert('CNPJ invalido.');event.rc=false;}"
        "else{event.value=d.substring(0,2)+'.'+d.substring(2,5)+'.'+"
        "d.substring(5,8)+'/'+d.substring(8,12)+'-'+d.substring(12);}}"
        "else{app.alert('Informe CPF com 11 ou CNPJ com 14 digitos.');event.rc=false;}}"
    )


def _phone_ddd_script() -> str:
    """Valida DDD como dois algarismos."""
    return (
        "var d=(event.value||'').trim();if(d&&!/^\\d{2}$/.test(d)){"
        "app.alert('O DDD deve conter exatamente dois algarismos.');event.rc=false;}"
    )


def _add_phone_fields(page: pymupdf.Page) -> None:
    """Adiciona campos separados para DDD e número em cada telefone."""
    for block in page.get_text("rawdict")["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                chars = span.get("chars", [])
                text = "".join(char["c"] for char in chars)
                if "TELEFONE PARA CONTATO" not in text.upper():
                    continue
                groups: list[tuple[int, int, int, int]] = []
                index = 0
                while index < len(chars) and len(groups) < 2:
                    if chars[index]["c"] != "(":
                        index += 1
                        continue
                    close = next(
                        (pos for pos in range(index + 1, len(chars))
                         if chars[pos]["c"] == ")"),
                        None,
                    )
                    if close is None:
                        break
                    ddd_start, ddd_end = index + 1, close - 1
                    number_start = close + 1
                    while number_start < len(chars) and chars[number_start]["c"] != "_":
                        number_start += 1
                    number_end = number_start
                    while (
                        number_end + 1 < len(chars)
                        and chars[number_end + 1]["c"] == "_"
                    ):
                        number_end += 1
                    groups.append((ddd_start, ddd_end, number_start, number_end))
                    index = number_end + 1

                for number, (ddd_start, ddd_end, tel_start, tel_end) in enumerate(
                    groups, 1
                ):
                    ddd_x0 = chars[ddd_start]["bbox"][0]
                    ddd_x1 = chars[ddd_end]["bbox"][2]
                    ddd_positions = range(ddd_start, ddd_end + 1)
                    y0 = min(chars[pos]["bbox"][1] for pos in ddd_positions)
                    ddd_positions = range(ddd_start, ddd_end + 1)
                    y1 = max(chars[pos]["bbox"][3] for pos in ddd_positions)
                    _add_text_field(
                        page, f"ddd_telefone_{number}", f"DDD do telefone {number}",
                        (ddd_x0, y0, ddd_x1, y1), font_size=7, max_length=2,
                        fill_color=(1, 1, 1), blur_script=_phone_ddd_script(),
                    )
                    if tel_start < len(chars) and tel_end >= tel_start:
                        tel_x0 = chars[tel_start]["bbox"][0]
                        tel_x1 = chars[tel_end]["bbox"][2]
                        phone_positions = range(tel_start, tel_end + 1)
                        tel_y0 = min(chars[pos]["bbox"][1] for pos in phone_positions)
                        phone_positions = range(tel_start, tel_end + 1)
                        tel_y1 = max(chars[pos]["bbox"][3] for pos in phone_positions)
                        _add_text_field(
                            page, f"telefone_contato_{number}",
                            f"Telefone para contato {number}",
                            (tel_x0, tel_y0, tel_x1, tel_y1),
                            font_size=8, max_length=15, fill_color=(1, 1, 1),
                        )
                return


def _add_footer_fields(page: pymupdf.Page) -> None:
    """Reposiciona a identificação e coloca observações após a matrícula."""
    text_spans = [
        span
        for block in page.get_text("dict")["blocks"]
        for line in block.get("lines", [])
        for span in line["spans"]
    ]
    footer_label = next(
        (span for span in text_spans
         if "Identificação e assinatura do" in span["text"]),
        None,
    )
    if footer_label is None:
        return

    signature_lines = [
        span for span in text_spans
        if span["text"].strip().startswith("_")
        and len(span["text"].strip()) >= 40
        and 0 <= footer_label["bbox"][1] - span["bbox"][1] < 20
    ]
    horizontal, _vertical = _page_lines(page)
    line_candidates = [
        line for line in horizontal
        if line[2] - line[1] > 300
        and 0 <= footer_label["bbox"][1] - line[0] < 20
    ]
    shift_up = 30
    if line_candidates:
        signature_y, signature_x0, signature_x1 = min(
            line_candidates,
            key=lambda line: abs(footer_label["bbox"][1] - line[0]),
        )
    elif signature_lines:
        signature = max(signature_lines, key=lambda span: span["bbox"][1])
        signature_y = signature["bbox"][1]
        signature_x0, signature_x1 = signature["bbox"][0], signature["bbox"][2]
    else:
        signature_y = footer_label["bbox"][1] - 10
        signature_x0, signature_x1 = 75, page.rect.width - 75

    original_label_rect = pymupdf.Rect(
        signature_x0 - 2,
        signature_y - 2,
        max(signature_x1 + 2, footer_label["bbox"][2] + 2),
        footer_label["bbox"][3] + 1,
    )
    page.draw_rect(
        original_label_rect, color=None, fill=(1, 1, 1), overlay=True
    )
    shifted_line_y = signature_y - shift_up
    page.draw_line(
        (signature_x0, shifted_line_y),
        (signature_x1, shifted_line_y),
        color=(0, 0, 0),
        width=0.6,
        overlay=True,
    )

    label_text = footer_label["text"]
    label_size = footer_label["size"]
    label_width = pymupdf.get_text_length(
        label_text, fontname="hebo", fontsize=label_size
    )
    label_baseline = footer_label.get(
        "origin", (0, footer_label["bbox"][3] - 2)
    )[1] - shift_up
    page.insert_text(
        ((page.rect.width - label_width) / 2, label_baseline),
        label_text,
        fontsize=label_size,
        fontname="hebo",
        color=(0, 0, 0),
    )

    footer_bottom = footer_label["bbox"][3] - shift_up
    field_width = 400
    x0 = (page.rect.width - field_width) / 2
    x1 = x0 + field_width
    entries = (
        ("Nome Completo do Atendente do PAV", "nome_completo_ente_parceiro"),
        ("Matr\u00edcula do Atendente do PAV", "matricula_ente_parceiro"),
    )
    for index, (label, name) in enumerate(entries):
        label_baseline = footer_bottom + 8 + index * 21
        label_width = pymupdf.get_text_length(
            label, fontname="helv", fontsize=8
        )
        page.insert_text(
            ((page.rect.width - label_width) / 2, label_baseline),
            label,
            fontsize=8,
            fontname="helv",
            color=(0, 0, 0),
        )
        box_top = footer_bottom + 10 + index * 21
        field = pymupdf.Widget()
        field.field_name = name
        field.field_label = label
        field.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
        field.rect = pymupdf.Rect(x0, box_top, x1, box_top + 13)
        field.field_value = ""
        field.text_font = "Helv"
        field.text_fontsize = 9.5
        field.text_color = (0, 0, 0)
        field.border_color = (0.45, 0.45, 0.45)
        field.border_width = 0.5
        field.fill_color = (1, 1, 1)
        annotation = page.add_widget(field)
        page.parent.xref_set_key(annotation.xref, "Q", "1")

    # Mantém um pequeno intervalo visível após a caixa de matrícula.
    observation_top = footer_bottom + 53
    observation_bottom = observation_top + 22
    page.insert_text(
        (56, observation_top + 14), "Observações:", fontsize=7.5,
        fontname="helv", color=(0, 0, 0),
    )
    field = pymupdf.Widget()
    field.field_name = "observacoes"
    field.field_label = "Observações (duas linhas abaixo da matrícula)"
    field.field_type = pymupdf.PDF_WIDGET_TYPE_TEXT
    field.rect = pymupdf.Rect(
        130, observation_top, page.rect.width - 56, observation_bottom
    )
    field.field_value = ""
    field.text_font = "Helv"
    field.text_fontsize = 7
    field.text_color = (0, 0, 0)
    field.text_maxlen = 300
    field.field_flags = pymupdf.PDF_TX_FIELD_IS_MULTILINE
    field.border_color = (0.45, 0.45, 0.45)
    field.border_width = 0.5
    field.fill_color = (1, 1, 1)
    page.add_widget(field)


def make_editable_copy(source_path: Path, output_path: Path) -> int:
    """Gera uma cópia preenchível e retorna a quantidade de campos criados."""
    with pymupdf.open(source_path) as document:
        for page_number, page in enumerate(document):
            _add_common_fields(page, include_header=page_number == 0)
            horizontal, vertical = _page_lines(page)
            if page_number == 0:
                _add_agreement_number_field(page)
                _add_agreement_year_field(page)
                _identity_tables(page, horizontal, vertical)
                _service_number_field(page, vertical, horizontal)
                _add_address_fields(page, horizontal)
                _add_yes_no_fields(page)
            _checklist_fields(page, horizontal, vertical)
        _add_footer_fields(document[-1])
        widget_count = sum(
            1 for page in document for _widget in (page.widgets() or [])
        )
        document.save(output_path, garbage=4, deflate=True)
    return widget_count


def main() -> None:
    """Gera uma cópia editável de cada modelo encontrado."""
    if not SOURCE_DIR.is_dir():
        raise FileNotFoundError(f"Pasta de modelos não encontrada: {SOURCE_DIR}")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pdf_paths = sorted(SOURCE_DIR.glob("*.pdf"), key=lambda path: path.name.casefold())
    if not pdf_paths:
        raise FileNotFoundError(f"Nenhum PDF encontrado em: {SOURCE_DIR}")

    for source_path in pdf_paths:
        output_path = OUTPUT_DIR / source_path.name
        field_count = make_editable_copy(source_path, output_path)
        print(f"Criado: {output_path.name} ({field_count} campos)")
    print(f"\nModelos editáveis salvos em: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
