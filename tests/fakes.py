"""Dublê do Odoo para testes: responde só ao que o processador consulta."""
from rpa.odoo_client import OdooError


class FakeOdoo:
    def __init__(self, funcionarios=None, ja_cadastrados=(), falha_no_create=None):
        self.funcionarios = funcionarios or {}   # cpf formatado -> [ {id, name} ]
        self.ja_cadastrados = set(ja_cadastrados)  # ids de funcionário com access.user
        self.falha_no_create = falha_no_create
        self.chamadas = []

    @property
    def escritas(self):
        return [c for c in self.chamadas if c[1] in ("create", "write")]

    def call(self, model, method, **kwargs):
        self.chamadas.append((model, method, kwargs))
        if (model, method) == ("hr.employee", "search_read"):
            domain = kwargs["domain"]
            achados = self.funcionarios.get(domain[0][2], [])
            for _, _, valor in domain[1:]:  # cláusula extra: ["id", "=", <id>]
                achados = [f for f in achados if f["id"] == valor]
            return achados
        if (model, method) == ("access.user", "search_read"):
            eid = kwargs["domain"][0][2]
            return [{"id": 500}] if eid in self.ja_cadastrados else []
        if (model, method) == ("access.user", "create"):
            if self.falha_no_create:
                raise OdooError(422, self.falha_no_create)
            return [900]
        raise AssertionError(f"chamada inesperada: {model}.{method}")
