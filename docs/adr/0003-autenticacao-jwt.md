# ADR 0003: JWT para autenticação da API

- **Status:** adotada para access token; ciclo de refresh ainda não decidido/implementado.

## Contexto

Frontend e API precisam transportar a identidade autenticada entre requisições sem confiar em identificadores enviados livremente.

## Decisão

Emitir access token JWT após login por slug do tenant, email e senha. Incluir UUID do usuário (`sub`), UUID do tenant (`tid`), emissão e expiração; validar assinatura/expiração e recarregar usuário/tenant ativos em cada requisição. Senhas são armazenadas com Argon2id.

## Consequências

- Configuração atual usa HS256 e access token de 30 minutos por padrão, com segredo obrigatório de no mínimo 32 caracteres.
- Login e rotas protegidas básicas existem.
- Refresh, revogação de sessão, logout de servidor e recuperação de senha não existem; definir armazenamento, rotação e revogação antes de implementá-los.
- Um JWT válido não substitui controle de papel nem filtros por tenant.
