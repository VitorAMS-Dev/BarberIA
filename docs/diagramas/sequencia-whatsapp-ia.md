# Sequência: agendamento por WhatsApp com IA

Fluxo futuro proposto. Webhook, integração n8n, OpenAI e APIs de negócio não estão implementados.

```mermaid
sequenceDiagram
    actor Cliente
    participant Meta as WhatsApp Cloud API
    participant API as FastAPI / Webhook
    participant N8N as n8n
    participant AI as OpenAI
    participant DB as PostgreSQL

    Cliente->>Meta: Envia mensagem
    Meta->>API: Webhook de mensagem + assinatura
    API->>API: Valida assinatura, origem, replay e mapeia número para tenant
    API->>DB: Confere consentimento/preferência e contexto mínimo
    API->>N8N: Encaminha evento autenticado e correlacionado
    N8N->>API: Solicita contexto permitido (serviços/regras)
    API->>DB: Consulta catálogo no tenant resolvido
    API-->>N8N: Dados mínimos para resposta
    N8N->>AI: Pede interpretação de intenção e campos necessários
    AI-->>N8N: Intenção/dados estruturados, sem executar ação
    N8N->>API: Consulta disponibilidade via API
    API->>DB: Verifica expediente, bloqueios e agendamentos
    API-->>N8N: Opções disponíveis
    N8N->>Meta: Solicita confirmação explícita do cliente
    Meta-->>Cliente: Apresenta serviço, profissional e horário
    Cliente->>Meta: Confirma a opção
    Meta->>API: Novo webhook de confirmação
    API->>API: Revalida assinatura, tenant, consentimento e disponibilidade
    API->>DB: Cria agendamento na transação
    API-->>N8N: Resultado da operação
    N8N->>Meta: Envia confirmação
    Meta-->>Cliente: Confirma agendamento ou informa indisponibilidade
```

A IA não recebe credenciais de banco e não deve decidir autorização. O backend é responsável por tenant, disponibilidade e persistência. A reserva deve ser revalidada na confirmação, pois o horário pode ter sido ocupado durante a conversa.
