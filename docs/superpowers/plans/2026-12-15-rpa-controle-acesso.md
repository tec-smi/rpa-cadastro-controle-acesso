# RPA de cadastro no controle de acesso (Odoo) — Plano de implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ler o Excel de colaboradores e, para cada um, criar no módulo de controle de acesso do Odoo o cadastro vinculado ao funcionário (por CPF), com foto e dispositivo "Ti Teste 01".

**Architecture:** Script Python de linha de comando. Módulos pequenos e puros (normalização, leitura do Excel, índice de fotos) e um cliente fino da API JSON-2 do Odoo. Um orquestrador processa linha a linha, grava o resultado num CSV a cada linha e é idempotente (CPF já cadastrado = pular).

**Tech Stack:** Python 3, `requests`, `openpyxl`, `python-dotenv`, `pytest`.

**Spec:** `docs/superpowers/specs/2026-12-15-rpa-controle-acesso-design.md`

## Global Constraints

- Odoo: `https://odoo.gruposmi.com.br`, versão 19.0 Enterprise, API **JSON-2**: `POST /json/2/<modelo>/<método>`, header `Authorization: Bearer <API key>` e `X-Odoo-Database: <banco>`. Não usar `/jsonrpc`.
- Excel: `C:\temp\incontrol\Colaboradores por departamento matriz.xlsx`, aba única, cabeçalho `Departamento | Nome | CPF | Chapa | Situação`.
- Fotos: `C:\temp\incontrol\<NOME>\<NOME>.jpg`; ignorar a pasta `_to_delete`.
- Dispositivo fixo: `Ti Teste 01`.
- Sem foto de nome idêntico (após normalizar) = **pular** e registrar `sem_foto`; sem similaridade.
- Por padrão só situação `A`; opção `--situacoes` amplia.
- Segredos só em `.env` (nunca no código, no log ou no CSV). CPF aparece no relatório mascarado (`***.***.***-12`).
- Opções de CLI: `--dry-run`, `--limit N`, `--situacoes A,I`.
- Commits em Conventional Commits, imperativo, minúscula, sem coautor.

## Review Focus

- CPF numérico no Excel que perdeu zero à esquerda: completar para 11 dígitos antes de buscar.
- CPF com pontuação, espaços ou letras no Excel: normalizar; com menos de 11 dígitos após isso → `cpf_invalido`, sem chamar a API.
- Duas pastas que normalizam para o mesmo nome (ex.: sufixo "(1924)"): não escolher uma; registrar `foto_ambigua`.
- CPF que acha **mais de um** funcionário no Odoo: não criar; registrar `funcionario_ambiguo`.
- Falha de rede/timeout no meio da execução: o CSV já tem as linhas processadas e uma nova execução retoma sem duplicar.
- Situação em minúscula ou com espaço (`" a"`): tratar como `A`.

---

## Estrutura de arquivos

- `pyproject.toml` / `requirements.txt` — dependências.
- `.env.example`, `.gitignore` (ignora `.env`, `relatorio_*.csv`, `__pycache__`).
- `rpa/normalize.py` — `cpf_digits`, `mask_cpf`, `norm_name`.
- `rpa/excel_reader.py` — `Pessoa` e `read_pessoas`.
- `rpa/photos.py` — `index_photos`, `find_photo`.
- `rpa/odoo_client.py` — `OdooClient`.
- `rpa/config.py` — leitura do `.env` e constantes de modelo/campo descobertas.
- `tools/discover.py` — lista campos dos modelos para descobrir nomes técnicos.
- `rpa/processor.py` — `process_pessoa` (regra de negócio, sem I/O de arquivos).
- `rpa/report.py` — `ReportWriter`.
- `rpa/cli.py` — `main()` com argumentos.
- `tests/` — um arquivo por módulo.

### Task 1: Scaffolding e normalização

**Files:**
- Create: `requirements.txt`, `.env.example`, `.gitignore`, `rpa/__init__.py`, `rpa/normalize.py`, `tests/test_normalize.py`

**Interfaces:**
- Produces: `cpf_digits(valor: object) -> str` (só dígitos, completa com zeros à esquerda até 11 se tiver 1–11 dígitos; aceita `int`/`float`/`str`/`None`), `mask_cpf(digits: str) -> str`, `norm_name(nome: str) -> str` (sem acento, maiúsculo, espaços colapsados).

