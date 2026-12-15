import pytest

from rpa import config


def test_load_le_variaveis_do_ambiente(monkeypatch):
    monkeypatch.setenv("ODOO_URL", "https://o")
    monkeypatch.setenv("ODOO_DB", "banco")
    monkeypatch.setenv("ODOO_API_KEY", "k")

    settings = config.load(env_file=None)

    assert (settings.url, settings.db, settings.api_key) == ("https://o", "banco", "k")
    assert settings.dispositivo == "Ti Teste 01"


def test_load_sem_api_key_explica_o_que_falta(monkeypatch):
    monkeypatch.setenv("ODOO_URL", "https://o")
    monkeypatch.setenv("ODOO_DB", "banco")
    monkeypatch.delenv("ODOO_API_KEY", raising=False)

    with pytest.raises(config.ConfigError, match="ODOO_API_KEY"):
        config.load(env_file=None)
