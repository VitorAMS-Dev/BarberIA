# BarberIA

Plataforma SaaS multi-tenant de gestão e atendimento inteligente para barbearias, salões e negócios com agendamento.

## Fase 2 - Banco de dados

### Arquitetura

O backend usa Python, FastAPI, SQLAlchemy 2.0 e Alembic sobre PostgreSQL. As entidades são:

- `Tenant`: estabelecimento
- `User`: usuário administrativo
- `Customer`: cliente
- `Professional`: profissional
- `Service`: serviço
- `Appointment`: agendamento
- `BusinessHour`: horário de funcionamento
- `BlockedTime`: intervalo bloqueado

Todas as entidades operacionais possuem `tenant_id`. Os índices e constraints compostos impedem que um agendamento use cliente, profissional ou serviço de outro tenant. Consultas da aplicação devem receber o tenant autenticado e sempre filtrarem `tenant_id`; o frontend não deve ser considerado uma fonte confiável desse identificador.

### Executar o PostgreSQL

Na raiz do projeto:

```powershell
docker compose up -d postgres
```

Para uso local fora do Docker, copie `backend/.env.example` para `backend/.env` e mantenha `localhost` no host. Dentro de outro container Docker, use `postgres` como host:

```env
DATABASE_URL=postgresql+psycopg://barberia:barberia@postgres:5432/barberia
```

### Instalar e migrar

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
alembic upgrade head
```

Gerar uma nova migration após alterar modelos:

```powershell
alembic revision --autogenerate -m "descricao da alteração"
alembic upgrade head
```

### Testes

Os testes usam SQLite em memória e não acessam o banco de produção:

```powershell
cd backend
python -m pytest tests -v
```

### Verificar tabelas

```powershell
docker compose exec postgres psql -U barberia -d barberia -c "\dt"
docker compose exec postgres psql -U barberia -d barberia -c "select tablename from pg_tables where schemaname='public';"
```
