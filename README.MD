# Todo List API

API REST para gerenciamento de tarefas e usuários, desenvolvida com FastAPI, SQLAlchemy e Pydantic.

## Projeto e arquitetura em camadas

O projeto separa HTTP, regras de negócio e persistência:

- `app/api/routers`: endpoints FastAPI; recebem e validam requisições e chamam serviços.
- `app/schemas`: contratos JSON, validação de entrada e formato de saída. Os nomes dos campos são convertidos para `camelCase` nas respostas.
- `app/services`: regras de negócio para usuários, tarefas e cálculo de Analytics.
- `app/repositories`: consultas e gravação no banco via SQLAlchemy.
- `app/models`: entidades `User` e `Task`, enums e regras próprias das entidades.
- `app/core`: configuração, segurança, datas e exceções de domínio.
- `app/db`: engine, sessões e criação das tabelas.

O fluxo principal é rota → serviço → repositório → banco. Na inicialização, a aplicação valida `JWT_SECRET` e cria as tabelas ausentes. A documentação interativa fica em `/docs`.

## Pré-requisitos e instalação

Requisitos: Python 3.10 ou superior e pip. Para usar PostgreSQL, também é necessária uma instância PostgreSQL acessível.

Na raiz do repositório, instale as dependências:

```bash
cd todo-list-backend
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
```

Configure as variáveis de ambiente antes de iniciar. `JWT_SECRET` deve ter pelo menos 32 caracteres. Gere um segredo com:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Crie um arquivo `.env` na pasta `todo-list-backend`, defina `DATABASE_URL` conforme um dos caminhos abaixo e inclua `JWT_SECRET=<segredo-gerado>`. Opcionalmente, configure `JWT_EXPIRE_MINUTES` (padrão: `120`) e `CORS_ORIGINS` (origens separadas por vírgula).

Inicie localmente:

```bash
uvicorn app.main:app --reload
```

A API ficará em `http://127.0.0.1:8000`; a interface OpenAPI estará em `http://127.0.0.1:8000/docs`.

## Banco de dados

### Caminho 1: SQLite local

Use um arquivo local persistente, por exemplo:

```dotenv
DATABASE_URL=sqlite:///./todo.db
JWT_SECRET=<segredo-gerado>
```

O arquivo `todo.db` será criado na pasta de execução da aplicação. Para um banco descartável em memória, o SQLAlchemy também aceita `sqlite://`, mas os dados não persistem após o processo terminar.

### Caminho 2: PostgreSQL no Render

Crie um PostgreSQL no Render e copie a URL de conexão interna fornecida pelo serviço para a variável `DATABASE_URL` do serviço web. Se a aplicação estiver fora da rede privada do Render, use a URL externa. Em algumas configurações, URLs iniciadas por `postgres://` precisam ser ajustadas para `postgresql+psycopg://` para usar o driver instalado pelo projeto.

Cadastre também `JWT_SECRET` como variável de ambiente do serviço web; opcionalmente defina `JWT_EXPIRE_MINUTES`. Não versione `.env` nem publique o segredo. Na inicialização, o backend cria as tabelas que ainda não existirem.

## Autenticação

1. Cadastre uma conta em `POST /users`.
2. Envie e-mail e senha para `POST /users/login`.
3. Copie `accessToken` da resposta. O token JWT é assinado com HS256 e expira conforme `JWT_EXPIRE_MINUTES`.
4. Envie-o nas rotas protegidas no cabeçalho `Authorization: Bearer <accessToken>`.

Exemplo de login:

```http
POST /users/login
Content-Type: application/json

{"email":"ana@example.com","password":"senha123"}
```

Exemplo de cabeçalho:

```http
Authorization: Bearer eyJ...
```

Senhas são armazenadas usando bcrypt. O endpoint `/users/me` retorna os dados do usuário autenticado. Sem token ou com token inválido/expirado, a API responde `401`.

## Endpoints disponíveis

| Método | Caminho | Autenticação | Descrição |
|---|---|---|---|
| `GET` | `/` | Não | Verifica se a API está no ar e informa `/docs`. |
| `POST` | `/users` | Não | Cadastra usuário; retorna `201`. |
| `POST` | `/users/login` | Não | Confere credenciais e retorna token e usuário. |
| `GET` | `/users/me` | Bearer | Consulta o usuário do token atual. |
| `POST` | `/tasks` | Bearer | Cria tarefa para o usuário; retorna `201`. |
| `GET` | `/tasks` | Bearer | Lista tarefas do usuário com filtros e ordenação. |

A listagem aceita `status` (`pending` ou `completed`), `priority` (`low`, `medium`, `high`, `urgent`), `deadlineAt` (data limite em `AAAA-MM-DD`), `search` (trecho do título), `order_by` (`createdIn`, `deadline`, `priority`) e `order` (`asc`, `desc`). A ordenação padrão é `createdIn` descendente. A resposta inclui o cabeçalho `X-Total-Count`.

## Contrato JSON

Os exemplos abaixo usam os nomes JSON de saída (`camelCase`). Campos de entrada também aceitam os nomes em `camelCase` ou `snake_case`.

Cadastro (`POST /users`):

```json
{"name":"Ana Silva","email":"ana@example.com","password":"senha123"}
```

Nome: 1–120 caracteres; e-mail válido; senha: ao menos 6 caracteres e no máximo 72 bytes UTF-8. A resposta contém `id`, `name`, `email` e `createdAt`, nunca a senha ou seu hash.

