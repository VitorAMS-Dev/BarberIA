# Pendências e decisões em aberto

Este arquivo registra divergências e lacunas observadas durante a inspeção. Não foram corrigidos código, modelos, migrations nem documentação preexistente além da inclusão do índice/status solicitados no README principal.

## Inconsistências entre documentação existente e código

- O [README.md](../README.md) diz que ainda não há aplicação FastAPI executável/rotas implementadas, mas o repositório contém `backend/app/main.py`, `GET /health`, rota raiz, login, `/auth/me`, `/tenants` e `/users`. Também informa que não há manifesto npm no frontend, embora `frontend/package.json` exista. Atualizar essas descrições em uma revisão específica, preservando histórico e conteúdo requerido.
- O README principal afirma “22 testes”/testes criados; esta tarefa não executou a suíte e, portanto, não confirma a quantidade nem o resultado atual. Executar os testes e atualizar o status antes de declarar cobertura ou funcionamento.
- O README principal e [docs/README.md](README.md) descrevem partes da implementação, mas devem ser reconciliados com as rotas reais e com o status parcial de tenant/RBAC indicado nesta documentação. O README principal afirma backend e JWT implementados; isso está coerente com a inspeção, desde que não se generalize para CRUD ou autorização por papel.
- O README principal sugere que o tenant autenticado é aplicado por todos os repositórios futuros, mas existem apenas repositórios de `Tenant` e `User`; isolamento em recursos ainda sem CRUD permanece requisito, não evidência implementada.

## Lacunas no código que afetam os contratos

- Existem modelos e schemas de criação para clientes, profissionais, serviços e agendamentos, mas não há rotas CRUD desses recursos.
- Não há schemas Pydantic correspondentes a `BusinessHour` e `BlockedTime`, apesar dos modelos e tabelas estarem na migration.
- `CustomerCreate`, `ProfessionalCreate`, `ServiceCreate`, `AppointmentCreate` e `UserCreate` incluem `tenant_id` no schema atual. O desenho seguro exige obter o tenant do contexto autenticado e não confiar no corpo. Definir se esses schemas serão alterados antes de implementar endpoints.
- `User.role` usa o enum decidido (`owner`, `manager`, `professional`, `reception`) e é obrigatório; ainda não há dependências de autorização por papel nas rotas.
- Login emite apenas access JWT; refresh, rotação/revogação, logout de servidor e recuperação de senha não existem. Definir ciclo de sessão e requisitos de segurança.
- A autenticação usa `sub` e `tid`, mas não há configuração explícita observada de `issuer`/`audience`, nem armazenamento de sessão/revogação.
- A API atual usa respostas de erro `detail`; códigos estáveis e `request_id` propostos nos contratos exigem decisão de compatibilidade.
- `GET /api/v1/users` e `GET /api/v1/tenants` retornam arrays sem paginação. Decidir se a paginação será introduzida nesses endpoints existentes ou apenas em rotas novas.
- `AppointmentCreate` valida somente `end_at > start_at`; não valida duração igual à do serviço, horário de expediente, bloqueio, conflito, estado de profissional/serviço ou concorrência transacional. Definir regras e estratégia contra reservas simultâneas.
- Não existe endpoint de criação de tenant; o primeiro tenant é criado por script bootstrap. Confirmar se provisionamento seguirá administrativo/fora da API.

## Decisões de produto e operação em aberto

- Confirmar papéis, permissões e exceções da matriz em `seguranca-permissoes.md`, incluindo acesso de profissional aos dados dos clientes e registro de presença/conclusão.
- Definir o fuso IANA por tenant. Os timestamps de agendamento/bloqueio são timezone-aware, mas o modelo Tenant não guarda fuso e `BusinessHour` é hora local sem fuso. Fixar também regra de horário de verão e representação de disponibilidade.
- Definir política de cancelamento, antecedência, no-show, duração, buffers, recorrência, intervalos e se um profissional pode executar vários serviços.
- Definir metas SLO, carga concorrente, retenção de backups, RPO/RTO e operação de produção. Metas de arquitetura são propostas, não medidas.
- Definir tenant/número remetente, credenciais e permissões Meta, webhook, verificação de assinatura, templates e janela de atendimento. Nenhuma integração WhatsApp está implementada.
- Definir custo/limites, região, retenção e contrato do provedor de IA, proteção contra prompt injection e se conversas poderão ser armazenadas. A integração IA não está implementada.
- Definir como n8n autentica na API, como os workflows são versionados, idempotência, retentativas e isolamento por tenant. O serviço n8n existe no Compose, mas não há workflows ou integração de negócio.
- Definir persistência de consentimento, opt-in/opt-out, conversa, status de lembrete e auditoria. Essas entidades não existem na migration.
- Validar com jurídico bases legais, papéis controlador/operador, transferências internacionais, prazos, atendimento de direitos e política de áudio/conversa. `lgpd.md` é rascunho técnico, não parecer jurídico.
- Confirmar política de exclusão/anônimização de cliente e histórico de agendamentos, considerando FKs e obrigações legais.
- Confirmar se credenciais WhatsApp/OpenAI por tenant serão armazenadas no sistema ou em serviço externo de segredos e como será feita criptografia/rotação. O Compose só configura a chave do n8n; não há cofre de segredos da aplicação.
- Definir proteção complementar do PostgreSQL (RLS ou controles equivalentes), migrações futuras e usuários/permissões de banco de produção.

## Fase 2 — passo 0

Antes das funcionalidades de domínio, preparar e validar a base de execução:

1. Rodar os testes do backend em PostgreSQL real (container local e serviço PostgreSQL no CI), executar `alembic upgrade head` e não usar SQLite em testes que dependem de tipos ou constraints do PostgreSQL.
2. Criar CI no GitHub Actions com migration e testes do backend, lint Ruff e build do frontend.
3. Corrigir avisos `SAWarning` nas relações com FKs compostas antes de iniciar as mudanças funcionais.
4. Separar dependências de desenvolvimento em `backend/requirements-dev.txt` e fixar a versão da imagem n8n.

## Migration da Fase 2

- `User.role` é obrigatório, sem valor padrão, e limitado ao enum definido.
- `Customer` recebe `is_active` e `anonymized_at`; telefone em E.164 e único por tenant.
- A migration interrompe a atualização se encontrar telefones fora de E.164 ou papéis fora do enum; os dados existentes devem ser corrigidos explicitamente, sem inferência de código de país.

## Estado desta inspeção

- Os testes do backend foram configurados para PostgreSQL real e a CI inclui a migration até `head`; a execução local depende de Docker/serviço PostgreSQL disponível.
- Não foram executados testes locais, validação OpenAPI, análise de segurança, revisão jurídica, benchmark, implantação ou verificação de restauração.
- A conclusão documental da Fase 1 depende da análise e decisão do responsável do produto sobre as pendências acima; mudanças de código correspondentes pertencem a fases de implementação posteriores.
