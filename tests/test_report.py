import csv

from rpa.processor import Resultado
from rpa.report import ReportWriter


def test_report_grava_cabecalho_e_cada_linha_imediatamente(tmp_path):
    caminho = tmp_path / "relatorio.csv"
    writer = ReportWriter(caminho)

    writer.write(Resultado("***.***.***-09", "Ana", "criado", ""))

    # lido sem fechar o writer: a linha já precisa estar em disco
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        linhas = list(csv.reader(f))
    assert linhas == [
        ["cpf", "nome", "status", "detalhe"],
        ["***.***.***-09", "Ana", "criado", ""],
    ]
    writer.close()


def test_report_conta_por_status(tmp_path):
    writer = ReportWriter(tmp_path / "r.csv")
    for status in ("criado", "criado", "sem_foto"):
        writer.write(Resultado("x", "n", status, ""))

    assert writer.contagem == {"criado": 2, "sem_foto": 1}
    writer.close()
