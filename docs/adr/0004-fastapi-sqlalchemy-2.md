# ADR 0004: FastAPI e SQLAlchemy 2.0

- **Status:** adotada no backend atual.

## Contexto

O serviço precisa validar contratos HTTP, organizar regras de negócio e persistir dados relacionais com tipagem e migrations.

## Decisão

Usar FastAPI para a API, Pydantic para validação/serialização, SQLAlchemy 2.0 para persistência e Alembic para evolução do schema.

## Consequências

- Modelos tipados usam `Mapped`/`mapped_column`; uma migration inicial versiona o schema.
- Contratos HTTP devem permanecer separados de modelos de persistência.
- Mudanças futuras de schema exigem migrations compatíveis e testes.
- Esta decisão registra a stack observada; não afirma que todos os recursos de domínio/API já estejam implementados.
