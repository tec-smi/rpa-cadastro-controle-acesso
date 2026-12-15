from typing import Any

import requests


class OdooError(Exception):
    def __init__(self, status: int, mensagem: str):
        super().__init__(f"Odoo respondeu {status}: {mensagem}")
        self.status = status
        self.mensagem = mensagem


class OdooClient:
    """Cliente mínimo da API JSON-2 do Odoo 19 (`/json/2/<modelo>/<método>`)."""

    def __init__(self, url: str, db: str, api_key: str, timeout: float = 30):
        self._url = url.rstrip("/")
        self._db = db
        self._api_key = api_key
        self._timeout = timeout

    def call(self, model: str, method: str, **kwargs: Any) -> Any:
        resposta = requests.post(
            f"{self._url}/json/2/{model}/{method}",
            json=kwargs,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "X-Odoo-Database": self._db,
            },
            timeout=self._timeout,
        )
        if resposta.status_code >= 400:
            raise OdooError(resposta.status_code, self._mensagem(resposta))
        return resposta.json()

    def search_read(self, model: str, domain: list, fields: list[str], limit: int | None = None) -> list[dict]:
        kwargs: dict[str, Any] = {"domain": domain, "fields": fields}
        if limit is not None:
            kwargs["limit"] = limit
        return self.call(model, "search_read", **kwargs)

    def _mensagem(self, resposta) -> str:
        try:
            corpo = resposta.json()
            texto = corpo.get("message") if isinstance(corpo, dict) else None
        except ValueError:
            texto = None
        return (texto or resposta.text or "").replace(self._api_key, "***")
