"""Descobre nomes técnicos do módulo de controle de acesso.

Uso:
    python tools/discover.py acesso            # lista modelos cujo nome/técnico contém o termo
    python tools/discover.py --model x.y.z     # lista os campos do modelo (fields_get)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rpa import config
from rpa.odoo_client import OdooClient, OdooError


def listar_modelos(cliente: OdooClient, termo: str) -> None:
    modelos = cliente.search_read(
        "ir.model",
        ["|", ["name", "ilike", termo], ["model", "ilike", termo]],
        ["model", "name"],
    )
    for m in sorted(modelos, key=lambda x: x["model"]):
        print(f"{m['model']:50} {m['name']}")


def listar_campos(cliente: OdooClient, modelo: str) -> None:
    campos = cliente.call(
        modelo, "fields_get",
        attributes=["string", "type", "relation", "required", "readonly"],
    )
    for nome, c in sorted(campos.items()):
        rel = f" -> {c['relation']}" if c.get("relation") else ""
        obrig = " *obrigatório*" if c.get("required") else ""
        print(f"{nome:40} {c['type']:10} {c['string']}{rel}{obrig}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("termo", nargs="?")
    parser.add_argument("--model")
    args = parser.parse_args()
    s = config.load()
    cliente = OdooClient(s.url, s.db, s.api_key)
    try:
        if args.model:
            listar_campos(cliente, args.model)
        elif args.termo:
            listar_modelos(cliente, args.termo)
        else:
            parser.error("informe um termo ou --model")
    except OdooError as erro:
        print(f"Erro: {erro}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
