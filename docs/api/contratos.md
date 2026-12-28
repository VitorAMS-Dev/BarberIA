# Contratos REST

> Especificação de produto. Os rótulos abaixo distinguem rotas observadas no código de contratos ainda planejados. Contratos planejados não são endpoints implementados.

## Padrões globais

- **Base versionada:** `/api/v1`. As rotas de health continuam fora do prefixo da API.
- **Autenticação:** `Authorization: Bearer <access_token>` nas rotas administrativas. Atualmente o token contém UUID do usuário (`sub`) e do tenant (`tid`).
- **Tenant:** resolvido no backend a partir do token validado. Não aceitar `tenant_id` do corpo como escopo efetivo. Antes de criar endpoints com os schemas atuais, que incluem `tenant_id` em alguns corpos, é necessário decidir e alinhar esse contrato.
- **Papéis:** `User.role` é obrigatório e aceita `owner`, `manager`, `professional` ou `reception`. Nenhuma rota aplica autorização por papel hoje.
- **Paginação planejada:** `?limit=20&offset=0`, com `limit` entre 1 e 100 e resposta `{ "items": [...], "total": 0, "limit": 20, "offset": 0 }`. Os `GET /users` e `/tenants` atuais retornam arrays sem paginação; não assumem esse formato retroativamente.
- **Datas:** timestamps em ISO 8601 com offset; novas operações devem normalizar e persistir instantes em UTC, por exemplo `2026-12-19T14:30:00Z`. O banco usa `DateTime(timezone=True)` para `start_at`/`end_at`, mas o schema atual não exige UTC nem rejeita datetimes sem fuso.
- **Preço:** decimal com duas casas, nunca ponto flutuante.
- **Sucesso:** JSON conforme o schema descrito; criação planejada retorna `201`, consulta/alteração `200`, exclusão lógica/cancelamento `200` ou `204` conforme contrato final.
- **Formato de erro observado:** `{"detail":"..."}` para erros de autenticação e erros internos. Erros de validação do FastAPI usam formato padrão de `detail`. Recomenda-se preservar `detail` e definir código estável/`request_id` numa revisão compatível.
- **Códigos HTTP:** `400` entrada inválida de domínio; `401` não autenticado/token inválido; `403` papel insuficiente; `404` recurso não encontrado no escopo do tenant; `409` conflito de agenda/estado; `422` validação de payload; `429` limite excedido; `500` erro interno; `503` dependência indisponível.

## Health e metadados

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **já existente** | `GET /health` | Verifica API e conexão ao banco com `SELECT 1`. | Público | Nenhum | `200 {"status":"ok","database":"ok"}` | `503 {"status":"degraded","database":"unavailable"}` |
| **já existente** | `GET /api/v1/` | Retorna nome/versão da aplicação e versão de API. | Público | Nenhum | `200 {"name":"BarberIA","version":"0.1.0","api":"v1"}` | `500` |

## Autenticação e usuários

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **já existente** | `POST /api/v1/auth/login` | Autentica por tenant slug, email e senha. | Público | `{"tenant_slug":"central","email":"dono@example.com","password":"..."}` | `200 {"access_token":"...","token_type":"bearer","expires_in":1800}` (expiração padrão configurada em 30 min) | `401 {"detail":"Credenciais inválidas"}`, `422` |
| **já existente** | `GET /api/v1/auth/me` | Retorna usuário autenticado sem hash da senha. | Usuário autenticado; sem distinção efetiva de papel | Nenhum | `200 UserResponse` | `401`, `500` |
| **planejado** | `POST /api/v1/auth/refresh` | Rotaciona refresh token e emite novo access token. Não existe hoje. | Sessão válida | Cookie HttpOnly ou corpo, a definir junto à estratégia de armazenamento | `200` novo par de tokens | `401`, `429` |
| **já existente** | `GET /api/v1/users` | Lista usuários do tenant autenticado. Não é paginado atualmente. | Qualquer usuário autenticado hoje; futuro: dono/gerente | Nenhum | `200 UserResponse[]` | `401`, `500` |
| **planejado** | `POST /api/v1/users` | Convida/cria usuário no tenant autenticado. | Dono/gerente, com limites de papel | `{"name":"...","email":"...","role":"reception","password":"..."}` (papel obrigatório) ou fluxo de convite a decidir; sem `tenant_id` no corpo | `201 UserResponse` | `401`, `403`, `409`, `422` |
| **planejado** | `PATCH /api/v1/users/{user_id}` | Altera papel/estado de usuário do mesmo tenant. | Dono/gerente | Campos permitidos parcialmente atualizáveis | `200 UserResponse` | `401`, `403`, `404`, `409`, `422` |

