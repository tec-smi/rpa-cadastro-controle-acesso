from rpa.normalize import format_cpf


def test_format_cpf_aplica_mascara_do_odoo():
    assert format_cpf("12345678909") == "123.456.789-09"
