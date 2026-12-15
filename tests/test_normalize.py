from rpa.normalize import cpf_digits, mask_cpf, norm_name


def test_cpf_digits_remove_pontuacao():
    assert cpf_digits("123.456.789-09") == "12345678909"


def test_cpf_digits_completa_zero_a_esquerda_de_inteiro():
    assert cpf_digits(1234567890) == "01234567890"


def test_cpf_digits_aceita_float_do_excel():
    assert cpf_digits(12345678909.0) == "12345678909"


def test_cpf_digits_none_vira_vazio():
    assert cpf_digits(None) == ""


def test_cpf_digits_com_mais_de_11_digitos_nao_completa():
    assert cpf_digits("123456789012") == "123456789012"


def test_mask_cpf_esconde_tudo_menos_digitos_finais():
    assert mask_cpf("12345678909") == "***.***.***-09"


def test_norm_name_sem_acento_maiusculo_e_espacos_colapsados():
    assert norm_name("  José  da Çilva ") == "JOSE DA CILVA"
