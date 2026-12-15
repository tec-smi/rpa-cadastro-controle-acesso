from dataclasses import dataclass
from pathlib import Path

import openpyxl

from rpa.normalize import cpf_digits


@dataclass(frozen=True)
class Pessoa:
    nome: str
    cpf: str
    departamento: str
    chapa: str
    situacao: str


def read_pessoas(path: Path) -> list[Pessoa]:
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    linhas = wb.active.iter_rows(values_only=True)
    cabecalho = [str(c or "").strip().lower() for c in next(linhas)]
    col = {nome: cabecalho.index(nome) for nome in ("departamento", "nome", "cpf", "chapa", "situação")}

    pessoas = []
    for linha in linhas:
        nome = str(linha[col["nome"]] or "").strip()
        if not nome:
            continue
        pessoas.append(Pessoa(
            nome=nome,
            cpf=cpf_digits(linha[col["cpf"]]),
            departamento=str(linha[col["departamento"]] or "").strip(),
            chapa=str(linha[col["chapa"]] or "").strip(),
            situacao=str(linha[col["situação"]] or "").strip().upper(),
        ))
    wb.close()
    return pessoas
