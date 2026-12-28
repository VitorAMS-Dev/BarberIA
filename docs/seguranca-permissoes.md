# Segurança e permissões

> Política-alvo. Somente os pontos marcados como “atual” foram encontrados no código; as permissões e controles restantes são especificações para implementação.

## Papéis e matriz de permissões proposta

Legenda: **T** = todos os registros do tenant; **P** = registros próprios/agenda própria; **L** = leitura limitada; **—** = sem acesso; **A** = administrar. Toda autorização é subordinada ao tenant obtido no backend.

| Recurso / ação | Dono (`owner`) | Gerente (`manager`) | Profissional (`professional`) | Recepção (`reception`) |
|---|---:|---:|---:|---:|
| Dados e configurações do estabelecimento | A | L | — | — |
| Usuários e papéis | A | L; sem promover dono | — | — |
| Clientes: consultar/cadastrar/editar | T | T | L, apenas clientes ligados a atendimentos próprios | T |
| Clientes: desativar/exclusão solicitada | A | T, conforme política | — | — |
| Serviços: consultar | T | T | T | T |
| Serviços: criar/editar/desativar | A | T | — | — |
| Profissionais: consultar | T | T | P | T |
| Profissionais: criar/editar/desativar | A | T | — | — |
| Agenda: consultar | T | T | P | T |
| Agendamentos: criar/remarcar/cancelar | T | T | P, conforme regra do estabelecimento | T |
| Status de atendimento (concluir/falta) | T | T | P | — |
| Horários e bloqueios | A | T | P, próprios e limitados | L |
| Dashboard | T | T | P, resumo próprio | L, dados operacionais |
| Integrações, segredos e templates | A | L de estado, sem revelar segredos | — | — |
| Exportação ampla de dados | A | — ou escopo limitado após aprovação | — | — |

O significado final de “clientes ligados a atendimentos próprios”, alterações por profissional e retenção deve ser confirmado com o negócio. Negar por padrão quando um papel não estiver mapeado. Para operações em lote ou exportação, exigir autorização explícita e auditoria.

## Política de autenticação

### Estado atual observado

- Login por `tenant_slug`, email e senha.
- JWT assinado com HS256 por padrão; `SECRET_KEY` obrigatória e validada com pelo menos 32 caracteres.
- Access token contém `sub`, `tid`, `iat` e `exp`; expiração padrão configurada em 30 minutos.
- Senhas processadas com Argon2id (`argon2-cffi`).
- Tentativa de login verifica hash descartável quando o usuário não existe e responde genericamente a credenciais inválidas.
- Usuário e tenant são recarregados e precisam continuar ativos em cada requisição protegida.
- Não há refresh token, logout/revogação no servidor, recuperação de senha ou rate limiting implementados.
- `User.role` é um enum obrigatório (`owner`, `manager`, `professional`, `reception`); ainda não há dependência de autorização por papel nas rotas observadas.

### Política proposta

- Access token com duração curta, mantendo 30 minutos como valor inicial sujeito a avaliação de risco.
- Refresh token opaco ou JWT de uso restrito com duração inicial proposta de 14 dias, rotação a cada uso, armazenamento seguro no cliente e revogação por sessão. Definir proteção contra CSRF conforme transporte.
- Não guardar senha em texto. Usar Argon2id com parâmetros mantidos e revisados conforme capacidade e recomendações atuais; permitir rehash progressivo.
- Recuperação de senha por token aleatório, de uso único, validade curta (proposta: 30 minutos), armazenado apenas como hash. Resposta não deve revelar se uma conta existe; invalidar sessões/refresh tokens após troca.
- Limitar tentativas de login e recuperação por conta, tenant e origem, com backoff e monitoramento sem bloquear indiscriminadamente usuários legítimos.
- Não registrar tokens, senhas, cabeçalhos Authorization ou hashes.

## Segredos e credenciais

- Chaves da OpenAI, tokens da WhatsApp Cloud API e demais credenciais devem ser isolados por tenant e criptografados em repouso com envelope encryption/KMS ou serviço de segredos equivalente.
- Chaves de criptografia não devem residir na mesma tabela/backup em texto aberto que o ciphertext. Definir rotação, revogação e procedimento de incidente.
- Nunca retornar o segredo completo após cadastro; apresentar somente identificador/estado e, quando útil, sufixo mascarado.
- Segredos globais de infraestrutura devem vir de secret manager ou variáveis injetadas no runtime; `.env` local não deve ser commitado.
- `N8N_ENCRYPTION_KEY` existe no Compose para a criptografia de credenciais geridas pelo n8n. Isso não implementa automaticamente armazenamento de credenciais WhatsApp/OpenAI por tenant.
- Não disponibilizar credenciais de banco ao frontend, n8n ou OpenAI. n8n e IA invocam somente a API autenticada.

## Ameaças principais e mitigação

| Ameaça | Mitigações requeridas |
|---|---|
| Vazamento entre tenants (IDOR, filtro ausente, tenant forjado) | Resolver tenant no contexto de autenticação/configuração confiável; exigir `tenant_id` em consultas internas; verificar vínculo antes de qualquer operação; FKs compostas; testes negativos entre tenants; avaliar RLS complementar. Não usar tenant enviado pelo navegador como autoridade. |
| Prompt injection ou saída indevida da IA | Tratar conteúdo recebido como dado não confiável; não expor ferramentas genéricas de SQL/shell; allowlist de ações e esquemas; validar saída no backend; confirmar ações irreversíveis com usuário; limitar contexto; evitar segredos e dados pessoais desnecessários; encaminhar incerteza para humano. |
| Webhook forjado ou replay | Validar assinatura oficial sobre o corpo bruto, timestamp/nonce quando aplicável, challenge de verificação, origem/identificador de conta e idempotência; limitar tamanho e taxa; não confiar em tenant informado no payload; armazenar chave de verificação fora do código. |
| Abuso da API, força bruta ou scraping | Rate limiting por rota/identidade/tenant, limites de payload e paginação, timeouts, autenticação/roles, detecção de anomalias e alertas; proteger endpoints públicos e webhooks separadamente. |
| Roubo ou reutilização de JWT | HTTPS, segredo aleatório forte fora do repositório, vida curta, algoritmo permitido explicitamente, validação de claims/audience/issuer se adotados, rotação de chaves planejada e refresh rotation/revogação. |
| Exposição de dados por logs, erros ou observabilidade | Respostas genéricas; logs com metadados mínimos e correlation ID; redigir PII, tokens, parâmetros SQL e conteúdo de conversa; acesso e retenção restritos. O handler atual evita logar mensagem SQL completa, mas não cobre todos os sinks futuros. |
| Abuso/comprometimento de credenciais de integração | Segredos por tenant criptografados, permissões mínimas, rotação, auditoria de alteração e revogação; não enviar segredo em prompts ou logs. |
| CSRF, XSS ou roubo de sessão | Definir armazenamento de token e política CSP; se refresh via cookie, `HttpOnly`, `Secure`, `SameSite` e token anti-CSRF adequado; escapar conteúdo renderizado e limitar origens CORS. |

## Auditoria mínima planejada

Registrar ator, tenant, ação, recurso, horário UTC, resultado e correlation ID para mudanças de permissão, integrações e estado de agendamento. Não registrar senha, conteúdo integral de conversa ou segredo. O modelo atual não contém trilha de auditoria; retenção e acesso a esse registro precisam ser definidos.