O fluxo de cadastro do primeiro tenant hoje é feito pelo script de bootstrap, não por uma rota pública.

## Tenants

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **já existente** | `GET /api/v1/tenants` | Retorna somente o tenant do usuário autenticado; resposta atual é array. | Qualquer usuário autenticado | Nenhum | `200 TenantResponse[]` | `401`, `500` |
| **planejado** | `PATCH /api/v1/tenants/{tenant_id}` | Atualiza dados comerciais do próprio tenant. A criação permanece via provisionamento administrativo até decisão diferente. | Dono | Campos comerciais permitidos; sem alterar identidade/tenant por corpo | `200 TenantResponse` | `401`, `403`, `404`, `422` |

## Clientes, serviços e profissionais

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **planejado** | `GET /api/v1/customers` | Lista/pesquisa clientes do tenant. | Dono, gerente, recepção; profissional conforme necessidade | Filtros opcionais e paginação | `200 Page<CustomerResponse>` | `401`, `403`, `422` |
| **planejado** | `POST /api/v1/customers` | Cadastra cliente. | Dono, gerente, recepção | Nome, telefone internacional normalizado para E.164, email/data de nascimento/observações opcionais; sem `tenant_id` | `201 CustomerResponse` | `401`, `403`, `409`, `422` |
| **planejado** | `GET /api/v1/customers/{customer_id}` | Consulta cliente do tenant. | Dono, gerente, recepção; profissional conforme necessidade | Nenhum | `200 CustomerResponse` | `401`, `403`, `404` |
| **planejado** | `PATCH /api/v1/customers/{customer_id}` | Corrige dados do cliente. | Dono, gerente, recepção | Campos alteráveis; mudança de contato deve preservar trilha/consentimento conforme política | `200 CustomerResponse` | `401`, `403`, `404`, `409`, `422` |
| **planejado** | `DELETE /api/v1/customers/{customer_id}` | Solicita desativação/exclusão lógica, sujeita à retenção LGPD e referências de agenda. | Dono/gerente | Nenhum | `204` ou resultado de solicitação, a definir | `401`, `403`, `404`, `409` |
| **planejado** | `GET /api/v1/services` | Lista serviços ativos ou inclui inativos conforme permissão/filtro. | Usuários autenticados; leitura pública do catálogo a decidir | Filtros e paginação | `200 Page<ServiceResponse>` | `401`, `403`, `422` |
| **planejado** | `POST /api/v1/services` | Cria serviço. | Dono/gerente | Nome, descrição, preço decimal, duração; sem `tenant_id` | `201 ServiceResponse` | `401`, `403`, `422` |
| **planejado** | `PATCH /api/v1/services/{service_id}` | Altera ou desativa serviço. | Dono/gerente | Campos parciais | `200 ServiceResponse` | `401`, `403`, `404`, `409`, `422` |
| **planejado** | `GET /api/v1/professionals` | Lista profissionais do tenant. | Dono, gerente, recepção; profissional pode consultar a si mesmo | Filtros e paginação | `200 Page<ProfessionalResponse>` | `401`, `403`, `422` |
| **planejado** | `POST /api/v1/professionals` | Cadastra profissional. | Dono/gerente | Nome, contatos/descrição opcionais; sem `tenant_id` | `201 ProfessionalResponse` | `401`, `403`, `409`, `422` |
| **planejado** | `PATCH /api/v1/professionals/{professional_id}` | Altera ou desativa profissional. | Dono/gerente | Campos parciais | `200 ProfessionalResponse` | `401`, `403`, `404`, `422` |

