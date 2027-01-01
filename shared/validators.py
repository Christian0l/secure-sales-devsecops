"""Validadores reutilizables para Ecuador."""
from django.core.exceptions import ValidationError

FINAL_CONSUMER = "9999999999999"


def _natural_check_digit(digits):
    """Dígito verificador de cédula (módulo 10)."""
    total = 0
    for index, char in enumerate(digits[:9]):
        value = int(char) * (2 if index % 2 == 0 else 1)
        if value > 9:
            value -= 9
        total += value
    return (10 - total % 10) % 10


def validate_cedula_ec(value):
    """Acepta cédula (10), RUC (13) o consumidor final."""
    if value == FINAL_CONSUMER:
        return
    if not value.isdigit() or len(value) not in (10, 13):
        raise ValidationError("Ingrese 10 dígitos (cédula) o 13 (RUC).")
    province = int(value[:2])
    if not (1 <= province <= 24 or province == 30):
        raise ValidationError("Código de provincia inválido.")
    if len(value) == 13 and value[10:] == "000":
        raise ValidationError("El RUC no puede terminar en 000.")

    third = int(value[2])
    if third < 6:
        if _natural_check_digit(value) != int(value[9]):
            raise ValidationError("El dígito verificador no coincide.")
    elif len(value) != 13 or third not in (6, 9):
        # RUC de sociedades (9) y sector público (6): solo se valida la forma
        raise ValidationError("Identificación inválida.")
