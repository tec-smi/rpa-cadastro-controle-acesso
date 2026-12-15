import csv
from pathlib import Path

from rpa.normalize import norm_name


def load_vinculos(path: Path) -> dict[str, int]:
    """Lê `nome_excel,employee_id`: fixa o funcionário quando o CPF acha mais de um."""
    if not Path(path).exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {norm_name(l["nome_excel"]): int(l["employee_id"]) for l in csv.DictReader(f)}
