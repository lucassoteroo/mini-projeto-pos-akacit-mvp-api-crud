# Escopo - MVP: MicroAPI de Tarefas (Prioritização Assistida por IA)

## Objetivo

Entregar um MVP de uma microAPI para criação, leitura, atualização e remoção de tarefas, com um endpoint dedicado à priorização assistida por IA. O objetivo é prover uma API simples, testável e integrável a workflows internos para gerenciamento de fila de trabalho.

## Público-alvo

- Equipes internas que precisam gerenciar tarefas e priorizá-las automaticamente com base em regras e sinais de negócio.

## Entrega do MVP (escopo)

- API REST com endpoints CRUD para `tasks`.
- Endpoint `/tasks/{id}/prioritize` que recebe um contexto mínimo e retorna prioridade sugerida pela rotina de IA (mock ou integração simples).
- Persistência básica com SQLite (configurável para Postgres em ambientes de produção).
- Documentação mínima via OpenAPI (FastAPI docs).
- Testes unitários básicos e CI simples (ex.: GitHub Actions).

## Requisitos Funcionais (RF)

- RF-001: Criar tarefa — POST /tasks
  - Campos mínimos: `title`, `description` (opcional), `due_date` (opcional), `metadata` (opcional)
  - Aceitação: retorna `201` e o recurso criado com `id`.

- RF-002: Listar tarefas — GET /tasks
  - Suporta paginação e filtros básicos (`status`, `priority`).
  - Aceitação: retorna `200` com lista paginada.

- RF-003: Recuperar tarefa — GET /tasks/{id}
  - Aceitação: retorna `200` com o recurso quando existir, `404` quando não.

- RF-004: Atualizar tarefa — PATCH /tasks/{id}
  - Permite atualizar `status`, `priority`, `title`, `description`.
  - Aceitação: retorna `200` e recurso atualizado.

- RF-005: Deletar tarefa — DELETE /tasks/{id}
  - Aceitação: retorna `204` em sucesso.

- RF-006: Health check — GET /health
  - Aceitação: retorna `200` com `status: ok` e `timestamp`.

- RF-007: Priorizar tarefa — POST /tasks/{id}/prioritize
  - Recebe contexto mínimo (ex.: carga de trabalho, prazo, importância) e retorna `suggested_priority` (ex.: alta/média/baixa) e um `score` numérico.
  - Aceitação: retorna `200` com sugestão; em MVP pode ser um mock determinístico testável.

## Requisitos Não Funcionais (RNF)

- RNF-001: Tipagem e validação de payloads (Pydantic) — entradas rejeitadas com `400`.
- RNF-002: Tempo de resposta médio < 200ms para endpoints CRUD em ambiente local.
- RNF-003: Logs suficientes para auditoria mínima (request id, status, erros).
- RNF-004: Cobertura de testes unitários mínima de 60% para o código do domínio.
- RNF-005: Aplicação containerizável (Dockerfile simples).
- RNF-006: Configuração via variáveis de ambiente (`DATABASE_URL`, `AI_API_KEY`, `ENV`).

## Fora do Escopo (MVP)

- Autenticação/Autorização complexa (OAuth2/OIDC) — só autenticação mínima ou none para MVP.
- UI/webapp de gerenciamento — apenas API.
- Pipelines de ML/treinamento da IA — a priorização pode usar regras simples ou um serviço externo mockado.
- Escalonamento automático, métricas avançadas e monitoramento APM completo.

## Critérios de Aceitação do MVP

- Repositório contendo código da API com `app/main.py` e endpoints definidos.
- `requirements.txt` e `.venv` configurados para execução local.
- Testes automatizados executáveis via `pytest` com resultados verdes para casos críticos.
- Documentação mínima acessível via `/docs` (OpenAPI) em execução local.
- Endpoint de priorização retornando resultados determinísticos para cenários de teste.

## Restrições e Premissas

- Presume-se equipe interna com conhecimento para executar a API localmente.
- MVP usa SQLite por simplicidade; migração para Postgres fica para versões posteriores.
- Integração com provedores de IA é opcional no MVP — uma implementação de mock (ou regra determinística) é aceitável desde que testável.

## Próximos passos recomendados

- Implementar os endpoints prioritários (RF-001 a RF-007) e testes associados.
- Adicionar CI básico que execute `pip install -r requirements.txt` e `pytest`.
- Criar um `examples/` com chamadas curl para priorização e CRUD de tarefas.
