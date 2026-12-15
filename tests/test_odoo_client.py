import pytest

from rpa.odoo_client import OdooClient, OdooError


class _Resposta:
    def __init__(self, status_code, corpo):
        self.status_code = status_code
        self._corpo = corpo
        self.text = str(corpo)

    def json(self):
        return self._corpo


@pytest.fixture
def capturado(monkeypatch):
    chamadas = []

    def post(url, json=None, headers=None, timeout=None):
        chamadas.append({"url": url, "json": json, "headers": headers, "timeout": timeout})
        return post.resposta

    post.resposta = _Resposta(200, [])
    monkeypatch.setattr("rpa.odoo_client.requests.post", post)
    return post, chamadas


def test_call_monta_url_headers_e_corpo(capturado):
    post, chamadas = capturado
    post.resposta = _Resposta(200, [{"id": 1}])
    cliente = OdooClient("https://odoo.exemplo.com/", "banco", "segredo-123", timeout=7)

    resultado = cliente.call("res.partner", "search_read", domain=[["id", "=", 1]], fields=["name"])

    assert resultado == [{"id": 1}]
    chamada = chamadas[0]
    assert chamada["url"] == "https://odoo.exemplo.com/json/2/res.partner/search_read"
    assert chamada["headers"]["Authorization"] == "Bearer segredo-123"
    assert chamada["headers"]["X-Odoo-Database"] == "banco"
    assert chamada["json"] == {"domain": [["id", "=", 1]], "fields": ["name"]}
    assert chamada["timeout"] == 7


def test_search_read_chama_metodo_com_limit_somente_quando_informado(capturado):
    _, chamadas = capturado
    cliente = OdooClient("https://o", "db", "k")

    cliente.search_read("hr.employee", [["x", "=", 1]], ["name"])
    cliente.search_read("hr.employee", [["x", "=", 1]], ["name"], limit=2)

    assert chamadas[0]["url"].endswith("/json/2/hr.employee/search_read")
    assert "limit" not in chamadas[0]["json"]
    assert chamadas[1]["json"]["limit"] == 2


@pytest.mark.parametrize("status", [401, 422, 500])
def test_erro_http_levanta_odoo_error_sem_vazar_a_chave(capturado, status):
    post, _ = capturado
    post.resposta = _Resposta(status, {"message": "falhou"})
    cliente = OdooClient("https://o", "db", "segredo-123")

    with pytest.raises(OdooError) as erro:
        cliente.call("res.partner", "create", vals_list=[{}])

    assert erro.value.status == status
    assert "segredo-123" not in str(erro.value)
