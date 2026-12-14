"""Validação e formatação de documentos brasileiros."""

import re


class DocumentValidationError(ValueError):
    """Documento informado não passou pela validação."""


def _digits_only(value: str, label: str) -> str:
    if not re.fullmatch(r"[0-9.\-/\s]+", value):
        raise DocumentValidationError(f"Informe somente os números do {label}.")
    return re.sub(r"\D", "", value)


def format_cpf(value: str) -> str:
    """Valida os dígitos verificadores e formata um CPF."""
    digits = _digits_only(value, "CPF")
    if len(digits) != 11 or len(set(digits)) == 1:
        raise DocumentValidationError("CPF inválido. Informe os 11 dígitos.")

    numbers = [int(digit) for digit in digits]
    first = sum(
        number * weight
        for number, weight in zip(numbers[:9], range(10, 1, -1))
    )
    check_one = (first * 10) % 11
    if check_one == 10:
        check_one = 0
    second = sum(
        number * weight
        for number, weight in zip(numbers[:10], range(11, 1, -1))
    )
    check_two = (second * 10) % 11
    if check_two == 10:
        check_two = 0
    if numbers[9:] != [check_one, check_two]:
        raise DocumentValidationError("CPF inválido. Confira os dígitos verificadores.")

    return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"


def format_cnpj(value: str) -> str:
    """Valida os dígitos verificadores e formata um CNPJ."""
    digits = _digits_only(value, "CNPJ")
    if len(digits) != 14 or len(set(digits)) == 1:
        raise DocumentValidationError("CNPJ inválido. Informe os 14 dígitos.")

    numbers = [int(digit) for digit in digits]

    def check_digit(sequence: list[int], weights: tuple[int, ...]) -> int:
        remainder = sum(
            number * weight for number, weight in zip(sequence, weights)
        ) % 11
        return 0 if remainder < 2 else 11 - remainder

    first = check_digit(
        numbers[:12], (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    )
    second = check_digit(
        numbers[:12] + [first], (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
    )
    if numbers[12:] != [first, second]:
        raise DocumentValidationError("CNPJ inválido. Confira os dígitos verificadores.")

    return f"{digits[:2]}.{digits[2:5]}.{digits[5:8]}/{digits[8:12]}-{digits[12:]}"


def format_cpf_or_cnpj(value: str) -> str:
    """Valida e formata CPF ou CNPJ informado no campo de identificação."""
    digits = _digits_only(value, "CPF ou CNPJ")
    if len(digits) == 11:
        return format_cpf(value)
    if len(digits) == 14:
        return format_cnpj(value)
    raise DocumentValidationError("Informe CPF com 11 ou CNPJ com 14 dígitos.")
