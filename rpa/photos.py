import csv
from pathlib import Path

from rpa.normalize import norm_name

PASTA_IGNORADA = "_to_delete"


def index_photos(root: Path) -> dict[str, list[Path]]:
    """Mapeia nome normalizado da pasta -> fotos .jpg dentro dela."""
    indice: dict[str, list[Path]] = {}
    for pasta in root.iterdir():
        if not pasta.is_dir() or pasta.name == PASTA_IGNORADA:
            continue
        fotos = sorted(f for f in pasta.iterdir() if f.is_file() and f.suffix.lower() == ".jpg")
        if fotos:
            indice.setdefault(norm_name(pasta.name), []).extend(fotos)
    return indice


def load_apelidos(path: Path) -> dict[str, str]:
    """Lê `nome_excel,pasta`: casamentos manuais entre o nome do Excel e a pasta."""
    if not Path(path).exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {norm_name(l["nome_excel"]): norm_name(l["pasta"]) for l in csv.DictReader(f)}


def find_photo(indice: dict[str, list[Path]], nome: str,
               apelidos: dict[str, str] | None = None) -> tuple[str, Path | None]:
    chave = norm_name(nome)
    fotos = indice.get((apelidos or {}).get(chave, chave), [])
    if not fotos:
        return "sem_foto", None
    if len(fotos) > 1:
        return "foto_ambigua", None
    return "ok", fotos[0]
