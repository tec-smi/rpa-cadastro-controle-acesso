import openpyxl

from rpa.excel_reader import Pessoa, read_pessoas


def _planilha(tmp_path, linhas):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Departamento", "Nome", "CPF", "Chapa", "Situação"])
    for linha in linhas:
        ws.append(linha)
    caminho = tmp_path / "colab.xlsx"
    wb.save(caminho)
    return caminho


def test_read_pessoas_normaliza_cpf_e_situacao(tmp_path):
    caminho = _planilha(tmp_path, [
        ["TI", "João Silva", 1234567890, "10", " a"],
        ["RH", "Maria Souza", "123.456.789-09", "20", "I"],
    ])

    pessoas = read_pessoas(caminho)

    assert pessoas == [
        Pessoa("João Silva", "01234567890", "TI", "10", "A"),
        Pessoa("Maria Souza", "12345678909", "RH", "20", "I"),
    ]


def test_read_pessoas_ignora_linha_sem_nome(tmp_path):
    caminho = _planilha(tmp_path, [
        ["TI", None, "12345678909", "1", "A"],
        ["TI", "  ", "12345678909", "2", "A"],
        ["TI", "Ana", "12345678909", "3", "A"],
    ])

    assert [p.nome for p in read_pessoas(caminho)] == ["Ana"]


def test_read_pessoas_sem_colunas_chapa_e_situacao_assume_ativo(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Lista PJ"
    ws.append(["Nº", "Nome", "CPF", "Departamento", "Observação"])
    ws.append([1, "Ana", "123.456.789-09", "TI"])  # linha curta, sem observação
    wb.create_sheet("Por departamento").append(["Departamento", "Qtd. PJ"])
    caminho = tmp_path / "pj.xlsx"
    wb.save(caminho)

    assert read_pessoas(caminho) == [Pessoa("Ana", "12345678909", "TI", "", "A")]


def test_read_pessoas_localiza_colunas_pelo_cabecalho(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Situação", "CPF", "Nome", "Chapa", "Departamento"])
    ws.append(["A", "12345678909", "Ana", "5", "TI"])
    caminho = tmp_path / "invertida.xlsx"
    wb.save(caminho)

    assert read_pessoas(caminho) == [Pessoa("Ana", "12345678909", "TI", "5", "A")]
