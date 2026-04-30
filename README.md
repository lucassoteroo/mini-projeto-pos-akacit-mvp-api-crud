# MVP - Micro-API de Gestão de Tarefas (Prioritização Assistida por IA)

## Descrição

Micro-API simples para gestão de tarefas com suporte a priorização assistida por IA. Fornece endpoints para criar, listar, atualizar e priorizar tarefas, pensado para integração em workflows internos.

## Stack

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic
- (opcional) Um cliente de ML/IA para prioridades

## Requisitos

- Python 3.11 ou superior
- (opcional) Docker

## Como rodar localmente

1. Criar e ativar ambiente virtual:

PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

CMD:

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

2. Instalar dependências (exemplo):

```powershell
pip install -r requirements.txt
```

3. Rodar a API em modo de desenvolvimento:

```powershell
uvicorn app.main:app --reload --port 8000
```

## Endpoints principais (exemplo)

- GET /health — checagem de saúde
- GET /tasks — lista tarefas
- POST /tasks — cria tarefa
- PATCH /tasks/{id} — atualiza tarefa (status, prioridade)
- POST /tasks/{id}/prioritize — solicita priorização assistida por IA

## Variáveis de ambiente

- `DATABASE_URL` — conexão com banco (sqlite/postgres)
- `AI_API_KEY` — chave para serviço de priorização (se aplicável)

## Testes

Usar `pytest` para executar os testes:

```powershell
pytest
```

## Roadmap de releases

- Release 0.1 (Core): Endpoints CRUD de tarefas, persistência básica (SQLite), testes unitários mínimos.
- Release 0.2 (Qualidade): Validação e cobertura de testes ampliada, CI (GitHub Actions), linter e type checking.
- Release 1.0 (Entrega): Integração com serviço de IA para priorização em produção, migração para PostgreSQL, documentação completa e configuração de deploy (Docker).

## Contribuição

- Abra issues para bugs e melhorias.
- Siga o padrão de commits `conventional commits` para PRs.

## Notas finais

Este README é um ponto de partida; posso adicionar `requirements.txt`, exemplos de .env, ou um workflow de CI se desejar.
