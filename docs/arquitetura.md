# Arquitetura

> Documento de arquitetura planejada. A existência de um componente no diagrama não significa que a integração ou o requisito não funcional já esteja implementado ou validado.

## Visão geral e responsabilidades

- **Frontend (React, TypeScript, Vite):** interface administrativa, captura de ações do usuário e consumo da API versionada. Não é autoridade para identidade, tenant, permissões nem disponibilidade.
- **API (FastAPI):** autenticação, autorização, validação de dados, regras de domínio, isolamento por tenant e acesso controlado aos dados. É a única interface de negócio para frontend, n8n e ferramentas de IA.
- **PostgreSQL:** persistência relacional. SQLAlchemy 2.0 e Alembic são usados no backend para modelos e evolução do schema. Não deve ser acessível pelo frontend, n8n, WhatsApp ou provedor de IA.
- **n8n:** orquestração de webhooks e tarefas assíncronas, como lembretes. Deve chamar endpoints autenticados da API; não deve manter acesso direto ao banco.
- **WhatsApp Cloud API (Meta):** transporte de mensagens e webhooks do canal. Não é fonte autoritativa para estado de agendamento ou permissões.
- **OpenAI:** interpretação de linguagem natural em fluxos delimitados. Deve receber somente o contexto mínimo necessário, sem segredos ou dados desnecessários, e não deve se conectar diretamente ao banco.
- **Docker Compose:** ambiente local com PostgreSQL, backend, frontend e n8n. Não define, por si só, uma topologia de produção.

## Diagrama de componentes

```mermaid
flowchart LR
    U[Usuário da barbearia] --> FE[Frontend React]
    FE -->|HTTPS /api/v1| API[FastAPI]
    META[WhatsApp Cloud API] -->|Webhook assinado / validado| API
    API -->|chamadas externas controladas| META
    API -->|contexto mínimo / API de modelo| AI[OpenAI]
    N8N[n8n] -->|API autenticada| API
    API -->|SQLAlchemy 2.0| DB[(PostgreSQL)]
    API -. eventos/tarefas planejadas .-> N8N
```

O fluxo pontilhado representa uma possibilidade arquitetural que requer implementação. A API deve continuar sendo o ponto de aplicação das regras; chamadas de IA e orquestração não podem contornar autorização ou validação de domínio.

## Diagrama de implantação local com Docker Compose

```mermaid
flowchart TB
    Browser[Navegador]
    subgraph Compose[Docker Compose - rede internal]
        FE[frontend\nVite build servido por Nginx]
        API[backend\nFastAPI]
        DB[(postgres\nPostgreSQL 16)]
        N8N[n8n]
        VDB[(volume pgdata)]
        VN8N[(volume n8n_data)]
        FE -->|HTTP da aplicação| API
        API -->|conexão PostgreSQL| DB
        DB --- VDB
        N8N --- VN8N
        N8N -->|integração planejada via API| API
    end
    Browser -->|porta publicada do frontend| FE
    Browser -->|porta publicada do backend| API
    Browser -. acesso local .-> N8N
    META[WhatsApp Cloud API] <-->|HTTPS| API
    AI[OpenAI] <-->|HTTPS| API
```

O Compose atual publica PostgreSQL e n8n em loopback, enquanto backend e frontend usam as portas configuradas no ambiente. O fluxo browser-frontend-backend e as chamadas externas descritas representam o destino; as dependências/integrações externas ainda precisam ser implantadas e verificadas. Não usar a configuração local como configuração de produção.

## Multi-tenancy

### Resolução do tenant

1. No login, o cliente envia `tenant_slug`, email e senha. A API localiza o tenant pelo slug e o usuário pelo par tenant/email.
2. O access token atual contém `sub` (UUID do usuário) e `tid` (UUID do tenant), com `iat` e `exp`.
3. Em cada requisição protegida, o backend valida assinatura e expiração e recarrega tenant e usuário do banco; ambos precisam continuar ativos e relacionados.
4. O `tenant_id` efetivo vem do usuário autenticado/token validado, nunca de um valor enviado pelo cliente. Parâmetros de filtro de recursos não podem substituir esse contexto.
5. Cada consulta e alteração de entidades operacionais deve incluir o `tenant_id` obtido no backend. FKs compostas existentes reforçam alguns vínculos no banco, mas não substituem filtros na API.
6. Webhooks e execuções n8n precisam resolver tenant por uma credencial/configuração confiável e chamar a API com escopo verificável. Um identificador recebido no corpo da mensagem não é prova de tenant.

Hoje há evidência no código para a emissão/validação do JWT e escopo nos repositórios de usuário/tenant. Os repositórios de clientes, profissionais, serviços e agenda ainda não existem; o fluxo completo de tenant para esses recursos é requisito projetado, não comportamento implementado.

### Acesso de IA e n8n

- OpenAI recebe apenas dados mínimos para interpretar ou formular a resposta; ações são realizadas pela API.
- n8n recebe dados estritamente necessários e chama endpoints autenticados da API para consultar disponibilidade, criar tarefas e enviar lembretes.
- Não configurar credenciais PostgreSQL no n8n ou no provedor de IA; restringir também a rede e os segredos dos containers.
- A API revalida tenant, papel, consentimento e regras de domínio a cada operação. Não aceitar instruções da IA como autorização.
- Usar identificadores opacos para correlação e evitar incluir conversas completas em logs.

## Requisitos não funcionais propostos

As métricas abaixo são metas iniciais para discussão e precisam ser dimensionadas, implementadas e medidas antes de serem consideradas atendidas.

| Categoria | Requisito proposto |
|---|---|
| Segurança | TLS nas conexões externas; segredos fora do repositório; hash de senha resistente; menor privilégio; validação de JWT, webhook, tenant e papel; logs sem conteúdo sensível; dependências atualizadas. |
| Isolamento | Escopo por tenant no backend em toda leitura/escrita, incluindo tarefas assíncronas; testes negativos para acesso cruzado; FKs compostas como defesa complementar. |
| Privacidade | Minimização e limitação de finalidade; retenção definida; acesso, correção e exclusão com trilha operacional; avaliação jurídica das bases legais. |
| Desempenho | Meta inicial: p95 até 500 ms para operações de leitura comuns sob carga representativa, excluindo provedores externos. Medir separadamente latência externa e filas. |
| Disponibilidade | Meta inicial de 99,5% mensal para a API após definição de hosting e monitoramento. Não é garantia atual do Compose. |
| Observabilidade | Logs estruturados com request/correlation ID, métricas de latência/erros/fila e alertas de indisponibilidade, sem tokens, senhas, payloads integrais ou dados pessoais desnecessários. |
| Backup e recuperação | Planejar backup criptografado diário, retenção inicial de 30 dias, teste periódico de restauração e metas iniciais RPO de 24 h e RTO de 4 h. Validar requisitos legais e operacionais. |
| Resiliência | Timeouts e limites para chamadas a Meta/OpenAI; retries idempotentes com backoff para operações seguras; fila de falhas e intervenção humana para casos não recuperáveis. |

Nenhuma meta desta tabela foi medida ou validada por este documento.
