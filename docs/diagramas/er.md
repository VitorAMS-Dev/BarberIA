# Diagrama entidade-relacionamento

Baseado nos oito modelos e nas migrations em `backend/app/models/` e `backend/migrations/versions/`. O diagrama representa as tabelas e chaves; não acrescenta entidades ainda inexistentes, como conversas, refresh tokens ou consentimentos.

```mermaid
erDiagram
    TENANTS {
        UUID id PK
        string name
        string slug UK
        string email
        string phone
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    USERS {
        UUID id PK
        UUID tenant_id FK
        string name
        string email
        string password_hash
        enum role "owner | manager | professional | reception"
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    CUSTOMERS {
        UUID id PK
        UUID tenant_id FK
        string name
        string phone
        string email
        date birth_date
        text notes
        boolean is_active
        datetime anonymized_at
        datetime created_at
        datetime updated_at
    }

    PROFESSIONALS {
        UUID id PK
        UUID tenant_id FK
        string name
        string email
        string phone
        text description
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    SERVICES {
        UUID id PK
        UUID tenant_id FK
        string name
        text description
        decimal price
        integer duration_minutes
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    APPOINTMENTS {
        UUID id PK
        UUID tenant_id FK
        UUID customer_id FK
        UUID professional_id FK
        UUID service_id FK
        datetime start_at
        datetime end_at
        string status
        text notes
        datetime created_at
        datetime updated_at
    }

    BUSINESS_HOURS {
        UUID id PK
        UUID tenant_id FK
        UUID professional_id FK "nullable"
        integer weekday
        time start_time
        time end_time
        boolean is_active
    }

    BLOCKED_TIMES {
        UUID id PK
        UUID tenant_id FK
        UUID professional_id FK
        datetime start_at
        datetime end_at
        text reason
        datetime created_at
        datetime updated_at
    }

    TENANTS ||--o{ USERS : possui
    TENANTS ||--o{ CUSTOMERS : possui
    TENANTS ||--o{ PROFESSIONALS : possui
    TENANTS ||--o{ SERVICES : oferece
    TENANTS ||--o{ APPOINTMENTS : agenda
    TENANTS ||--o{ BUSINESS_HOURS : define
    TENANTS ||--o{ BLOCKED_TIMES : registra

    CUSTOMERS ||--o{ APPOINTMENTS : solicita
    PROFESSIONALS ||--o{ APPOINTMENTS : atende
    SERVICES ||--o{ APPOINTMENTS : contratado
    PROFESSIONALS o|--o{ BUSINESS_HOURS : disponibilidade
    PROFESSIONALS ||--o{ BLOCKED_TIMES : indisponibilidade
```

## Restrições observadas

- Todos os identificadores primários são UUIDs gerados no backend.
- `tenant_id` referencia `tenants.id` nas tabelas operacionais.
- Email de usuário é único por tenant; slug de tenant é globalmente único.
- Telefone de cliente é armazenado em E.164 e é único por tenant.
- Clientes também têm constraint única por `(tenant_id, email)`; como `email` é anulável, múltiplos valores nulos são permitidos pelo PostgreSQL.
- Appointment usa FKs compostas `(customer_id, tenant_id)`, `(professional_id, tenant_id)` e `(service_id, tenant_id)`.
- BusinessHour e BlockedTime têm FK composta `(professional_id, tenant_id)` para Professional. `professional_id` é anulável somente em BusinessHour, permitindo horário geral do estabelecimento.
- Appointment e BlockedTime usam `DateTime(timezone=True)`. BusinessHour armazena horas sem data/fuso.
- Checks existentes: duração de serviço e preço não negativos (duração positiva), intervalos com fim posterior ao início e weekday entre 0 e 6.

## Limites do modelo atual

O schema não contém persistência de consentimento, conversa/mensagem, preferência de comunicação, refresh token, log de auditoria ou status de lembrete. Os fluxos que dependam desses dados exigem decisão e modelagem futuras; o desenho não implica que essas entidades já existam.
