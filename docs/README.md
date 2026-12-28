# Documentação técnica

## Banco de dados

A camada de dados utiliza SQLAlchemy 2.0 com `Mapped` e `mapped_column`, UUID como chave primária e timestamps timezone-aware. O Alembic usa `app.database.base.Base.metadata` como `target_metadata`.

O isolamento multi-tenant está reforçado por `tenant_id` em todas as tabelas operacionais, índices por tenant e FKs compostas em agendamentos. Chaves estrangeiras compostas garantem que:

- cliente, profissional e serviço pertençam ao mesmo tenant do agendamento;
- horários profissionais bloqueados permaneçam no mesmo tenant;
- usuários e emails sejam únicos dentro de cada tenant.

As credenciais são fornecidas por `DATABASE_URL`, sem valores sensíveis no código. RLS no PostgreSQL pode ser habilitado em fase posterior associando a sessão à identidade do tenant.

## API e autenticação

- `GET /health`: verifica a API e executa `SELECT 1` no PostgreSQL (200 `ok` ou 503 `degraded`).
- `GET /api/v1/`: informações da API.
- `POST /api/v1/auth/login`: recebe `tenant_slug`, `email` e `password`; devolve um JWT (HS256, 30 min por padrão). O e-mail é único por tenant, por isso o login identifica o estabelecimento.
- `GET /api/v1/auth/me`, `GET /api/v1/tenants`, `GET /api/v1/users`: exigem `Authorization: Bearer <token>`.

### Isolamento multi-tenant

O `tenant_id` **nunca** vem do cliente: é lido do token e conferido no banco a cada requisição (usuário e tenant precisam existir, estar ativos e pertencer um ao outro). Os repositórios não têm métodos sem `tenant_id`. `GET /tenants` devolve só o tenant do usuário autenticado.

### Segurança

- Senhas com Argon2id; nenhuma senha ou hash é retornado pela API.
- `SECRET_KEY` é obrigatória (mínimo de 32 caracteres); sem ela a aplicação não inicia.
- Falha de login devolve sempre a mesma resposta (tenant, usuário ou senha incorretos) e executa verificação de hash mesmo quando o usuário não existe.
- Logs de erro registram só o tipo da exceção, porque mensagens do SQLAlchemy incluem parâmetros das queries (dados pessoais, LGPD).
- Swagger (`/docs`) é desativado quando `ENVIRONMENT=production`.
- `User.role` é um enum obrigatório: `owner`, `manager`, `professional` ou `reception`.
- Telefones de clientes são gravados em E.164 e são únicos por tenant; o modelo inclui `is_active` e `anonymized_at`.

### Criando o primeiro estabelecimento

Não há cadastro público. Use o script (a senha vem de `BOOTSTRAP_ADMIN_PASSWORD` ou de um prompt):

    cd backend
    python -m app.scripts.bootstrap_tenant --name "Barbearia Central" --slug central \
        --email contato@central.com --admin-name "Dono" --admin-email dono@central.com

### Docker Compose

    cp .env.example .env     # preencha os segredos
    docker compose up --build

Serviços: PostgreSQL (volume `pgdata`), backend (aplica as migrations ao iniciar), n8n (volume `n8n_data`). PostgreSQL e n8n são publicados apenas em `127.0.0.1`.

### Pendências conhecidas

- Falta limitação de tentativas de login (rate limiting), refresh token e controle de permissões por `role`.

### Testes e CI

Os testes do backend usam PostgreSQL real, não SQLite. Cada teste cria um schema isolado no banco configurado por `DATABASE_URL`; warnings de relacionamento do SQLAlchemy falham a suíte. O workflow em `.github/workflows/ci.yml` aplica `alembic upgrade head`, roda testes e Ruff, e constrói o frontend.

Para dependências de desenvolvimento, use `pip install -r requirements-dev.txt`; `requirements.txt` contém apenas dependências do runtime.

## Frontend

React 18 + TypeScript + Vite + Tailwind 4, tema escuro. O login chama `POST /api/v1/auth/login`; o token fica em `sessionStorage` (some ao fechar a aba) e as rotas internas redirecionam para `/login` sem sessão. A página **Configurações** usa dados reais (`/tenants`, `/users`). Dashboard, Agendamentos, Clientes, Profissionais e Serviços mostram dados demonstrativos, sinalizados na tela, até existirem os endpoints de CRUD.

    cd frontend && cp .env.example .env && npm install && npm run dev   # http://localhost:5173

O `CORS_ORIGINS` do backend precisa incluir a origem do frontend.
