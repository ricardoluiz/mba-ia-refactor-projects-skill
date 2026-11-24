# Desafio — Skills de Refatoração Arquitetural

Este repositório contém a skill **`refactor-arch`** e a aplicação dos seus três projetos alvo. A implementação usa Claude Code `.claude/skills/refactor-arch/`; o mesmo conjunto pode ser copiado para cada projeto por não depender de uma stack específica.

## Análise Manual

### 1. `code-smells-project` — E-commerce/Flask

| Severidade | Arquivo/Linha pré-refatoração | Problema e justificativa |
|---|---|---|
| CRITICAL | `app.py:51-69` | Endpoint `/admin/query` executa SQL informado pelo usuário, permitindo controle arbitrário do banco. |
| CRITICAL | `models.py:25-145,204-278` | SQL concatenado em várias operações permite SQL Injection. |
| CRITICAL | `app.py:8-9,87-89` | Secret key hardcoded e debug habilitado expõem credenciais e recursos de diagnóstico. |
| CRITICAL | `models.py:1-278` | God file concentra persistência, regras de negócio, relatórios e serialização. |
| HIGH | `models.py:69-145` | Senhas são armazenadas e comparadas em texto puro. |
| MEDIUM | `models.py:177-200,217-236` | Queries de pedidos disparam consultas adicionais por cada item, caracterizando N+1. |
| MEDIUM | `app.py:44-49` | Rota administrativa apaga tabelas inteiras sem autenticação. |
| LOW | `controllers.py:50-53,203-206` | Categorias/status e limites são literais duplicados. |
| LOW | `controllers.py:7-10,238-258` | Prints e health check vazam detalhes internos e exceções. |

### 2. `ecommerce-api-legacy` — LMS/Node-Express

| Severidade | Arquivo/Linha pré-refatoração | Problema e justificativa |
|---|---|---|
| CRITICAL | `src/utils.js:1-7` | DB password e gateway key estão hardcoded no código-fonte. |
| CRITICAL | `src/AppManager.js:5-139` | God class centraliza banco, seed, rotas, pagamento e relatórios. |
| CRITICAL | `src/utils.js:16-22` | Hash próprio com Base64 é fraco e inadequado para senhas. |
| HIGH | `src/utils.js:10-14` | Cache e receita são estado global mutável. |
| HIGH | `src/AppManager.js:29-82` | Checkout usa callbacks profundamente aninhados e sem transação completa. |
| MEDIUM | `src/AppManager.js:93-126` | Relatório financeiro gera consultas repetidas por matrícula. |
| MEDIUM | `src/AppManager.js:132-138` | Exclusão de usuário deixa matrículas e pagamentos órfãos. |
| LOW | `src/AppManager.js:31-35` | Campos abreviados (`usr`, `eml`, `pwd`, `c_id`) reduzem legibilidade. |
| LOW | `src/utils.js:13-14` | Cache/log e nomes genéricos dificultam manutenção. |

### 3. `task-manager-api` — Task Manager/Flask

| Severidade | Arquivo/Linha pré-refatoração | Problema e justificativa |
|---|---|---|
| CRITICAL | `app.py:12-13` | Secret key da aplicação está hardcoded. |
| CRITICAL | `models/user.py:28-33` | Senhas usam MD5 sem salt e o método `to_dict()` expõe o campo de senha. |
| CRITICAL | `routes/user_routes.py:203-212` | Login gera token fake sem assinatura ou autenticação real. |
| HIGH | `routes/task_routes.py:1-298` | Routes acumulam validação, ORM, serialização e workflow. |
| HIGH | `routes/user_routes.py:29,94,136,155` | `Query.get()` é API legada e repetida; deve migrar para `db.session.get()`. |
| MEDIUM | `routes/report_routes.py:53-67` | Relatórios fazem consultas individuais por usuário/task. |
| MEDIUM | `routes/task_routes.py:10-59` | Coleções não possuem paginação e podem carregar toda a tabela. |
| LOW | `models/task.py:15-16` | `datetime.utcnow()` é ingênuo e marcado deprecado em versões recentes do Python. |
| LOW | `routes/task_routes.py:79-91` | Limites e prioridades são literais repetidos apesar de utilitários existentes. |

## Construção da Skill

### Decisões de design

A skill foi separada em cinco referências Markdown:

- `project-analysis.md`: heurísticas agnósticas para detectar linguagem, framework, banco e arquitetura.
- `anti-pattern-catalog.md`: catálogo com severidades, sinais de detecção e APIs obsoletas.
- `report-template.md`: formato obrigatório, ordenação e local de saída.
- `mvc-guidelines.md`: responsabilidades das camadas Models, Views/Routes, Controllers, configuração e middleware.
- `refactoring-playbook.md`: mais de oito transformações antes/depois.

O `SKILL.md` implementa três fases explicitamente sequenciais. A Fase 2 não altera arquivos e termina em uma pausa obrigatória por confirmação. A Fase 3 preserva contratos HTTP enquanto cria uma composição raiz, configuração externa, models/repositories, routes, controllers e error handlers.

A agnosticidade vem de regras baseadas em sinais de código e manifests, não em nomes específicos: detecta manifests para stack, SQL/ORM para persistência e arquivos/rotas para arquitetura. Em Flask a separação usa Blueprints; em Express usa routers/functions de controller. Framework-native conventions são mantidas quando adequadas.

