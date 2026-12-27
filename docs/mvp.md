# Escopo do MVP

Este documento define o escopo funcional proposto para o primeiro produto utilizável do BarberIA. O escopo não representa funcionalidades concluídas: o estado atual do código é indicado separadamente.

## Funcionalidades incluídas

### Autenticação e acesso

- Login de usuários do estabelecimento por slug do tenant, email e senha.
- Access token JWT e identificação do usuário/tenant no contexto autenticado.
- Encerramento de sessão no cliente; a invalidação imediata de access tokens permanece dependente de expiração até existir um mecanismo de revogação.
- Papéis iniciais: dono, gerente, profissional e recepção, com autorização aplicada pela API.
- Recuperação de senha e refresh token ficam fora do MVP, salvo priorização posterior.

**Estado no repositório:** login JWT e `GET /auth/me` existem. Não há refresh token, logout no servidor, recuperação de senha nem autorização efetiva por papel.

### Clientes

- Criar, consultar, atualizar e desativar clientes do tenant autenticado.
- Manter nome, telefone normalizado, email opcional, data de nascimento opcional e observações.
- Localizar cliente por telefone no escopo do tenant.
- Respeitar consentimento e preferências de comunicação.

**Estado no repositório:** modelo e schemas de criação/resposta existem; CRUD de clientes não existe.

### Serviços

- Criar, consultar, atualizar e ativar/desativar serviços do tenant.
- Manter nome, descrição, preço decimal não negativo e duração positiva em minutos.
- Exibir serviços e preços para consulta pelo painel e pelo fluxo de atendimento.

**Estado no repositório:** modelo e schemas existem; CRUD não existe.

### Profissionais

- Criar, consultar, atualizar e ativar/desativar profissionais do tenant.
- Manter nome, contatos opcionais e descrição.
- Associar disponibilidade e bloqueios ao profissional, sem permitir referências a outro tenant.

**Estado no repositório:** modelo e schemas existem; CRUD, papéis individuais e gestão de disponibilidade pela API não existem.

### Agendamentos

- Criar, consultar, remarcar e cancelar agendamentos.
- Relacionar cliente, profissional e serviço do mesmo tenant.
- Validar período, horário de funcionamento, bloqueios e conflito com outros agendamentos.
- Registrar os estados `scheduled`, `confirmed`, `completed`, `cancelled` e `no_show`.
- Exibir agenda filtrada por período e profissional.

**Estado no repositório:** modelo, estados e schemas de criação/resposta existem; operações de agenda e validação de disponibilidade não existem.

### WhatsApp

- Receber mensagens por webhook e responder a fluxos delimitados de agendamento, consulta, remarcação e cancelamento.
- Coletar consentimento e respeitar opt-out.
- Permitir transferência para atendimento humano.
- Enviar confirmações e lembretes conforme janela de atendimento e templates aprovados pela Meta.

**Estado no repositório:** diretório reservado; integração, configuração por tenant e webhook não existem.

### IA

- Interpretar intenção e extrair dados necessários para os fluxos de conversa aprovados.
- Consultar serviços e disponibilidade e solicitar confirmação antes de criar ou alterar agendamento.
- Usar somente ferramentas/rotas autorizadas da API; não acessar o PostgreSQL diretamente.
- Encaminhar dúvidas, baixa confiança e pedidos sensíveis para uma pessoa.

**Estado no repositório:** diretório reservado; integração, prompts, ferramentas e controles operacionais não existem.

### Dashboard

- Apresentar indicadores operacionais básicos por tenant: agendamentos do dia, próximos atendimentos, cancelamentos e ocupação.
- Restringir consultas e agregações ao tenant autenticado e aos papéis autorizados.

**Estado no repositório:** há página de dashboard com dados demonstrativos; não há endpoints de indicadores reais.

## Fora do MVP

- Pagamentos, cobrança recorrente e emissão fiscal.
- Estoque, comissões, folha de pagamento e contabilidade.
- Aplicativo móvel nativo e marketplace de estabelecimentos.
- Campanhas em massa, recuperação automatizada de inativos e segmentação avançada.
- Múltiplos canais além do WhatsApp.
- IA autônoma para ações sem confirmação, aconselhamento ou decisões fora dos fluxos delimitados.
- Relatórios analíticos avançados e exportações em lote.
- Multi-região, alta disponibilidade multi-cloud e disaster recovery automatizado.
- Row Level Security no PostgreSQL; permanece como possível defesa adicional, não substitui o filtro por tenant no backend.

## Critérios de aceite

Os itens abaixo são critérios futuros de aceite; não afirmam que o MVP esteja implementado ou testado.

- [ ] Um usuário autenticado só lê ou altera dados pertencentes ao tenant de seu contexto autenticado.
- [ ] Identificadores públicos são UUID e vínculos entre registros de tenants diferentes são rejeitados.
- [ ] Cada papel só executa ações autorizadas pela matriz de permissões.
- [ ] Clientes, serviços e profissionais podem ser gerenciados no escopo do tenant.
- [ ] Um agendamento só é criado em horário válido, disponível e sem conflito; o servidor calcula ou verifica duração e regras do serviço.
- [ ] Remarcação e cancelamento preservam histórico/status e não modificam registros de outro tenant.
- [ ] A interface administrativa consome a API para agenda e indicadores, sem dados demonstrativos apresentados como dados reais.
- [ ] Fluxos WhatsApp verificam identidade contextual, consentimento, opt-out e confirmação antes de persistir uma reserva.
- [ ] A IA não acessa banco nem credenciais de tenant diretamente e transfere para atendimento humano quando necessário.
- [ ] Lembretes fora da janela de 24 horas usam templates aprovados pela Meta e respeitam preferências do titular.
- [ ] Dados pessoais e segredos não aparecem em logs; há controles de acesso, retenção e solicitação de direitos LGPD definidos.
- [ ] Testes automatizados cobrem autenticação, autorização por papel, isolamento entre tenants, disponibilidade, conflitos e principais fluxos de conversa.
- [ ] Critérios de desempenho, disponibilidade, backup e recuperação definidos em `docs/arquitetura.md` são medidos antes da entrada em produção.
