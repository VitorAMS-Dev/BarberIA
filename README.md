# BarberIA

**BarberIA** é uma plataforma SaaS destinada à gestão de barbearias, salões e outros estabelecimentos que trabalham com agendamentos. O projeto foi concebido para atender vários estabelecimentos em uma única aplicação, mantendo os dados de cada estabelecimento separados por meio de uma arquitetura multi-tenant.

O repositório está sendo construído em fases. Nesta versão, a estrutura principal do frontend foi preparada e o backend já possui a configuração de banco de dados, os modelos SQLAlchemy, os schemas Pydantic, o Alembic e os primeiros testes de persistência e integridade.

## Índice

- [Visão geral](#visão-geral)
- [Status atual do projeto](#status-atual-do-projeto)
- [Funcionalidades planejadas](#funcionalidades-planejadas)
- [Arquitetura](#arquitetura)
- [Tecnologias](#tecnologias)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Modelo de dados](#modelo-de-dados)
- [Isolamento multi-tenant](#isolamento-multi-tenant)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Configuração das variáveis de ambiente](#configuração-das-variáveis-de-ambiente)
- [Executando o PostgreSQL](#executando-o-postgresql)
- [Executando o backend](#executando-o-backend)
- [Migrations com Alembic](#migrations-com-alembic)
- [Executando os testes](#executando-os-testes)
- [Verificando o banco](#verificando-o-banco)
- [Documentação técnica](#documentação-técnica)
- [Próximos passos](#próximos-passos)
- [Licença](#licença)

## Visão geral

O objetivo do BarberIA é centralizar a operação de estabelecimentos em uma única plataforma, incluindo:

- cadastro de estabelecimentos e usuários;
- administração de clientes;
- cadastro de profissionais e serviços;
- controle de horários de funcionamento;
- bloqueio de períodos indisponíveis;
- criação e acompanhamento de agendamentos;
- preparação para atendimento assistido por inteligência artificial e integrações de WhatsApp.

A aplicação segue o conceito SaaS: um único software atende diversos estabelecimentos, mas os registros de cada estabelecimento são tratados como pertencentes a um tenant específico.

## Status atual do projeto

| Área | Situação |
|---|---|
| Estrutura do repositório | Implementada |
| Backend FastAPI | Implementado (health, auth, tenants, users) |
| Frontend web | Estrutura preparada |
| Configuração do PostgreSQL / Docker Compose | Implementada (PostgreSQL, backend, n8n) |
| SQLAlchemy 2.0 | Implementado |
| Alembic | Configurado |
| Migration inicial | Criada |
| Schemas Pydantic | Implementados para os modelos principais |
| Testes de banco e API | Configurados para PostgreSQL real; CI executa migration, testes e lint |
| Autenticação JWT | Implementada (login, `/auth/me`, rotas protegidas) |
| CRUD completo | Ainda não implementado |
| Integração com WhatsApp | Estrutura preparada |
| Integração com IA | Estrutura preparada |
| Integração com n8n | Estrutura preparada |

> Esta fase representa a base de dados da aplicação. Os recursos listados como pendentes devem ser implementados nas próximas etapas.

## Funcionalidades planejadas

### Gestão do estabelecimento

- cadastro e ativação de tenants;
- dados comerciais do estabelecimento;
- identificação única por slug;
- controle de usuários administrativos.

### Gestão de pessoas

- cadastro de clientes;
- telefone armazenado em formato normalizado;
- registro opcional de data de nascimento e observações;
- cadastro de profissionais;
- status ativo ou inativo para profissionais.

### Serviços

- nome e descrição;
- preço monetário utilizando `Decimal`;
- duração em minutos;
- status ativo ou inativo.

### Agenda

- agendamento por cliente, profissional e serviço;
- data e hora de início;
- data e hora de término;
- observações;
- status `scheduled`, `confirmed`, `completed`, `cancelled` ou `no_show`;
- horários de funcionamento por dia da semana;
- bloqueios gerais ou específicos de profissionais.

### Evoluções futuras

- autenticação e autorização;
- controle de permissões por perfil;
- CRUD completo exposto por API;
- interface administrativa;
- confirmações automáticas;
- integração com WhatsApp;
- atendimento assistido por inteligência artificial;
- automações por n8n;
- relatórios e dashboards.

## Arquitetura

O projeto é dividido em duas áreas principais:

```text
BarberIA/
├── backend/        API, regras de domínio e banco de dados
├── frontend/       Interface web
├── infrastructure/ Configuração de serviços auxiliares
├── docs/           Documentação técnica
└── docker-compose.yml
```

A comunicação prevista é:

```text
Frontend
   │
   ▼
FastAPI
   │
   ├── Schemas Pydantic
   ├── Serviços
   ├── Repositórios
   ▼
SQLAlchemy 2.0
   │
   ▼
PostgreSQL
```

## Tecnologias

### Backend

- Python 3
- FastAPI
- SQLAlchemy 2.0
- Pydantic 2
- Alembic
- PostgreSQL
- psycopg
- pytest

### Frontend

- Estrutura preparada para uma aplicação web
- Diretórios separados para componentes, páginas, contextos, hooks, layouts, serviços e tipos

O frontend possui manifesto npm e build de produção via `npm run build`.

### Infraestrutura

- Docker
- Docker Compose
- PostgreSQL 16
- Diretórios reservados para n8n e PostgreSQL

## Estrutura do repositório

```text
backend/
├── app/
│   ├── api/v1/endpoints/       Pontos de entrada da API
│   ├── core/config.py          Configurações por variável de ambiente
│   ├── database/               Engine, base, sessão e dependency
│   ├── integrations/           Integrações futuras
│   ├── models/                 Modelos SQLAlchemy
│   ├── repositories/           Repositórios de dados
│   ├── schemas/                Validação de entrada e saída
│   └── services/               Regras de negócio
├── migrations/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/               Migrations versionadas
├── tests/                      Testes automatizados
├── alembic.ini
└── requirements.txt

frontend/
├── public/
└── src/
    ├── components/
    ├── contexts/
    ├── hooks/
    ├── layouts/
    ├── pages/
    ├── services/
    └── types/

infrastructure/
├── n8n/
└── postgres/
```

## Modelo de dados

### Tenant

Representa uma empresa ou estabelecimento.

- UUID como identificador;
- nome;
- slug único;
- email comercial;
- telefone;
- status ativo;
- timestamps de criação e atualização.

### User

Representa uma pessoa que acessa o painel administrativo.

- pertence a um tenant;
- nome;
- email;
- hash da senha;
- perfil;
- status ativo;
- timestamps.

O email é único por tenant. O mesmo email pode existir em estabelecimentos diferentes.

### Customer

Representa um cliente do estabelecimento.

- pertence a um tenant;
- nome;
- telefone normalizado;
- email opcional;
- data de nascimento opcional;
- observações;
- timestamps.

### Professional

Representa um profissional que realiza os atendimentos.

- pertence a um tenant;
- nome;
- email opcional;
- telefone;
- descrição;
- status ativo;
- timestamps.

### Service

Representa um serviço oferecido.

- pertence a um tenant;
- nome;
- descrição;
- preço com `Numeric(10, 2)`;
- duração em minutos;
- status ativo;
- timestamps.

O preço é armazenado como `Decimal`, nunca como ponto flutuante.

### Appointment

Representa uma reserva de atendimento.

- pertence a um tenant;
- relaciona cliente, profissional e serviço;
- início e fim;
- status;
- observações;
- timestamps.

As FKs compostas impedem que um agendamento combine registros pertencentes a tenants diferentes.

### BusinessHour

Representa os horários disponíveis de um estabelecimento ou profissional.

- pertence a um tenant;
- profissional opcional;
- dia da semana;
- hora inicial;
- hora final;
- status ativo.

### BlockedTime

Representa um período indisponível.

- pertence a um tenant;
- profissional;
- início e fim;
- motivo;
- timestamps.

## Isolamento multi-tenant

O isolamento não depende exclusivamente do frontend. Ele é tratado em três níveis:

1. **Organização da aplicação:** todas as entidades operacionais possuem `tenant_id`.
2. **SQLAlchemy:** os relacionamentos e consultas devem receber e filtrar pelo tenant autenticado.
3. **Banco de dados:** índices e constraints compostas validam a integridade entre tenants.

O backend deverá seguir esta regra em todas as operações futuras:

```python
# Exemplo conceitual
db.query(Customer).filter(
    Customer.tenant_id == tenant_autenticado.id
)
```

O `tenant_id` enviado pelo frontend não deve ser considerado uma fonte confiável de identidade. O identificador efetivo deverá ser obtido do contexto autenticado.

A arquitetura deixa preparada a futura implementação de Row Level Security no PostgreSQL.

## Pré-requisitos

- Windows, Linux ou macOS
- Python 3.10 ou superior
- Docker e Docker Compose
- Git

## Instalação

Clone o projeto e entre na pasta principal:

```powershell
git clone https://github.com/VitorAMS-Dev/BarberIA.git
cd BarberIA
```

Crie o ambiente virtual do backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuração das variáveis de ambiente

Copie o arquivo de exemplo e ajuste a URL quando necessário:

```powershell
copy .env.example .env
```

Conteúdo disponível em [backend/.env.example](backend/.env.example):

```env
DATABASE_URL=postgresql+psycopg://barberia:barberia@localhost:5432/barberia
```

Dentro do Docker Compose, o backend deve usar o nome do serviço PostgreSQL como host:

```env
DATABASE_URL=postgresql+psycopg://barberia:barberia@postgres:5432/barberia
```

As credenciais não devem ser commitadas no repositório. O arquivo `.env` já está protegido pelo `.gitignore`.

## Executando o PostgreSQL

Na raiz do projeto:

```powershell
docker compose up -d postgres
```

Verifique o status:

```powershell
docker compose ps
```

O Compose cria automaticamente:

- banco `barberia`;
- usuário `barberia`;
- senha `barberia`;
- porta local `5432`;
- volume persistente `pgdata`.

Essas credenciais são adequadas ao ambiente local. Em produção, devem ser substituídas por variáveis seguras gerenciadas pela infraestrutura.

## Executando o backend

Com o PostgreSQL iniciado e as variáveis de ambiente configuradas:

```powershell
cd backend
.venv\Scripts\activate
uvicorn app.main:app --reload
```

A documentação interativa será disponibilizada em:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Migrations com Alembic

Sempre execute os comandos da pasta `backend`.

Aplicar todas as migrations:

```powershell
cd backend
alembic upgrade head
```

Criar uma migration a partir das alterações nos modelos:

```powershell
alembic revision --autogenerate -m "descricao da alteração"
alembic upgrade head
```

Consultar o estado atual:

```powershell
alembic current
alembic history
```

A migration inicial chama-se `20261120_1858_initial_database_schema` e cria todas as tabelas da fase de modelagem.

Não edite migrations já aplicadas sem necessidade. Corrija o histórico por meio de uma nova migration.

## Executando os testes

Os testes exigem PostgreSQL (SQLite não é usado para testes de constraints ou tipos do PostgreSQL). No diretório `backend`, instale as dependências de desenvolvimento:

```powershell
python -m pip install -r requirements-dev.txt
$env:DATABASE_URL = "postgresql+psycopg://barberia:barberia@localhost:5432/barberia"
$env:SECRET_KEY = "test-secret-key-with-at-least-32-chars!!"
alembic upgrade head
python -m pytest tests -v
ruff check app migrations tests
```

Cada teste usa um schema PostgreSQL isolado. O CI também constrói o frontend e aplica `alembic upgrade head`.

O passo 0 da Fase 2 e as migrations previstas estão registrados em [docs/PENDENCIAS.md](docs/PENDENCIAS.md).

Os testes cobrem:

- criação das tabelas;
- persistência de tenant e entidades relacionadas;
- relacionamentos SQLAlchemy;
- unicidade de email por tenant;
- integridade dos dados;
- rejeição de relacionamentos entre tenants;
- horários de funcionamento;
- bloqueios;
- validação dos schemas Pydantic.

## Verificando o banco

Listar as tabelas:

```powershell
docker compose exec postgres psql -U barberia -d barberia -c "\dt"
```

Listar tabelas do schema público:

```powershell
docker compose exec postgres psql -U barberia -d barberia -c "SELECT tablename FROM pg_tables WHERE schemaname = 'public';"
```

Exibir migrations aplicadas:

```powershell
docker compose exec postgres psql -U barberia -d barberia -c "SELECT * FROM alembic_version;"
```

Descrever uma tabela:

```powershell
docker compose exec postgres psql -U barberia -d barberia -c "\d appointments"
```

Parar os serviços:

```powershell
docker compose down
```

Parar os serviços e remover o volume local:

```powershell
docker compose down -v
```

## Documentação técnica

Documentação adicional está disponível em [docs/README.md](docs/README.md).

Essa documentação pode ser ampliada com diagramas de entidade e relacionamento, contrato da API, fluxos de autenticação e especificações de automação.

## Próximos passos

Fase 2 começa com o passo 0: testes e migrations em PostgreSQL, CI (backend, Ruff e build do frontend), resolução dos `SAWarning`, requirements de desenvolvimento separados e imagem n8n com versão fixa. Depois:

1. criar os repositórios e serviços;
2. implementar os CRUDs;
3. adicionar autorização por perfil;
4. implementar a interface do frontend;
5. integrar WhatsApp;
6. integrar inteligência artificial;
7. configurar automações n8n;
8. preparar Row Level Security no PostgreSQL.

A integração com autenticação, WhatsApp e IA não deve ser confundida com a implementação concluída da fase atual.

## Licença

Consulte o arquivo [LICENSE](LICENSE) para verificar os termos de uso do projeto.

## Documentação

Especificações e diagramas do planejamento:

- [Escopo do MVP](docs/mvp.md)
- [Arquitetura](docs/arquitetura.md)
- Diagramas:
  - [Modelo ER](docs/diagramas/er.md)
  - [Login JWT e refresh planejado](docs/diagramas/sequencia-login-jwt-refresh.md)
  - [Agendamento pelo painel](docs/diagramas/sequencia-agendamento-painel.md)
  - [Agendamento por WhatsApp com IA](docs/diagramas/sequencia-whatsapp-ia.md)
  - [Envio de lembrete](docs/diagramas/sequencia-lembrete.md)
- API:
  - [Contratos REST](docs/api/contratos.md)
  - [Rascunho OpenAPI](docs/api/openapi-rascunho.yaml)
- [Segurança e permissões](docs/seguranca-permissoes.md)
- [LGPD — rascunho técnico sujeito a revisão jurídica](docs/lgpd.md)
- [Fluxos de conversa do WhatsApp](docs/fluxos-whatsapp.md)
- ADRs:
  - [0001 — Isolamento multi-tenant por tenant_id](docs/adr/0001-isolamento-multi-tenant-por-tenant-id.md)
  - [0002 — UUID como identificador](docs/adr/0002-identificadores-uuid.md)
  - [0003 — Autenticação JWT](docs/adr/0003-autenticacao-jwt.md)
  - [0004 — FastAPI e SQLAlchemy 2.0](docs/adr/0004-fastapi-sqlalchemy-2.md)
  - [0005 — n8n como orquestrador](docs/adr/0005-n8n-como-orquestrador.md)
  - [0006 — IA acessa o sistema somente via API](docs/adr/0006-ia-acessa-sistema-somente-via-api.md)
  - [0007 — Instantes em UTC](docs/adr/0007-instantes-em-utc.md)
- [Pendências e decisões em aberto](docs/PENDENCIAS.md)
- [Documentação técnica existente](docs/README.md)

Os contratos e diagramas descrevem funcionalidades planejadas quando indicado; não significam que essas rotas ou integrações estejam implementadas.

## Status das fases

| Fase | Status |
|---|---|
| Fundação técnica | Parcialmente implementada: modelos, migration inicial, autenticação/rotas básicas e estrutura de frontend/Compose existem. A presença de testes não representa resultado de execução nesta tarefa. |
| Fase 1 — Planejamento e arquitetura | Documentação e especificações elaboradas; pendências e decisões de produto/jurídicas continuam abertas em [docs/PENDENCIAS.md](docs/PENDENCIAS.md). A fase aguarda revisão e decisão do responsável, portanto não é declarada concluída. |
| Implementação do MVP | Não concluída. CRUD de domínio, RBAC efetivo, agenda, dashboard real, WhatsApp e IA ainda não estão implementados. |
