import base64

import pytest

from rpa.excel_reader import Pessoa
from rpa.photos import index_photos
from rpa.processor import process_pessoa
from tests.fakes import FakeOdoo

CPF = "12345678909"
CPF_FMT = "123.456.789-09"
FUNC = {"id": 7, "name": "Ana Funcionária"}


@pytest.fixture
def fotos(tmp_path):
    (tmp_path / "ANA").mkdir()
    (tmp_path / "ANA" / "ANA.jpg").write_bytes(b"jpg-bytes")
    return index_photos(tmp_path)


def _ana(cpf=CPF):
    return Pessoa("Ana", cpf, "TI", "1", "A")


def _rodar(pessoa, fotos, client, dry_run=False):
    return process_pessoa(pessoa, fotos, client, dispositivo_id=1, zona_id=2, dry_run=dry_run)


def test_caminho_feliz_cria_um_cadastro_com_foto_e_dispositivo(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC]})

    resultado = _rodar(_ana(), fotos, client)

    assert resultado.status == "criado"
    assert len(client.escritas) == 1
    modelo, metodo, kwargs = client.escritas[0]
    assert (modelo, metodo) == ("access.user", "create")
    assert kwargs["vals_list"] == [{
        "name": "Ana Funcionária",
        "cpf": CPF_FMT,
        "employee_id": 7,
        "user_type": "funcionario",
        "device_user_id": CPF,
        "photo": base64.b64encode(b"jpg-bytes").decode(),
        "device_line_ids": [[0, 0, {"device_id": 1, "schedule_id": 2}]],
    }]


def test_vinculo_fixo_resolve_cpf_com_dois_funcionarios(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC, {"id": 8, "name": "Ana Outra"}]})

    resultado = process_pessoa(_ana(), fotos, client, dispositivo_id=1, zona_id=2,
                               dry_run=False, vinculos={"ANA": 8})

    assert resultado.status == "criado"
    vals = client.escritas[0][2]["vals_list"][0]
    assert (vals["employee_id"], vals["name"]) == (8, "Ana Outra")


def test_vinculo_fixo_com_id_de_outro_cpf_nao_cria(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC]})

    resultado = process_pessoa(_ana(), fotos, client, dispositivo_id=1, zona_id=2,
                               dry_run=False, vinculos={"ANA": 999})

    assert resultado.status == "funcionario_nao_encontrado"
    assert client.escritas == []


def test_dry_run_consulta_mas_nao_grava(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC]})

    resultado = _rodar(_ana(), fotos, client, dry_run=True)

    assert resultado.status == "criaria"
    assert client.escritas == []


@pytest.mark.parametrize("cpf", ["", "123", "123456789012"])
def test_cpf_invalido_nao_chama_o_odoo(fotos, cpf):
    client = FakeOdoo()

    resultado = _rodar(_ana(cpf), fotos, client)

    assert resultado.status == "cpf_invalido"
    assert client.chamadas == []


def test_funcionario_nao_encontrado_nao_cria(fotos):
    client = FakeOdoo()

    assert _rodar(_ana(), fotos, client).status == "funcionario_nao_encontrado"
    assert client.escritas == []


def test_cpf_com_dois_funcionarios_nao_cria(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC, {"id": 8, "name": "Outra"}]})

    assert _rodar(_ana(), fotos, client).status == "funcionario_ambiguo"
    assert client.escritas == []


def test_ja_cadastrado_e_pulado_mesmo_sem_foto(tmp_path):
    client = FakeOdoo({CPF_FMT: [FUNC]}, ja_cadastrados={7})

    resultado = _rodar(_ana(), index_photos(tmp_path), client)

    assert resultado.status == "ja_existia"
    assert client.escritas == []


def test_sem_foto_nao_cria(tmp_path):
    client = FakeOdoo({CPF_FMT: [FUNC]})

    assert _rodar(_ana(), index_photos(tmp_path), client).status == "sem_foto"
    assert client.escritas == []


def test_foto_ambigua_nao_cria(tmp_path):
    for pasta in ("JOSE", "JOSÉ"):
        (tmp_path / pasta).mkdir()
        (tmp_path / pasta / "f.jpg").write_bytes(b"x")
    client = FakeOdoo({CPF_FMT: [FUNC]})

    resultado = _rodar(Pessoa("José", CPF, "TI", "1", "A"), index_photos(tmp_path), client)

    assert resultado.status == "foto_ambigua"
    assert client.escritas == []


def test_erro_do_odoo_vira_resultado_sem_derrubar(fotos):
    client = FakeOdoo({CPF_FMT: [FUNC]}, falha_no_create="campo inválido")

    resultado = _rodar(_ana(), fotos, client)

    assert resultado.status == "erro"
    assert "campo inválido" in resultado.detalhe


def test_resultado_nunca_carrega_o_cpf_completo(fotos):
    resultado = _rodar(_ana(), fotos, FakeOdoo({CPF_FMT: [FUNC]}))

    assert resultado.cpf_mascarado == "***.***.***-09"
    assert CPF not in repr(resultado) and CPF_FMT not in repr(resultado)
