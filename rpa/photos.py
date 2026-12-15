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


def find_photo(indice: dict[str, list[Path]], nome: str) -> tuple[str, Path | None]:
    fotos = indice.get(norm_name(nome), [])
    if not fotos:
        return "sem_foto", None
    if len(fotos) > 1:
        return "foto_ambigua", None
    return "ok", fotos[0]
