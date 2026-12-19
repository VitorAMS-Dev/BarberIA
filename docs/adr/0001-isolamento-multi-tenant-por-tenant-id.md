# ADR 0001: Isolamento multi-tenant por `tenant_id`

- **Status:** adotada parcialmente no schema atual; aplicação uniforme em toda a API pendente.

## Contexto

Uma instalação atende múltiplos estabelecimentos. Os modelos operacionais possuem `tenant_id`, e algumas relações precisam impedir referências cruzadas.

## Decisão

Usar `tenant_id` como escopo de propriedade e autorização. O backend resolve o tenant a partir de identidade confiável e aplica o filtro a toda leitura/escrita. FKs compostas existentes reforçam vínculos no banco. Não confiar em `tenant_id` enviado pelo cliente. IA e n8n usam a API, nunca conexão direta ao banco.

## Consequências

- Repositórios e serviços de domínio devem exigir escopo de tenant; testes precisam tentar acesso cruzado.
- FKs compostas reduzem inconsistências, mas não substituem autorização da aplicação.
- O código atual tem essa garantia em autenticação/listagem de usuários e tenants e nas FKs de algumas relações; ainda não há CRUD para validar a regra em todos os recursos.
- RLS pode ser avaliada como defesa adicional, mas não é decisão implementada.
