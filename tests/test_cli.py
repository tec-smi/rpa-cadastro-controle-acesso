import openpyxl
import pytest

from rpa import cli
from rpa.config import Settings
from tests.fakes import FakeOdoo


class OdooComCatalogo(FakeOdoo):
    def call(self, model, method, **kwargs):
        if model == "access.device":
            return [{"id": 1}]
        if model == "access.schedule":
            return [{"id": 2}]
        return super().call(model, method, **kwargs)


@pytest.fixture
def ambiente(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Departamento", "Nome", "CPF", "Chapa", "Situação"])
    ws.append(["TI", "Ana", "11111111111", "1", "A"])
    ws.append(["TI", "Bia", "22222222222", "2", "A"])
    ws.append(["TI", "Caio", "33333333333", "3", "I"])
    excel = tmp_path / "c.xlsx"
    wb.save(excel)
    fotos = tmp_path / "fotos"
    for nome in ("ANA", "BIA", "CAIO"):
        (fotos / nome).mkdir(parents=True)
        (fotos / nome / f"{nome}.jpg").write_bytes(b"x")
    funcionarios = {
        "111.111.111-11": [{"id": 1, "name": "Ana"}],
        "222.222.222-22": [{"id": 2, "name": "Bia"}],
        "333.333.333-33": [{"id": 3, "name": "Caio"}],
    }
    settings = Settings("https://o", "db", "k", excel=excel, fotos=fotos)
    return settings, FakeOdoo, funcionarios, tmp_path


def _args(tmp_path, *extra):
    return ["--relatorio-dir", str(tmp_path), *extra]


def _criados(client):
    return [c for c in client.escritas if c[1] == "create"]


def test_por_padrao_processa_so_situacao_a(ambiente):
    settings, _, funcionarios, tmp = ambiente
    client = OdooComCatalogo(funcionarios)

    codigo = cli.main(_args(tmp), settings=settings, client=client)

    assert codigo == 0
    assert len(_criados(client)) == 2


def test_situacoes_amplia_o_filtro(ambiente):
    settings, _, funcionarios, tmp = ambiente
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--situacoes", "A,I"), settings=settings, client=client)

    assert len(_criados(client)) == 3


def test_limit_corta_depois_do_filtro(ambiente):
    settings, _, funcionarios, tmp = ambiente
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--limit", "1"), settings=settings, client=client)

    assert len(_criados(client)) == 1


def test_excel_da_linha_de_comando_substitui_o_padrao(ambiente):
    settings, _, funcionarios, tmp = ambiente
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Nº", "Nome", "CPF", "Departamento"])
    ws.append([1, "Bia", "222.222.222-22", "TI"])
    outro = tmp / "pj.xlsx"
    wb.save(outro)
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--excel", str(outro)), settings=settings, client=client)

    assert len(_criados(client)) == 1


def test_vinculos_resolvem_cpf_duplicado_no_odoo(ambiente):
    settings, _, funcionarios, tmp = ambiente
    funcionarios["222.222.222-22"].append({"id": 20, "name": "Bia Duplicada"})
    (tmp / "vinculos.csv").write_text("nome_excel,employee_id\nBia,20\n", encoding="utf-8")
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--vinculos", str(tmp / "vinculos.csv")), settings=settings, client=client)

    ids = sorted(c[2]["vals_list"][0]["employee_id"] for c in _criados(client))
    assert ids == [1, 20]


def test_apelidos_resolvem_foto_de_pasta_com_outro_nome(ambiente):
    settings, _, funcionarios, tmp = ambiente
    (settings.fotos / "BIA").rename(settings.fotos / "BIANCA")
    (tmp / "apelidos.csv").write_text("nome_excel,pasta\nBia,Bianca\n", encoding="utf-8")
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--apelidos", str(tmp / "apelidos.csv")), settings=settings, client=client)

    assert len(_criados(client)) == 2


def test_sem_apelidos_pasta_renomeada_fica_sem_foto(ambiente):
    settings, _, funcionarios, tmp = ambiente
    (settings.fotos / "BIA").rename(settings.fotos / "BIANCA")
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--apelidos", str(tmp / "nao_existe.csv")), settings=settings, client=client)

    assert len(_criados(client)) == 1


def test_dry_run_nao_grava_e_gera_relatorio(ambiente):
    settings, _, funcionarios, tmp = ambiente
    client = OdooComCatalogo(funcionarios)

    cli.main(_args(tmp, "--dry-run"), settings=settings, client=client)

    assert client.escritas == []
    relatorios = list(tmp.glob("relatorio_*.csv"))
    assert len(relatorios) == 1
    assert "criaria" in relatorios[0].read_text(encoding="utf-8-sig")


def test_codigo_de_saida_e_1_quando_ha_erro(ambiente):
    settings, _, funcionarios, tmp = ambiente
    client = OdooComCatalogo(funcionarios, falha_no_create="boom")

    assert cli.main(_args(tmp), settings=settings, client=client) == 1


def test_dispositivo_inexistente_aborta_sem_gravar(ambiente):
    settings, _, funcionarios, tmp = ambiente

    class SemDispositivo(OdooComCatalogo):
        def call(self, model, method, **kwargs):
            if model == "access.device":
                return []
            return super().call(model, method, **kwargs)

    client = SemDispositivo(funcionarios)

    assert cli.main(_args(tmp), settings=settings, client=client) == 2
    assert client.escritas == []