Login (`POST /users/login`):

```json
{"email":"ana@example.com","password":"senha123"}
```

Resposta resumida:

```json
{
  "accessToken":"<jwt>",
  "tokenType":"bearer",
  "expiresAt":"2026-11-26T18:00:00Z",
  "user":{"id":1,"name":"Ana Silva","email":"ana@example.com","createdAt":"2026-11-26T16:00:00Z"}
}
```

Criação de tarefa (`POST /tasks`):

```json
{"title":"Estudar FastAPI","priority":"high","deadline":"2026-12-01"}
```

`title` é obrigatório (1–200 caracteres); `priority` é opcional e assume `medium`; `deadline` é opcional, no formato `AAAA-MM-DD`. O usuário dono vem do token. Toda tarefa começa com `status: "pending"`.

Uma tarefa de saída tem o formato:

```json
{
  "id":1,"userId":1,"title":"Estudar FastAPI","status":"pending",
  "priority":"high","deadline":"2026-12-01",
  "createdAt":"2026-11-26T16:00:00Z","updatedAt":"2026-11-26T16:00:00Z",
  "completedAt":null
}
```

Erros de validação retornam `422` com `detail` em texto e `errors`, uma lista de objetos `{ "field", "message" }`. Erros de domínio usam `detail`; entre os códigos previstos estão `401` (não autenticado), `403` (sem acesso), `404` (não encontrado), `409` (e-mail já cadastrado) e `422` (regra de negócio).

## Análises do Analytics

O serviço `AnalyticsService` calcula, por usuário: `total` de tarefas, `completed`, `completionRate` (percentual inteiro, arredondado como JavaScript), `completedInWindow`, `completedPerDay` (quantidade concluída por dia, incluindo dias sem conclusão com zero) e `pendingPerPriority` (pendentes por prioridade, inclusive contagens zero).

O cálculo usa `completedAt` e uma janela inclusiva que termina hoje. O serviço aceita `days` e, sem valor informado, usa 7. O schema de resposta existe, mas atualmente não há rota Analytics registrada em `app.main`; portanto essas métricas não estão disponíveis por HTTP ainda.

## Integração com o front-end

| Função do front-end | Endpoint disponível | Observação |
|---|---|---|
| Criar conta | `POST /users` | Enviar nome, e-mail e senha. |
| Entrar | `POST /users/login` | Guardar `accessToken` e enviar Bearer nas rotas protegidas. |
| Obter usuário da sessão | `GET /users/me` | Requer Bearer. |
| Criar tarefa | `POST /tasks` | Requer Bearer; começa pendente. |
| Listar e filtrar tarefas | `GET /tasks` | Requer Bearer; filtros via query string e total em `X-Total-Count`. |
| Editar/concluir/reabrir tarefa | — | Serviço e schema de alteração existem, mas não há endpoint registrado. |
| Excluir tarefa | — | Há operação no serviço, mas não há endpoint registrado. |
| Exibir Analytics | — | Serviço e schema existem, mas ainda não há endpoint HTTP. |

As respostas usam `camelCase`, datas e horários incluem fuso UTC, e os campos de entrada aceitam também os nomes Python em `snake_case`. Configure `CORS_ORIGINS` com a origem exata do front-end quando ele estiver em outro endereço.

## Limitações conhecidas

- A API ainda não expõe rotas de atualização (`PATCH`), exclusão (`DELETE`) ou Analytics, mesmo havendo partes dessas regras implementadas em camadas internas.
- Não há migrações de banco configuradas; a inicialização usa `create_all`, que cria tabelas ausentes, mas não atualiza automaticamente tabelas existentes.
- A listagem limita cada consulta a 100 tarefas no repositório; não há parâmetros públicos de paginação na rota atual.
- O cálculo de Analytics converte horários para o fuso local do servidor antes de agrupar por dia. O comportamento diário pode mudar conforme o fuso do ambiente de hospedagem.
- A configuração padrão de CORS no código contém `http://loalhost:5173` (com erro de digitação). Defina `CORS_ORIGINS` explicitamente com a origem correta do front-end, por exemplo `http://localhost:5173`.

## Janela de 14 dias

O serviço pode calcular uma janela de 14 dias quando chamado com `days=14`; ela inclui hoje e os 13 dias anteriores. No momento, esse valor não é exposto por endpoint HTTP. A tabela abaixo ilustra o formato de `completedPerDay`; as datas e quantidades são apenas exemplo.

| Dia relativo | Exemplo de data | `quantity` |
|---:|---|---:|
| D-13 | 2026-11-13 | 0 |
| D-12 | 2026-11-14 | 1 |
| D-11 | 2026-11-15 | 0 |
| D-10 | 2026-11-16 | 2 |
| D-9 | 2026-11-17 | 0 |
| D-8 | 2026-11-18 | 1 |
| D-7 | 2026-11-19 | 0 |
| D-6 | 2026-11-20 | 3 |
| D-5 | 2026-11-21 | 0 |
| D-4 | 2026-11-22 | 1 |
| D-3 | 2026-11-23 | 0 |
| D-2 | 2026-11-24 | 2 |
| D-1 | 2026-11-25 | 1 |
| D (hoje) | 2026-11-26 | 0 |

O período e os valores são ilustrativos; a aplicação produz datas relativas ao dia de execução e aos registros reais do usuário.
