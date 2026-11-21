# Documentação técnica

## Banco de dados

A camada de dados utiliza SQLAlchemy 2.0 com `Mapped` e `mapped_column`, UUID como chave primária e timestamps timezone-aware. O Alembic usa `app.database.base.Base.metadata` como `target_metadata`.

O isolamento multi-tenant está reforçado por `tenant_id` em todas as tabelas operacionais, índices por tenant e FKs compostas em agendamentos. Chaves estrangeiras compostas garantem que:

- cliente, profissional e serviço pertençam ao mesmo tenant do agendamento;
- horários profissionais bloqueados permaneçam no mesmo tenant;
- usuários e emails sejam únicos dentro de cada tenant.

As credenciais são fornecidas por `DATABASE_URL`, sem valores sensíveis no código. RLS no PostgreSQL pode ser habilitado em fase posterior associando a sessão à identidade do tenant.
