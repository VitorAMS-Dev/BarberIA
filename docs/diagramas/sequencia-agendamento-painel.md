# Sequência: criação de agendamento pelo painel

Fluxo planejado. O backend ainda não expõe os endpoints de clientes, serviços, profissionais, disponibilidade ou agendamentos.

```mermaid
sequenceDiagram
    actor Operador as Usuário do painel
    participant FE as Frontend
    participant API as FastAPI
    participant DB as PostgreSQL

    Operador->>FE: Seleciona cliente, serviço, profissional e horário
    FE->>API: POST /api/v1/appointments + Bearer JWT
    API->>API: Valida JWT e obtém tenant_id do contexto autenticado
    API->>API: Autoriza papel e valida formato/período
    API->>DB: Busca cliente, serviço e profissional no tenant_id
    API->>DB: Consulta horário de funcionamento e bloqueios
    API->>DB: Verifica conflitos de agenda
    alt Dados válidos e horário disponível
        API->>DB: Persiste appointment na transação
        DB-->>API: Appointment criado
        API-->>FE: 201 AppointmentResponse
        FE-->>Operador: Confirma agendamento
    else Sem disponibilidade ou referência inválida
        API-->>FE: Erro de validação/conflito sem expor outro tenant
        FE-->>Operador: Solicita novo horário ou correção
    end
```

O contrato final deve definir tratamento de concorrência para duas reservas simultâneas, idempotência e códigos de erro. FKs compostas existentes ajudam a impedir vínculos entre tenants, mas não implementam a consulta de disponibilidade nem evitam, sozinhas, conflitos de intervalo.