Principais desafios: preservar endpoints enquanto se elimina SQL inseguro, diferenciar API realmente deprecated de framework apenas antigo, e adaptar um projeto já parcialmente organizado sem recriá-lo desnecessariamente.

## Execução da Skill

Pré-requisitos:

```bash
python3 -m pip install -r code-smells-project/requirements.txt
python3 -m pip install -r task-manager-api/requirements.txt
# Node.js/npm é necessário para o projeto Express
```

Claude Code:

```bash
cd code-smells-project
claude '/refactor-arch'

cd ../ecommerce-api-legacy
claude '/refactor-arch'

cd ../task-manager-api
claude '/refactor-arch'
```

A skill deve ser confirmada na pergunta da Fase 2 antes da Fase 3.

## Resultados

### Estrutura antes/depois

| Projeto | Antes | Depois |
|---|---|---|
| E-commerce | app.py, controllers.py, models.py, database.py monolítico | `config/`, `models/repositories.py`, `controllers.py`, `routes/api_routes.py`, `middlewares/`, entry point `app.py` |
| LMS Express | `app.js` e `AppManager.js` concentrando tudo | `config/`, `models/database.js`, `routes/apiRoutes.js`, `controllers/`, entry point `app.js` |
| Task Manager | models/routes/services/utils parcialmente separados | configuração centralizada, handler central de erros, hash seguro, entry point claro com `create_app()` |

### Relatórios

- `reports/audit-project-1.md`: 13 findings — 4 CRITICAL, 3 HIGH, 3 MEDIUM, 3 LOW.
- `reports/audit-project-2.md`: 13 findings — 4 CRITICAL, 3 HIGH, 3 MEDIUM, 3 LOW.
- `reports/audit-project-3.md`: 12 findings — 3 CRITICAL, 3 HIGH, 3 MEDIUM, 3 LOW.

### Checklist de Validação

#### Projeto 1 — E-commerce

- [x] Linguagem Python detectada.
- [x] Framework Flask detectado.
- [x] Domínio de e-commerce descrito.
- [x] 4 arquivos-fonte originais analisados.
- [x] Relatório usa o template e severity.
- [x] Findings possuem arquivo e linha pré-refatoração.
- [x] Fase 2 encontra mais de 5 findings.
- [x] Fase 2 contém deprecated findings/evidência adequada.
- [x] Fase 2 foi pausada antes da Fase 3.
- [x] Estrutura MVC criada.
- [x] Configuração e secret extraídos.
- [x] SQL parametrizado em models/repositories.
- [x] Routes separadas.
- [x] Controllers concentram fluxo.
- [x] Error handling centralizado.
- [x] Entry point claro.
- [x] Boot confirmado via test client Flask.
- [x] `/`, `/health`, `/produtos`, `/usuarios`, `/pedidos`, `/relatorios/vendas` e POST `/produtos` confirmados com HTTP 200/201.

#### Projeto 2 — LMS Express

- [x] Linguagem JavaScript/Node detectada.
- [x] Framework Express detectado.
- [x] Domínio LMS/checkout descrito.
- [x] Estrutura e endpoints originais mapeados.
- [x] Relatório possui mais de 5 findings ordenados.
- [x] Findings têm arquivo e linha.
- [x] Credenciais, God class, hash fraco e estado global foram encontrados.
- [x] Fase 2 foi pausada antes da Fase 3.
- [x] Configuração, models, routes, controllers e entry point separados.
- [x] SQL usa parâmetros para as operações principais.
- [ ] Boot HTTP não pôde ser executado neste ambiente porque `node`/`npm` não estão instalados ou no PATH. A sintaxe foi preparada para Node moderno, mas o critério definitivo permanece pendente até execução em ambiente Node.
- [ ] Endpoints Express devem ser confirmados no ambiente com Node antes do commit final de entrega.

#### Projeto 3 — Task Manager

- [x] Python/Flask detectado.
- [x] Domínio Task Manager identificado.
- [x] Estrutura parcialmente organizada analisada.
- [x] 12 findings documentados com severidade e linhas.
- [x] Hardcoded secret, MD5, token fake e APIs legadas encontrados.
- [x] Fase 2 possui pausa explícita antes da Fase 3.
- [x] Configuração extraída para `config/settings.py`.
- [x] Senhas usam hash Werkzeug seguro.
- [x] SMTP/secret removidos de valores hardcoded.
- [x] Entry point com `create_app()` centraliza composição.
- [x] Error handling centralizado.
- [x] Seed executado com 3 usuários, 4 categorias e 10 tasks.
- [x] `/`, `/health`, `/tasks`, `/users`, `/categories`, `/reports/summary` e `/tasks/stats` respondem HTTP 200 via test client.

### Observações

Os projetos Flask foram validados. O projeto Express foi refatorado estruturalmente, mas o ambiente Linux disponível não contém runtime Node no PATH; antes de publicação pública deve-se instalar Node.js e executar `npm install && npm start`, além dos testes em `api.http`.

## Como validar

```bash
cd code-smells-project
python3 app.py
curl http://localhost:5000/health
curl http://localhost:5000/produtos

cd ../task-manager-api
python3 seed.py
python3 app.py
curl http://localhost:5000/health
curl http://localhost:5000/tasks

cd ../ecommerce-api-legacy
npm install
npm start
curl http://localhost:3000/api/admin/financial-report
```

Os relatórios completos estão em `reports/audit-project-{1,2,3}.md`.
