# RPA de cadastro no controle de acesso (Odoo 19)

Lê o Excel de colaboradores e cria, no modelo `access.user`, o cadastro vinculado ao funcionário (busca por CPF em `hr.employee.x_cpf`), com foto e linha de dispositivo.

## Configuração
1. `python -m venv .venv` e `.venv\Scripts\pip install -r requirements.txt`.
2. Copie `.env.example` para `.env` e preencha `ODOO_DB` e `ODOO_API_KEY` (Odoo > Preferências > Segurança da conta > Nova chave de API). O `.env` não vai para o Git.
3. Caminhos padrão do Excel e das fotos, e o dispositivo ("Ti Teste 01"), ficam em `rpa/config.py`. A zona de tempo é "Livre".

## Uso
```powershell
.venv\Scripts\python -m rpa.cli --dry-run      # consulta tudo, não grava
.venv\Scripts\python -m rpa.cli --limit 1      # só a primeira linha após o filtro
.venv\Scripts\python -m rpa.cli                # carga completa
.venv\Scripts\python -m rpa.cli --situacoes A,I
```
Cada execução gera `relatorio_AAAAMMDD_HHMMSS.csv` (CPF mascarado) com o status por linha: `criado`, `criaria` (dry-run), `ja_existia`, `sem_foto`, `foto_ambigua`, `cpf_invalido`, `funcionario_nao_encontrado`, `funcionario_ambiguo`, `erro`.

Pode rodar de novo sem duplicar: quem já tem `access.user` vinculado ao funcionário é pulado. Quem não tem foto de nome idêntico também é pulado.

## Testes
`.venv\Scripts\python -m pytest`

`tools/discover.py` lista modelos (`discover.py acesso`) e campos (`discover.py --model access.user`).
