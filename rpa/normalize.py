import re
import unicodedata


def cpf_digits(valor: object) -> str:
    """Só dígitos do CPF; completa com zeros à esquerda até 11 quando faltarem."""
    if valor is None:
        return ""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    digitos = re.sub(r"\D", "", str(valor))
    if 0 < len(digitos) < 11:
        digitos = digitos.zfill(11)
    return digitos


def format_cpf(digits: str) -> str:
    """CPF no formato guardado pelo Odoo: 000.000.000-00."""
    return f"{digits[:3]}.{digits[3:6]}.{digits[6:9]}-{digits[9:]}"


def mask_cpf(digits: str) -> str:
    return f"***.***.***-{digits[-2:]}"


def norm_name(nome: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", nome) if unicodedata.category(c) != "Mn"
    )
    return " ".join(sem_acento.upper().split())
