from rpa.photos import find_photo, index_photos, load_apelidos


def _foto(raiz, pasta, arquivo):
    (raiz / pasta).mkdir(parents=True, exist_ok=True)
    caminho = raiz / pasta / arquivo
    caminho.write_bytes(b"jpg")
    return caminho


def test_find_photo_acha_ignorando_acento_e_caixa(tmp_path):
    esperado = _foto(tmp_path, "JOÃO DA SILVA", "JOÃO DA SILVA.jpg")
    indice = index_photos(tmp_path)

    assert find_photo(indice, "João da  Silva") == ("ok", esperado)


def test_find_photo_sem_pasta_retorna_sem_foto(tmp_path):
    _foto(tmp_path, "ANA", "ANA.jpg")

    assert find_photo(index_photos(tmp_path), "Maria") == ("sem_foto", None)


def test_find_photo_duas_pastas_para_o_mesmo_nome_e_ambigua(tmp_path):
    _foto(tmp_path, "JOSE", "JOSE.jpg")
    _foto(tmp_path, "JOSÉ", "JOSE.jpg")

    assert find_photo(index_photos(tmp_path), "José") == ("foto_ambigua", None)


def test_find_photo_duas_fotos_na_pasta_e_ambigua(tmp_path):
    _foto(tmp_path, "ANA", "a.jpg")
    _foto(tmp_path, "ANA", "b.jpg")

    assert find_photo(index_photos(tmp_path), "Ana") == ("foto_ambigua", None)


def test_apelido_aponta_nome_do_excel_para_outra_pasta(tmp_path):
    esperado = _foto(tmp_path, "ALEXANDER FRANZEN", "a.jpg")
    indice = index_photos(tmp_path)
    apelidos = {"ALEXSANDER FRANZEN": "ALEXANDER FRANZEN"}

    assert find_photo(indice, "Alexsander Franzen", apelidos) == ("ok", esperado)
    assert find_photo(indice, "Alexsander Franzen") == ("sem_foto", None)


def test_apelido_para_pasta_inexistente_continua_sem_foto(tmp_path):
    _foto(tmp_path, "ANA", "a.jpg")

    resultado = find_photo(index_photos(tmp_path), "Bia", {"BIA": "NAO EXISTE"})

    assert resultado == ("sem_foto", None)


def test_load_apelidos_le_csv_normalizando_nomes(tmp_path):
    arquivo = tmp_path / "apelidos.csv"
    arquivo.write_text("nome_excel,pasta\nMacauly Wender Urbano,Macauly  Wender\n", encoding="utf-8")

    assert load_apelidos(arquivo) == {"MACAULY WENDER URBANO": "MACAULY WENDER"}


def test_load_apelidos_sem_arquivo_retorna_vazio(tmp_path):
    assert load_apelidos(tmp_path / "nao_existe.csv") == {}


def test_index_photos_ignora_to_delete_e_arquivos_que_nao_sao_jpg(tmp_path):
    _foto(tmp_path, "_to_delete", "parte01.zip")
    _foto(tmp_path, "_to_delete", "ANA.jpg")
    _foto(tmp_path, "BIA", "bia.txt")

    indice = index_photos(tmp_path)

    assert find_photo(indice, "Ana") == ("sem_foto", None)
    assert find_photo(indice, "Bia") == ("sem_foto", None)