## Agenda

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **planejado** | `GET /api/v1/appointments` | Lista agenda por intervalo, status e profissional com paginação. | Dono, gerente, recepção; profissional restrito à própria agenda | Filtros `from`, `to`, `professional_id`, `status` | `200 Page<AppointmentResponse>` | `401`, `403`, `422` |
| **planejado** | `GET /api/v1/appointments/availability` | Consulta opções livres após expediente, bloqueios e compromissos. | Usuário autenticado ou integração de serviço escopada | Serviço, profissional opcional e intervalo; sem tenant fornecido pelo cliente | `200 {"slots":[...]}` | `401`, `403`, `422` |
| **planejado** | `POST /api/v1/appointments` | Reserva horário após validar todas as relações no tenant. | Dono, gerente, recepção; profissional conforme regra | `customer_id`, `professional_id`, `service_id`, `start_at`, observação opcional; tenant vem do contexto | `201 AppointmentResponse` | `401`, `403`, `404`, `409`, `422` |
| **planejado** | `GET /api/v1/appointments/{appointment_id}` | Consulta agendamento do tenant. | Dono, gerente, recepção; profissional restrito à própria agenda | Nenhum | `200 AppointmentResponse` | `401`, `403`, `404` |
| **planejado** | `PATCH /api/v1/appointments/{appointment_id}` | Altera horário/estado com validação e histórico adequado. | Dono, gerente, recepção; profissional conforme regra | Campos parciais permitidos | `200 AppointmentResponse` | `401`, `403`, `404`, `409`, `422` |
| **planejado** | `POST /api/v1/appointments/{appointment_id}/cancel` | Cancela reserva sem apagar histórico. | Dono, gerente, recepção; cliente pelo canal conforme política | Motivo opcional e chave idempotente recomendada | `200 AppointmentResponse` | `401`, `403`, `404`, `409` |

## Disponibilidade, dashboard e WhatsApp

| Estado | Método e rota | Descrição | Papel permitido | Corpo | Sucesso | Erros |
|---|---|---|---|---|---|---|
| **planejado** | `GET /api/v1/business-hours` | Consulta horários gerais ou por profissional. | Dono, gerente, recepção; profissional para a própria disponibilidade | Filtros/paginação | `200 Page<BusinessHourResponse>` | `401`, `403`, `422` |
| **planejado** | `PUT /api/v1/business-hours` | Define disponibilidade do tenant/profissional. | Dono/gerente | Dias, horários e profissional opcional; tenant do contexto | `200` ou `201` horários resultantes | `401`, `403`, `422` |
| **planejado** | `GET /api/v1/blocked-times` | Lista bloqueios do tenant. | Dono, gerente, recepção; profissional restrito a si | Filtros de período/profissional | `200 Page<BlockedTimeResponse>` | `401`, `403`, `422` |
| **planejado** | `POST /api/v1/blocked-times` | Bloqueia intervalo para profissional. | Dono/gerente; profissional conforme política | `professional_id`, início, fim e motivo opcional | `201 BlockedTimeResponse` | `401`, `403`, `404`, `409`, `422` |
| **planejado** | `GET /api/v1/dashboard/summary` | Retorna indicadores agregados do período, sem cruzar tenants. | Dono/gerente; profissional com visão reduzida | Intervalo opcional | `200 DashboardSummary` | `401`, `403`, `422` |
| **planejado** | `GET /api/v1/webhooks/whatsapp` | Verificação inicial do webhook Meta. | Verificação de desafio Meta; sem JWT de usuário | Parâmetros de challenge e token verificador, conforme Meta | `200` challenge validado | `403`, `422` |
| **planejado** | `POST /api/v1/webhooks/whatsapp` | Recebe evento de mensagem/status após validar assinatura, tenant e repetição. | Webhook Meta com assinatura válida; sem JWT de usuário | Payload Meta mínimo necessário | `200/202` aceito de forma idempotente | `400`, `403`, `409`, `429`, `500` |

Rotas de BusinessHour, BlockedTime e webhooks não existem hoje; também faltam seus schemas Pydantic de domínio.

## Contrato de página (planejado)

```json
{
  "items": [],
  "total": 0,
  "limit": 20,
  "offset": 0
}
```

## Resposta de erro proposta

Manter `detail` como campo compatível com as respostas atuais e adicionar um código estável e correlação somente após decisão de compatibilidade:

```json
{
  "detail": "Horário indisponível",
  "code": "appointment_conflict",
  "request_id": "uuid"
}
```

`code` e `request_id` não fazem parte das respostas atualmente implementadas.