- [ ] **Step 1:** `git init` em `C:\Projetos\rpa-controle-acesso`; criar `requirements.txt` (`requests`, `openpyxl`, `python-dotenv`, `pytest`), `.env.example` (`ODOO_URL`, `ODOO_DB`, `ODOO_API_KEY`) e `.gitignore`; instalar em venv.
- [ ] **Step 2:** Escrever testes: `cpf_digits("123.456.789-09") == "12345678909"`, `cpf_digits(1234567890) == "01234567890"`, `cpf_digits(12345678909.0) == "12345678909"`, `cpf_digits(None) == ""`, `mask_cpf("12345678909") == "***.***.***-09"`, `norm_name("  José  da Çilva ") == "JOSE DA CILVA"`.
- [ ] **Step 3:** Rodar `pytest tests/test_normalize.py -v`; esperado: FAIL (módulo inexistente).
- [ ] **Step 4:** Implementar as três funções em `rpa/normalize.py` (NFD + remoção de `Mn`).
- [ ] **Step 5:** Rodar o teste; esperado: PASS.
- [ ] **Step 6:** Commit `chore: cria estrutura do projeto e normalização de cpf e nome`.

### Task 2: Leitura do Excel e índice de fotos

**Files:**
- Create: `rpa/excel_reader.py`, `rpa/photos.py`, `tests/test_excel_reader.py`, `tests/test_photos.py`

**Interfaces:**
- Consumes: `cpf_digits`, `norm_name`.
- Produces: `@dataclass Pessoa(nome: str, cpf: str, departamento: str, chapa: str, situacao: str)` (`cpf` já só dígitos, `situacao` já `strip().upper()`); `read_pessoas(path: Path) -> list[Pessoa]` (ignora linhas sem nome); `index_photos(root: Path) -> dict[str, list[Path]]` (chave `norm_name(pasta)`, valor os `.jpg` da pasta; ignora `_to_delete`); `find_photo(index, nome) -> tuple[str, Path | None]` com status `"ok"`, `"sem_foto"` ou `"foto_ambigua"` (mais de uma pasta/arquivo para o nome).

- [ ] **Step 1:** Testes com `tmp_path`: Excel gerado por `openpyxl` com CPF como `int` e como `str` com pontos, situação `" a"`, linha sem nome; pastas `JOAO/JOAO.jpg`, `JOSÉ/JOSE.jpg`, `_to_delete/x.zip`, e duas pastas que colidem (`ANA (1)` não colide; criar `Ana` e `ANA` para colisão) — assertar `sem_foto`, `ok`, `foto_ambigua`.
- [ ] **Step 2:** Rodar; esperado: FAIL.
- [ ] **Step 3:** Implementar `read_pessoas` (cabeçalho por nome de coluna, não por posição) e `index_photos`/`find_photo`.
- [ ] **Step 4:** Rodar; esperado: PASS.
- [ ] **Step 5:** Sanidade com os dados reais (somente leitura): `read_pessoas` retorna 301 e `find_photo` acha 256 `ok`; anotar o resultado na mensagem do commit.
- [ ] **Step 6:** Commit `feat: lê excel de colaboradores e indexa fotos por nome`.

### Task 3: Cliente JSON-2 e descoberta do módulo

**Files:**
- Create: `rpa/odoo_client.py`, `rpa/config.py`, `tools/discover.py`, `tests/test_odoo_client.py`

**Interfaces:**
- Produces: `class OdooClient(url: str, db: str, api_key: str, timeout: float = 30)` com `call(model: str, method: str, **kwargs) -> Any` (POST JSON-2; levanta `OdooError(status, mensagem)` em resposta ≥ 400; nunca inclui a API key em mensagens) e `search_read(model, domain, fields, limit=None) -> list[dict]`; `config.load() -> Settings` (url, db, api_key do `.env`, caminhos, dispositivo) e constantes `MODELO_ACESSO`, `CAMPO_FUNCIONARIO`, `CAMPO_FOTO`, `CAMPO_DISPOSITIVO`, `MODELO_DISPOSITIVO`, `CAMPO_CPF_FUNCIONARIO` (**preenchidas no Step 5**).

- [ ] **Step 1:** Testes com `requests` mockado (`monkeypatch`): URL montada `…/json/2/res.partner/search_read`, headers `Authorization` e `X-Odoo-Database`, corpo JSON dos kwargs, `OdooError` em 401/422, ausência da chave na mensagem de erro.
- [ ] **Step 2:** Rodar; esperado: FAIL. Implementar `OdooClient` e `config.py`; rodar; esperado: PASS.
- [ ] **Step 3:** Implementar `tools/discover.py`: dado um termo (ex.: `acesso`), lista modelos de `ir.model` cujo nome/modelo contém o termo e, para o modelo escolhido, imprime `fields_get` (nome, tipo, relação, obrigatório) e os métodos públicos conhecidos do módulo.
- [ ] **Step 4 (depende do Rodrigo):** Rodrigo gera a API key (Preferências > Segurança da conta > Nova chave de API) e cola em `.env`. Rodar `python tools/discover.py acesso`; confirmar com o Rodrigo qual modelo é o cadastro de acesso, qual campo liga ao funcionário, qual guarda a foto, qual guarda o dispositivo e se selecionar o dispositivo exige chamar um método (botão) ou só gravar o campo. Verificar também o modelo de dispositivo e que existe um registro "Ti Teste 01".
- [ ] **Step 5:** Fixar as constantes em `rpa/config.py` com os nomes reais e registrar no design (seção "A descobrir") o que foi encontrado. Se o `onchange` do CPF preencher campos adicionais, listá-los aqui como campos a enviar explicitamente.
- [ ] **Step 6:** Commit `feat: adiciona cliente da api json-2 e descoberta de campos do módulo`.

