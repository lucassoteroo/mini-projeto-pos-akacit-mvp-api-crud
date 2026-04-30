# Backlog Mínimo (Checklist)

## Release: Core

- [ ] RF-001: API CRUD de tarefas (POST/GET/PATCH/DELETE)
  - Critérios: endpoints implementados; persistência SQLite; retornos 200/201/204 conforme especificado.
- [ ] RF-002: Health check `/health`
  - Critérios: retorna `200` com `status: ok` e `timestamp`.
- [ ] RF-003: Endpoint de priorização `/tasks/{id}/prioritize`
  - Critérios: aceita payload mínimo, retorna `suggested_priority` e `score` (mock determinístico aceitável).
- [ ] RF-004: Modelagem de `Task` com validação Pydantic
  - Critérios: campos obrigatórios/opcionais validados; testes unitários cobrindo validações.
- [ ] RF-005: Persistência e migrations mínimas (SQLite)
  - Critérios: CRUD persiste dados localmente; documentação de `DATABASE_URL`.
- [ ] RF-006: Testes unitários básicos (domínio + endpoints críticos)
  - Critérios: `pytest` executa e cobre casos críticos (ex.: criação, leitura, priorização mock).

## Release: Qualidade

- [ ] RT-101: Lint, formatter e type checking
  - Critérios: `ruff`/`black`/`isort` e `mypy` ou checagem de tipos configurados; pipeline CI executando checks.
- [ ] RT-102: Pipelines CI (GitHub Actions)
  - Critérios: workflow instala deps, roda linters e `pytest` em PRs.
- [ ] RT-103: Cobertura de testes ampliada
  - Critérios: cobertura >= 60% no código do domínio; testes de integração básicos usando `httpx`.

## Release: Entrega Final

- [ ] RT-201: Integração com serviço de priorização IA (opcional)
  - Critérios: integração real com provider (ou adapter) e variáveis de ambiente seguras (`AI_API_KEY`).
- [ ] RT-202: Migração para PostgreSQL e configuração de deploy
  - Critérios: Dockerfile e exemplos de `docker-compose` ou manifest para deploy; `DATABASE_URL` configurável.
- [ ] RT-203: Documentação e exemplos de uso
  - Critérios: `README` atualizado com exemplos `curl`, `/docs` acessível, exemplos em `examples/`.

## Notas rápidas
- IDs RF = Requisito Funcional (produto/negócio); RT = Requisito Técnico/qualidade.
- Priorizar RFs essenciais no sprint inicial; empacotar RTs para o ciclo de qualidade.
