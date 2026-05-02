# MVP — Micro‑API de Tarefas com Prioritização Assistida por IA

Uma micro‑API REST para gestão de tarefas (CRUD) com sugestão automática de prioridade baseada em heurística local e opção de integração com LLMs.

---

## Stack

- Python 3.14+
- FastAPI
- Pydantic v2
- SQLite (persistência leve)
- pytest (testes)
- httpx (opcional, para chamadas LLM)

---

## Instalação

1. Criar ambiente virtual:

```bash
python -m venv .venv
```

2. Ativar (Windows):

```powershell
.venv\Scripts\Activate.ps1
# ou
.venv\Scripts\activate.bat
```

3. Instalar dependências:

```bash
pip install -r requirements.txt
```

---

## Executar localmente

Rodar servidor de desenvolvimento:

```bash
uvicorn app.main:app --reload --port 8000
```

Health check: `GET /health` (veja [app/main.py](app/main.py)).

---

## Testes

Executar suíte de testes:

```bash
python -m pytest -q
```

Testes incluídos:

- `tests/test_task_service.py` — cobertura do serviço (CRUD, erros)
- `tests/test_priority_advisor.py` — heurística e fallback LLM
- `tests/test_task_routes.py` — testes de rota com `TestClient`

---

## Arquitetura (resumo)

- Camadas:
  - API: `app/api/task_routes.py` — rotas, injeção de dependência (TaskService).
  - Service: `app/services/task_service.py` — lógica de domínio, conversões para `TaskOut`.
  - Repository: `app/repositories/task_repository.py` — persistência SQLite e (de)serialização de metadata.
  - PriorityAdvisor: `app/services/priority_advisor.py` — heurística local + tentativa de LLM (opcional).
  - Utils: `app/utils/datetime_utils.py` — helpers de data ISO.

- Fluxo: Request → Router → `TaskService` → `TaskRepository`. Sugestões de prioridade via `PriorityAdvisor`.

---

## Endpoints principais

- `POST /tasks` — criar tarefa (201) e cabeçalho `Location` com recurso criado.
- `GET /tasks` — listar tarefas.
- `GET /tasks/{id}` — obter tarefa (404 se não existir).
- `PUT /tasks/{id}` — atualizar tarefa (404 se não existir).
- `DELETE /tasks/{id}` — remover tarefa (204 ou 404).

---

## Uso da IA (PriorityAdvisor)

- A priorização é calculada por uma heurística local (`_heuristic_score`).
- Se `OPENAI_API_KEY` estiver definida, o `PriorityAdvisor` tenta uma chamada ao endpoint de Chat Completions (via `httpx`).
- Em caso de timeout, erro de rede ou resposta não parseável, o componente sempre faz fallback para a heurística (comportamento seguro).

Ativar chamadas LLM definindo a variável de ambiente:

```bash
export OPENAI_API_KEY=sk_xxx
export OPENAI_MODEL=gpt-4o
```

---

## Limitações e observações

- Persistência é SQLite — adequada para protótipos; para produção recomendo PostgreSQL e migração de schema.
- Heurística simples: use logs e métricas antes de confiar totalmente nas prioridades sugeridas.
- Chaves LLM não devem ser comitadas; mantenha em variáveis de ambiente/secret manager.

---

## Próximos passos sugeridos

1. Adicionar CI (GitHub Actions) para rodar `pytest` em PRs.
2. Extrair interface de repositório e adicionar implementação PostgreSQL/ORM.
3. Adicionar autenticação/autorizações aos endpoints.
4. Registrar decisões de priorização (audit trail) e métricas de confiança.
5. Documentar exemplos de payloads em `docs/` e gerar releases.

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