### Task 4: Regra de negócio, relatório e CLI

**Files:**
- Create: `rpa/processor.py`, `rpa/report.py`, `rpa/cli.py`, `tests/test_processor.py`, `tests/test_report.py`

**Interfaces:**
- Consumes: `Pessoa`, `find_photo`, `OdooClient`, constantes de `config`.
- Produces: `process_pessoa(pessoa, photo_index, client, dispositivo_id: int, dry_run: bool) -> Resultado`, onde `Resultado(cpf_mascarado, nome, status, detalhe)` e `status ∈ {"criado","ja_existia","sem_foto","foto_ambigua","cpf_invalido","funcionario_nao_encontrado","funcionario_ambiguo","erro"}` (em `dry_run`, `"criado"` vira `"criaria"` e nada é gravado); `ReportWriter(path)` que anexa e dá `flush` por linha, e `ReportWriter.ja_processados() -> set[str]`; `cli.main(argv) -> int`.

- [ ] **Step 1:** Testes de `process_pessoa` com `FakeClient`: um teste por status, cada um com a asserção do status e, onde couber, de que **nenhuma** chamada de escrita ocorreu (`cpf_invalido`, `sem_foto`, `foto_ambigua`, `funcionario_nao_encontrado`, `funcionario_ambiguo`, `ja_existia`, `dry_run`). Teste do caminho feliz: um único `create` com funcionário, foto em base64, dispositivo, e chamada do método do dispositivo se o Step 4 da Task 3 concluiu que existe. Teste: exceção do cliente vira `erro` sem derrubar o laço.
- [ ] **Step 2:** Rodar; esperado: FAIL.
- [ ] **Step 3:** Implementar `process_pessoa` na ordem: validar CPF → achar foto → procurar cadastro existente pelo funcionário/CPF (`ja_existia`) → buscar funcionário por CPF (aceitando o CPF com e sem máscara, conforme formato guardado no Odoo, descoberto na Task 3) → `create` → método do dispositivo, se houver.
- [ ] **Step 4:** Implementar `ReportWriter` (CSV `relatorio_AAAAMMDD_HHMMSS.csv`, colunas `cpf,nome,status,detalhe`; teste: grava a cada linha e `ja_processados` lê relatórios anteriores).
- [ ] **Step 5:** Implementar `cli.main` com `--dry-run`, `--limit`, `--situacoes` (padrão `A`), `--excel`, `--fotos`; resumo final com contagem por status; código de saída ≠ 0 se houver `erro`. Teste de `--limit` e `--situacoes` com `FakeClient`.
- [ ] **Step 6:** Rodar `pytest -v`; esperado: tudo PASS.
- [ ] **Step 7:** Commit `feat: implementa cadastro em lote com dry-run, limite e relatório`.

### Task 5: Validação real (você confere)

**Files:**
- Modify: `README.md` (criar) com como configurar `.env` e rodar.

- [ ] **Step 1:** `python -m rpa.cli --dry-run` completo; esperado: 301 linhas processadas, `criaria` ≈ 256 menos as não `A` e as sem funcionário; conferir o resumo com o Rodrigo.
- [ ] **Step 2:** `python -m rpa.cli --limit 1`; Rodrigo abre o registro criado no Odoo e confere vínculo, foto e dispositivo (e, se houver, o envio ao equipamento).
- [ ] **Step 3:** Rodar `--limit 10`, depois a carga completa. Reexecutar para confirmar que só aparece `ja_existia`.
- [ ] **Step 4:** Escrever `README.md` e commit `docs: documenta configuração e uso do rpa`.

---

## Auto-revisão

- Cobertura do design: leitura Excel/fotos (T2), API/vínculo/foto/dispositivo (T3–T4), idempotência e relatório (T4), `--dry-run/--limit/--situacoes` (T4), `.env` (T1/T3), teste de um registro (T5). Não há tarefa de similaridade por decisão.
- Tipos conferidos entre tarefas: `Pessoa`, `find_photo`, `OdooClient`, `Resultado`, `ReportWriter`.
- Dependência externa: Task 3 Step 4 precisa da API key do Rodrigo e da confirmação dos campos.
