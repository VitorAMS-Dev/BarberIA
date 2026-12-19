# Sequência: envio automático de lembrete

Fluxo futuro proposto, dependente de persistência de preferências/consentimento e endpoints próprios.

```mermaid
sequenceDiagram
    participant N8N as n8n Scheduler
    participant API as FastAPI
    participant DB as PostgreSQL
    participant Meta as WhatsApp Cloud API
    actor Cliente

    N8N->>API: Consulta lembretes elegíveis via API autenticada
    API->>DB: Busca agendamentos futuros por tenant e janela
    API->>DB: Verifica consentimento, opt-out e estado do agendamento
    DB-->>API: Lista mínima de destinatários e dados do agendamento
    API-->>N8N: Itens elegíveis, sem acesso direto ao banco
    N8N->>API: Solicita envio idempotente do lembrete
    API->>API: Valida tenant, preferências e janela de 24 horas
    alt Fora da janela de atendimento
        API->>Meta: Envia template aprovado pela Meta
    else Dentro da janela
        API->>Meta: Envia mensagem permitida pela janela
    end
    Meta-->>Cliente: Entrega lembrete
    Meta-->>API: Webhook de status de entrega
    API->>DB: Registra resultado mínimo e correlação
```

O envio deve evitar duplicidade, respeitar cancelamentos/alterações recentes, tratar falhas temporárias com limites e registrar opt-out imediatamente. Atualmente não há scheduler, endpoint de lembretes, entidade de consentimento ou integração Meta.
