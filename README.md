# MVP — Micro‑API de Tarefas com Prioritização Assistida por IA

Uma micro‑API REST para gestão de tarefas (CRUD) com sugestão automática de prioridade baseada em heurística local e opção de integração com LLMs.

---

## Visão rápida (Quickstart)

Requisitos mínimos: `python3.14` e `git`.

1. Clone o repositório:

```bash
git clone <repo-url>
cd laboratorio-projeto
```

2. Crie e ative um virtualenv (Unix/macOS):

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Instale dependências:

```bash
pip install -r requirements.txt
```

4. Copie o exemplo de variáveis e ajuste se necessário:

```bash
cp .env.example .env
# editar .env para adicionar OPENAI_API_KEY se desejar usar LLM
```

5. Crie o diretório de dados (se necessário):

```bash
mkdir -p data
```

6. Rodar localmente (desenvolvimento):

```bash
uvicorn app.main:app --reload --port 8000
```

Health check:

```bash
curl http://127.0.0.1:8000/health
```

Observação: há um `Makefile` com targets úteis: `make install`, `make tun`, `make test`.

---

## Testes

Rodar a suíte de testes com coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

Para rodar apenas um arquivo de testes:

```bash
pytest tests/test_task_service.py -q
```

---

## Arquitetura (resumo)

- Camadas:
  - API: `app/api/task_routes.py` — rotas, injeção de dependência (TaskService).
  - Service: `app/services/task_service.py` — lógica de domínio, conversões para `TaskOut`.
  - Repository: `app/repositories/task_repository.py` — persistência SQLite e (de)serialização de metadata.
  - PriorityAdvisor: `app/services/priority_advisor.py` — heurística local + tentativa de LLM (opcional).
  - Utils: `app/utils/datetime_utils.py` — helpers de data ISO.

Fluxo: Request → Router → `TaskService` → `TaskRepository`. Sugestões de prioridade via `PriorityAdvisor`.

---

## Endpoints principais (exemplos)

- Criar task (POST):

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H 'Content-Type: application/json' \
  -d '{"title": "Comprar leite", "description": "Ir ao mercado"}'
```

- Listar tasks (GET):

```bash
curl http://127.0.0.1:8000/tasks
```

- Atualizar (PUT):

```bash
curl -X PUT http://127.0.0.1:8000/tasks/1 \
  -H 'Content-Type: application/json' \
  -d '{"title":"Atualizado","status":"done"}'
```

---

## Uso da IA (PriorityAdvisor)

Resumo:

- A priorização baseia‑se em uma heurística local `_heuristic_score` (sempre disponível).
- Se `OPENAI_API_KEY` estiver presente, o `PriorityAdvisor` tentará uma chamada ao endpoint de Chat Completions via `httpx`.
- Qualquer erro/timeout/resposta não-parseável aciona fallback para a heurística — comportamento seguro.

Variáveis de configuração (veja `.env.example`):

- `OPENAI_API_KEY` — chave da API (deixe vazio para usar apenas heurística).
- `OPENAI_MODEL` — modelo (ex.: `gpt-4o`, `gpt-3.5-turbo`).
- `LLM_TIMEOUT` — timeout em segundos (padrão: `3.0`).

Testando localmente/sem custo:

- Para desativar LLM e testar heurística: deixe `OPENAI_API_KEY` em branco.
- Para testes automatizados, o código usa tratamento seguro; você pode mockar `httpx.Client` nos testes.

Comportamento esperado do LLM:

- O LLM deve retornar um JSON com `{ "suggested_priority": "low|medium|high", "score": 0.0-1.0 }`.
- O código tenta extrair JSON mesmo se o LLM responder com texto explicativo (regex extraction).

Observações operacionais:

- Não commit suas chaves (`OPENAI_API_KEY`) — use `.env`, variáveis do ambiente, ou um secret manager.
- Monitore latência/custos de chamadas LLM e ajuste `LLM_TIMEOUT` conforme necessário.

---

## Troubleshooting rápido

- `sqlite3.OperationalError: unable to open database file`: crie `data/` e verifique permissões.
- `httpx` ausente: instalar dependência ou deixar `OPENAI_API_KEY` vazio para pular LLM.
- Resposta LLM não-JSON: verifique logs (o conteúdo bruto retornado por `choices[0].message.content`).

---

## Próximos passos sugeridos

1. Incluir um workflow CI (GitHub Actions) que rode `pytest` e publique cobertura.
2. Documentar exemplos de payloads em `docs/` e exemplos práticos de uso do PriorityAdvisor.
3. Adicionar instruções de deploy (Docker / Kubernetes) se for necessário executar em produção.

---

## Como contribuir

- Fork → branch de feature → PR com testes e descrição clara.
- Use `conventional commits` para mensagens de commit.

---

Referências rápidas:

- [app/main.py](app/main.py)
- [app/api/task_routes.py](app/api/task_routes.py)
- [app/services/task_service.py](app/services/task_service.py)
- [app/repositories/task_repository.py](app/repositories/task_repository.py)
- [app/services/priority_advisor.py](app/services/priority_advisor.py)
- [`tests/`](tests/)
