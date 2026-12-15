import argparse
import sys
from datetime import datetime
from pathlib import Path

from rpa import config
from rpa.excel_reader import read_pessoas
from rpa.odoo_client import OdooClient
from rpa.photos import index_photos, load_apelidos
from rpa.processor import process_pessoa
from rpa.report import ReportWriter
from rpa.vinculos import load_vinculos

ZONA_PADRAO = "Livre"


def _parse(argv):
    p = argparse.ArgumentParser(description="Cadastra colaboradores no controle de acesso do Odoo")
    p.add_argument("--dry-run", action="store_true", help="consulta tudo, mas não grava")
    p.add_argument("--limit", type=int, help="processa só as N primeiras linhas (após o filtro)")
    p.add_argument("--situacoes", default="A", help="situações a processar, separadas por vírgula (padrão: A)")
    p.add_argument("--excel", type=Path, help="planilha de pessoas (padrão: a da matriz, em config.py)")
    p.add_argument("--apelidos", default="apelidos.csv", help="CSV nome_excel,pasta com casamentos manuais de foto")
    p.add_argument("--vinculos", default="vinculos.csv", help="CSV nome_excel,employee_id para CPF com mais de um funcionário")
    p.add_argument("--relatorio-dir", default=".", help="pasta do relatório CSV")
    return p.parse_args(argv)


def _id_unico(client, modelo: str, nome: str) -> int:
    achados = client.call(modelo, "search_read", domain=[["name", "=", nome]], fields=["name"])
    if len(achados) != 1:
        raise LookupError(f"{modelo} '{nome}': esperado 1 registro, achei {len(achados)}")
    return achados[0]["id"]


def main(argv=None, settings=None, client=None) -> int:
    args = _parse(argv)
    settings = settings or config.load()
    client = client or OdooClient(settings.url, settings.db, settings.api_key)

    try:
        dispositivo_id = _id_unico(client, "access.device", settings.dispositivo)
        zona_id = _id_unico(client, "access.schedule", ZONA_PADRAO)
    except LookupError as erro:
        print(f"Abortado, nada foi gravado: {erro}", file=sys.stderr)
        return 2

    situacoes = {s.strip().upper() for s in args.situacoes.split(",")}
    pessoas = [p for p in read_pessoas(args.excel or settings.excel) if p.situacao in situacoes]
    if args.limit is not None:
        pessoas = pessoas[: args.limit]
    fotos = index_photos(settings.fotos)
    apelidos = load_apelidos(Path(args.apelidos))
    vinculos = load_vinculos(Path(args.vinculos))

    destino = Path(args.relatorio_dir) / f"relatorio_{datetime.now():%Y%m%d_%H%M%S}.csv"
    relatorio = ReportWriter(destino)
    try:
        for pessoa in pessoas:
            relatorio.write(process_pessoa(pessoa, fotos, client, dispositivo_id, zona_id, args.dry_run, apelidos, vinculos))
    finally:
        relatorio.close()

    modo = "SIMULAÇÃO (nada gravado)" if args.dry_run else "EXECUÇÃO"
    print(f"{modo}: {len(pessoas)} pessoas. Relatório: {destino}")
    for status, n in sorted(relatorio.contagem.items()):
        print(f"  {status}: {n}")
    return 1 if relatorio.contagem.get("erro") else 0


if __name__ == "__main__":
    sys.exit(main())
