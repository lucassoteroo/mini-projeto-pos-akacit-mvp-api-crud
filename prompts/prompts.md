## Capitulo 01

- Promp 01

`Contexto: Estou iniciando uma API Python com FastAPI em um repositorio de produto
Objetivo: Gere um arquivo .gitignore para Python, ambiente virtual, cache de testes e configurações locais do editor
Estilo: Organize por seções com comentarios
Resposta: Forneça apenas o conteúdo do arquivo .gitignore`

- Promp 02

`Contexto: MVP de micro-API para gestão de tarefas com priorização assistida por IA
Objetivo: Escrever um README inicial com objetivo, stack, como rodar localmente e roadmap de releases
Estilo: Markdown simples, direto e profissional
Resposta: Forneça o README completo`

- Prompt 03

`Contexto: Projeto em 3.11+ com FastAPI
Objetivo: Criar um arquivo em app/main.py com uma instância FastAPI e endpoint GET /health retornando status ok e timestamp
Estilo: Tipagem e código limpo
Resposta: Forneça apenas o código de app/main.py`

- Prompt 04

`Contexto: Adicionei estrutura inicial, README, .gitignore e endpoint /health. Veja também outras alterações que não estão aqui listadas
Objetivos: Gerar uma mensagem de commit no padrão conventional commits
Resposta: Apenas uma linha de commit`

## Capitulo 02

- Prompt 01

`Contexto: MVP de microAPI de tarefas para uso de equipe interna
Objetivo: Gerar documento de escopo com objetivo, requisitos funcionais, não funcionais e fora do escopo
Estilo: Linguagem técnica, direta, em markdown
Resposta: Forneça o conteúdo completo de docs/escopo-mvp.md`

- Prompt 02

`Contexto: O produto será entregue em 3 releases: core, qualidade e entrega final
Objetivo: Criar backlog minimo com IDs RF/RT e criterios de aceite
Estilo: Checklist markdown
Resposta: Conteudo docs/backlog.md`

- Prompt 03

`Contexto: FastAPI com camadas API, Service, Repository e componente PriorityAdvise
Objetivo: Gerar diagrama Mermaid de componentes e fluxo de dados
Estilo: Simples, legivel e versionavel
Resposta: Apenas bloco Mermaid`

- Prompt 04

`Contexto: adicionei docs/escopo-mvp.md docs/architecture.mmd e docs/backlog.md
Objetivo: Sugerir 3 mensagens de commit no padrao Conventional Commits
Resposta: Apenas as 3 linhas de commit`

## Capitulo 03

- Prompt 01

`Contexto: API de tarefas em FastAPI para uso interno da equipe
Objetivo: Gerar modelos TaskCreate, TaskUpdate e TaskOut com tipagem e validacoes
Estilo: Pydantic v2, codigo limpo e docstrings curtas
Resposta: Apenas codigo de app/models/task.py`

- Prompt 02

`Contexto: Preciso de persistencia inicial enxuta para viabilizar a primeira release
Objetivo: Criar TaskService que use TaskRepository e PriorityAdvisor
Estilo: Python tipado, sem dependencias externas
Resposta: Codigo completo de app/repositories/task_repository.py`

- Prompt 03

`Contexto: A prioridade da tarefa pode ser sugerida automaticamente
Objetivo: Criar TaskService que use TaskRepository e PriorityAdvisor
Estilo: Separar regra de negocio da camada de API
Resposta: Codigo de app/services/task_service.py`

- Prompt 04

`Contexto: quero rodar sem custo de API quando não houver chave
Objetivo: Implementar PriorityAdvisor com heuristica local e chamada opcional a LLM quando OPENAI_API_KEY existir
Estilo: Falha segura, timeout e fallback obrigatorio
Resposta: Codigo de app/services/priority_advisor.py`

- Prompt 05

`Contexto: FastAPI com TaskService pronto
Objetivo: Criar rotas POST/GET/PUT/DELETE para tarefas com status HTTP corretos e tratamento de 404
Estilo: Router separado em app/api/task_routes.pyj
Resposta: Apenas o codigo do arquivo`

## Capitulo 04

- Prompt 01

`Contexto: Tenho TaskService com CRUD de tarefas
Objetivos: Gerar suite de Pyteste cobrindo criacao, listagem, atualizacao, exclusao e caso de erro por ID inexistente
Estilo: Testes claros, nomes descritivos e fixtures simples
Resposta: Codigo completo de tests/test_task_service.py`

- Prompt 02

`Contexto: PriorityAdvisor possui heuristica local e fallback quando chamada externa falha
Objetivo: Gerar testes para os tres niveis de prioridade e para fallback
Estilo: User monkeypatch quando necessario
Resposta: Codigo de tests/test_priority_advisor.py`

- Prompt 03

`Contexto: API FastAPI com endpoints CRUD de /tasks
Objetivo: Criar testes de rota com TestClient para status 201, 200, 204 e 404
Estilo: Isolar dependencias de repositorio para evitar estado global entre testes
Resposta: Codigo de tests/test_task_routes.py`

- Prompt 04

`Analise os arquivos app/service/task_service.py e app/repositories/task_repository.py
Objetivo: sugerir refatoração com foco em DRY e SRP sem mudar comportamento externo
Resposta: 1) lista de mudança propostas 2) patch sugerido por arquivo`

- Prompt 05

`Contexto: MVP de micro-API de tarefas com prioridade assistida por IA
Objetivo: Gerar README completo com instalacao, execucao, testes, arquitetura, uso da IA, limitacoes e proximos passos
Estilo: Markdown profissional e objetivo
Resposta: README inteiro`

## Capitulo 05

- Prompt 01

`Contexto: Projeto FastAPI com comandos de instalar dependencias, executar API e rodar testes
Objetivo: Gerar Makefile com targets install, tun e test
Estilo: Simples e portavel
Resposta: Conteudo completo de Makefile`

- Prompt 02

`Contexto: O projeto usaa integracao opcional de LLM
Objetivo: Criar arquivo .env.example com variacoes necessarias e valores placeholder seguros
Estilo: Minimalista
Resposta: Gere o arquivo com seu conteudo apenas`

- Prompt 03

`Analise meu README e responda:

1. O que falta para ser reproduzivel em maquina limpa?
2. Quais secoes estap fracas para onboarding tecnico?
3. Como melhorar a secao de uso de IA?
   Resposta em checklist objetivo`
