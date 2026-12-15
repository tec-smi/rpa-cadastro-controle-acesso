import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

EXCEL_PADRAO = Path(r"C:\temp\incontrol\Colaboradores por departamento matriz.xlsx")
FOTOS_PADRAO = Path(r"C:\temp\incontrol")
DISPOSITIVO_PADRAO = "Ti Teste 01"


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Settings:
    url: str
    db: str
    api_key: str
    excel: Path = EXCEL_PADRAO
    fotos: Path = FOTOS_PADRAO
    dispositivo: str = DISPOSITIVO_PADRAO


def load(env_file: str | None = ".env") -> Settings:
    if env_file:
        load_dotenv(env_file)
    faltando = [v for v in ("ODOO_URL", "ODOO_DB", "ODOO_API_KEY") if not os.environ.get(v)]
    if faltando:
        raise ConfigError(f"Variáveis ausentes no .env: {', '.join(faltando)}")
    return Settings(
        url=os.environ["ODOO_URL"],
        db=os.environ["ODOO_DB"],
        api_key=os.environ["ODOO_API_KEY"],
    )
