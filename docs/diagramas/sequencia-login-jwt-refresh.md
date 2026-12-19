# Sequência: login JWT e refresh

O login abaixo corresponde ao comportamento atual. O refresh é um fluxo futuro: não há rota, token de refresh nem mecanismo de rotação no repositório.

```mermaid
sequenceDiagram
    actor Usuario
    participant FE as Frontend
    participant API as FastAPI Auth
    participant DB as PostgreSQL

    Usuario->>FE: Informa slug, email e senha
    FE->>API: POST /api/v1/auth/login
    API->>DB: Busca tenant pelo slug
    API->>DB: Busca usuário pelo tenant_id e email
    API->>API: Verifica hash Argon2id e status ativo
    alt Credenciais e tenant válidos
        API->>API: Emite JWT assinado (sub, tid, iat, exp)
        API-->>FE: 200 access_token, token_type, expires_in
        FE-->>Usuario: Sessão autenticada
    else Inválido ou inativo
        API-->>FE: 401 Credenciais inválidas
        FE-->>Usuario: Mensagem genérica de falha
    end

    Note over FE,DB: O access token atual expira; não existe refresh endpoint implementado.
    opt Fluxo futuro, após decisão e implementação
        FE->>API: POST /api/v1/auth/refresh com refresh token
        API->>DB: Valida sessão/token, revogação e usuário/tenant ativos
        API->>API: Rotaciona refresh token e emite novo access token
        API-->>FE: Novo par de tokens
    end
```

O fluxo futuro requer definir armazenamento seguro, rotação, revogação, detecção de reutilização e proteção contra CSRF conforme o mecanismo escolhido. Não se deve tratar o bloco `opt` como contrato já existente.
