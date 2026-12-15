import base64
from dataclasses import dataclass

from rpa.excel_reader import Pessoa
from rpa.normalize import format_cpf, mask_cpf, norm_name
from rpa.photos import find_photo


@dataclass(frozen=True)
class Resultado:
    cpf_mascarado: str
    nome: str
    status: str
    detalhe: str = ""


def process_pessoa(pessoa: Pessoa, photo_index, client, dispositivo_id: int,
                   zona_id: int, dry_run: bool, apelidos: dict[str, str] | None = None,
                   vinculos: dict[str, int] | None = None) -> Resultado:
    """Cadastra uma pessoa em access.user. Nunca levanta: falhas viram status."""
    def res(status: str, detalhe: str = "") -> Resultado:
        return Resultado(mask_cpf(pessoa.cpf) if pessoa.cpf else "", pessoa.nome, status, detalhe)

    if len(pessoa.cpf) != 11:
        return res("cpf_invalido")
    cpf_fmt = format_cpf(pessoa.cpf)

    try:
        dominio = [["x_cpf", "=", cpf_fmt]]
        fixo = (vinculos or {}).get(norm_name(pessoa.nome))
        if fixo:  # o id escolhido ainda precisa ter o mesmo CPF
            dominio.append(["id", "=", fixo])
        funcionarios = client.call("hr.employee", "search_read", domain=dominio, fields=["name"])
        if not funcionarios:
            return res("funcionario_nao_encontrado")
        if len(funcionarios) > 1:
            return res("funcionario_ambiguo")
        funcionario = funcionarios[0]

        existentes = client.call(
            "access.user", "search_read",
            domain=[["employee_id", "=", funcionario["id"]]], fields=["id"],
            context={"active_test": False},
        )
        if existentes:
            return res("ja_existia")

        status_foto, caminho = find_photo(photo_index, pessoa.nome, apelidos)
        if caminho is None:
            return res(status_foto)

        if dry_run:
            return res("criaria")

        client.call("access.user", "create", vals_list=[{
            "name": funcionario["name"],
            "cpf": cpf_fmt,
            "employee_id": funcionario["id"],
            "user_type": "funcionario",
            "device_user_id": pessoa.cpf,
            "photo": base64.b64encode(caminho.read_bytes()).decode(),
            "device_line_ids": [[0, 0, {"device_id": dispositivo_id, "schedule_id": zona_id}]],
        }])
        return res("criado")
    except Exception as erro:  # um registro com problema não pode parar o lote
        return res("erro", str(erro))
