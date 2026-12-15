from rpa.vinculos import load_vinculos


def test_load_vinculos_le_csv_normalizando_o_nome(tmp_path):
    arquivo = tmp_path / "vinculos.csv"
    arquivo.write_text("nome_excel,employee_id\nStefany  Oliveira Amorim,1422\n", encoding="utf-8")

    assert load_vinculos(arquivo) == {"STEFANY OLIVEIRA AMORIM": 1422}


def test_load_vinculos_sem_arquivo_retorna_vazio(tmp_path):
    assert load_vinculos(tmp_path / "nao_existe.csv") == {}
