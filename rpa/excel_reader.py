from dataclasses import dataclass
from pathlib import Path

import openpyxl

from rpa.normalize import cpf_digits

SITUACAO_PADRAO = "A"  # planilhas sem coluna de situação (ex.: lista de PJ) são tratadas como ativas


@dataclass(frozen=True)
class Pessoa:
    nome: str
    cpf: str
    departamento: str
    chapa: str
    situacao: str


def read_pessoas(path: Path) -> list[Pessoa]:
    """Lê a primeira aba. Exige as colunas Nome e CPF; as demais são opcionais."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    linhas = wb.worksheets[0].iter_rows(values_only=True)
    cabecalho = [str(c or "").strip().lower() for c in next(linhas)]

    def coluna(nome: str) -> int | None:
        return cabecalho.index(nome) if nome in cabecalho else None

    def valor(linha, indice) -> str:
        if indice is None or indice >= len(linha):
            return ""
        return str(linha[indice] or "").strip()

    c_nome, c_cpf = coluna("nome"), coluna("cpf")
    if c_nome is None or c_cpf is None:
        raise ValueError(f"{path.name}: a planilha precisa das colunas Nome e CPF")
    c_depto, c_chapa, c_sit = coluna("departamento"), coluna("chapa"), coluna("situação")

    pessoas = []
    for linha in linhas:
        nome = valor(linha, c_nome)
        if not nome:
            continue
        pessoas.append(Pessoa(
            nome=nome,
            cpf=cpf_digits(linha[c_cpf] if c_cpf < len(linha) else None),
            departamento=valor(linha, c_depto),
            chapa=valor(linha, c_chapa),
            situacao=valor(linha, c_sit).upper() or SITUACAO_PADRAO,
        ))
    wb.close()
    return pessoas
