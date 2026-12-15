import csv
from collections import Counter
from pathlib import Path

from rpa.processor import Resultado

COLUNAS = ["cpf", "nome", "status", "detalhe"]


class ReportWriter:
    """CSV gravado linha a linha, com flush, para sobreviver a uma queda no meio."""

    def __init__(self, path: Path):
        self.path = Path(path)
        self.contagem: Counter[str] = Counter()
        self._arquivo = open(self.path, "w", encoding="utf-8-sig", newline="")
        self._csv = csv.writer(self._arquivo)
        self._csv.writerow(COLUNAS)
        self._arquivo.flush()

    def write(self, resultado: Resultado) -> None:
        self._csv.writerow([resultado.cpf_mascarado, resultado.nome, resultado.status, resultado.detalhe])
        self._arquivo.flush()
        self.contagem[resultado.status] += 1

    def close(self) -> None:
        self._arquivo.close()
