# RPA de cadastro no módulo de controle de acesso (Odoo) — design

Data: 2026-12-15 · Status: aprovado pelo Rodrigo

## Intenção
Migrar para o módulo customizado de controle de acesso do Odoo as pessoas do sistema antigo, sem digitação manual. Fontes: Excel (nome, CPF, departamento, chapa, situação) e pasta de fotos (uma pasta por pessoa, com um `.jpg`).

## Objetivos
- Para cada linha do Excel: achar o funcionário pelo CPF, criar o cadastro de acesso vinculado a ele, anexar a foto e selecionar o dispositivo **"Ti Teste 01"**.
- Reexecutável sem duplicar (CPF já cadastrado = pular).
- Relatório CSV por linha com o resultado.

## Não objetivos
- Não cria nem altera funcionários. Não apaga nada. Não envia fotos de quem não está no Excel.
- Não casa fotos por similaridade (decidido: pular quem não tem foto idêntica).

## Contexto levantado
- Odoo 19.0 Enterprise, servidor interno `https://odoo.gruposmi.com.br`, API JSON-2 (`/json/2/<modelo>/<método>`, `Authorization: Bearer <API key>`, header `X-Odoo-Database`). `/jsonrpc` está obsoleto no 19.
- Excel `C:\temp\incontrol\Colaboradores por departamento matriz.xlsx`: 301 linhas, CPFs válidos e únicos, nomes únicos. Situação `A` em 279 linhas.
- Fotos `C:\temp\incontrol\<NOME>\<NOME>.jpg`: 656 pastas; 256 dos 301 nomes casam após normalizar (maiúscula/acento). Ignorar a pasta `_to_delete`.

## Abordagens consideradas
- **A) API JSON-2 (escolhida):** rápida, estável, idempotente.
- B) Automação de tela (Playwright): fiel ao que se faz hoje, porém lenta e frágil. Fica de reserva se algum passo não funcionar pela API.
- C) Híbrida: só se um botão do dispositivo exigir a interface.

## Decisões
- Python, `requests`, `openpyxl`; segredos em `.env` (nunca no código nem no chat).
- Normalização de CPF (só dígitos) e de nome (sem acento, maiúsculo, espaços colapsados) para casar foto.
- Linha sem foto idêntica: **pula** e registra `sem_foto` no relatório.
- Funcionário não encontrado pelo CPF: não cria; registra `funcionario_nao_encontrado`.
- Por padrão processa só situação `A`; opção `--situacoes` para incluir outras (**premissa do assistente, não confirmada pelo Rodrigo**).
- Opções: `--dry-run` (não grava), `--limit N`.
- Dispositivo fixo "Ti Teste 01", parâmetro de configuração.

## A descobrir na implementação
- Nomes técnicos do modelo de acesso, do campo CPF no funcionário e do campo/relação do dispositivo (via `fields_get` com a API key).
- Se selecionar o dispositivo só grava o vínculo ou aciona um método (botão) de envio ao equipamento; se acionar, chamar o método pela API.
- Lógica do `onchange` do CPF: replicar explicitamente os campos que ele preenche.
- Primeiro teste real com **um** registro, conferido por você no Odoo.
