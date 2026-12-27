# ADR 0005: n8n como orquestrador de automações

- **Status:** estrutura presente no Compose; uso como orquestrador é planejado.

## Contexto

Webhooks e tarefas temporizadas, como lembretes, precisam de orquestração fora do ciclo síncrono do painel.

## Decisão

Adotar n8n para coordenar fluxos e tarefas assíncronas, mantendo a API como autoridade das regras de negócio, tenant e persistência. Workflows n8n devem acessar dados somente via API autenticada, nunca diretamente no PostgreSQL.

## Consequências

- O Compose já declara container n8n e volume persistente, mas não há workflow de negócio no repositório.
- Configurar autenticação de serviço, segredo de criptografia, isolamento de rede, limites, retries idempotentes e observabilidade antes de produção.
- Disponibilidade do n8n não pode ser confundida com consistência da API ou do banco.
