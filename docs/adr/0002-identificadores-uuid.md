# ADR 0002: UUID como identificador

- **Status:** adotada no schema atual.

## Contexto

IDs de entidades expostos em uma API multi-tenant não devem depender de sequências facilmente enumeráveis.

## Decisão

Usar UUID como chave primária e como tipo de referência nos modelos persistidos.

## Consequências

- Schemas e contratos REST expõem UUIDs.
- UUID não substitui verificação de tenant ou autorização.
- Os modelos atuais usam `UUIDMixin` com geração `uuid4`; migration inicial cria colunas `Uuid`.
