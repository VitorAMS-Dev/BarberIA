# LGPD — rascunho técnico

> **Rascunho técnico. Não constitui aconselhamento jurídico.** Papéis de controlador/operador, bases legais, prazos, avisos de privacidade, contratos com operadores, transferências internacionais e exceções de retenção precisam de revisão jurídica antes do uso com dados reais.

## Papéis e princípios propostos

Como hipótese inicial, cada barbearia/salão define as finalidades do atendimento e pode atuar como controlador dos dados de seus clientes e profissionais. A BarberIA pode atuar como operadora para essas atividades e como controladora de dados necessários à administração da própria conta SaaS. Esta divisão precisa ser validada contratualmente e por tratamento.

Aplicar finalidade, adequação, necessidade, transparência, segurança, prevenção e prestação de contas. Coletar o mínimo necessário, restringir acesso por tenant e papel, não usar conversas para treinar modelos por padrão e documentar operadores/suboperadores.

## Inventário de dados e hipóteses de tratamento

As bases abaixo são sugestões para análise, não conclusões jurídicas. A base aplicável depende do contexto, da relação com o titular e da finalidade concreta.

| Titular / dados | Finalidade | Base legal sugerida para avaliação | Retenção técnica inicial sugerida |
|---|---|---|---|
| Cliente: nome, telefone, email opcional | Identificar e contatar para pedido/agendamento | Procedimentos preliminares ou execução de contrato solicitados pelo titular; legítimo interesse apenas após teste de balanceamento | Enquanto houver relação e necessidade; revisar após 24 meses de inatividade. Excluir ou anonimizar quando não houver justificativa de retenção |
| Cliente: nascimento opcional | Personalização apenas se necessária e informada | Consentimento específico ou legítimo interesse avaliado, conforme finalidade real | Não coletar por padrão; apagar quando finalidade terminar |
| Cliente: observações livres | Contexto de atendimento estritamente necessário | Execução de contrato ou legítimo interesse após avaliação | Minimizar; revisar em até 90 dias e remover dados excessivos/sensíveis não necessários |
| Profissional/usuário: nome, contato, email, papel, credencial/hash | Autenticação, gestão de equipe e segurança | Execução contratual, obrigação legal ou legítimo interesse documentado | Enquanto a conta estiver ativa; após encerramento, reter apenas pelo prazo necessário para obrigações e defesa de direitos |
| Agendamento: cliente, profissional, serviço, horários, estado e observações | Organizar e comprovar atendimento | Procedimentos pré-contratuais/execução de contrato; obrigação legal quando aplicável | Durante a relação e pelo prazo legal/defesa de direitos aplicável; definir com jurídico, depois anonimizar ou excluir |
| Conversas de WhatsApp: número, texto, timestamps, identificador e estado | Atender pedido e manter contexto operacional | Execução de contrato ou procedimentos solicitados; consentimento quando exigido para finalidade de comunicação | Proposta: armazenar apenas o contexto necessário, com revisão em 90 dias; não arquivar indefinidamente |
| Áudio, se recurso futuro for ativado | Transcrição/atendimento solicitado | Consentimento ou outra base validada para a finalidade específica | Não armazenar o áudio bruto por padrão; se indispensável, prazo mínimo (proposta: até 30 dias), sujeito a revisão jurídica |
| Logs técnicos: IP, identificador de requisição, falha e metadados | Segurança, diagnóstico e prevenção de fraude | Legítimo interesse e/ou obrigação legal conforme evento | Proposta: 90 dias, com acesso restrito e minimização; estabelecer política por tipo de log |
| Preferência/opt-in/opt-out: número, canal, finalidade, data e origem | Comprovar preferência e impedir envio não desejado | Consentimento quando essa for a base; legítimo interesse/obrigação de demonstrar conformidade, conforme validação | Manter enquanto necessário para provar a preferência e suprimir envios; definir prazo jurídico |

O repositório atual armazena clientes, profissionais, usuários e agendamentos. Não há modelo para conversas, áudios, consentimentos, preferências de comunicação ou auditoria.

## Direitos do titular

### Fluxo operacional proposto

1. Receber solicitação por canal divulgado e confirmar identidade de modo proporcional, sem pedir dados excessivos.
2. Registrar tenant, categoria do pedido, data de recebimento, prazo, responsável e resposta; não expor dados de outro titular/tenant.
3. Localizar dados nos sistemas e operadores por identificadores disponíveis (por exemplo, telefone/email) dentro do tenant correto.
4. Avaliar o pedido, retenções legais e direitos de terceiros; restringir tratamento enquanto a análise ocorrer, quando cabível.
5. Atender e registrar evidência: fornecer cópia em formato compreensível; corrigir dado inconsistente; excluir, anonimizar ou justificar retenção parcial.
6. Propagar a solicitação a subprocessadores relevantes e confirmar conclusão; manter apenas trilha mínima necessária.
7. Responder ao titular pelo canal acordado e encaminhar casos complexos ao controlador/encarregado responsável.

### Aplicação por direito

- **Acesso:** exportação autenticada dos dados do titular no tenant, com controle para não revelar terceiros.
- **Correção:** permitir correção em cadastros; preservar integridade de histórico transacional quando necessário e explicar limitações.
- **Exclusão:** excluir ou anonimizar quando aplicável; avaliar agendamentos, obrigações e defesa de direitos antes de apagar. Um soft delete não equivale automaticamente ao atendimento completo.
- **Revogação/opt-out:** registrar imediatamente a preferência e propagar bloqueio ao n8n/Meta, sem reutilizar o número para novas comunicações incompatíveis.

O serviço precisa definir canal de solicitação, responsável, SLA operacional e processo de exceção. O código atual não oferece endpoints ou interface para esses pedidos.

## WhatsApp: opt-in e opt-out

- Documentar finalidade, canal e tipo de mensagem no momento da coleta do opt-in; registrar quando, como e para qual estabelecimento/tenant foi obtido.
- Não condicionar agendamento essencial a consentimento de marketing.
- Separar mensagens transacionais (por exemplo, confirmação solicitada) de marketing e reativação.
- Tratar palavras e solicitações claras de parada como opt-out; confirmar a solicitação sem iniciar novas campanhas e aplicar supressão antes do próximo envio.
- Garantir que o fluxo automatizado consulte preferência atualizada antes de cada envio.
- Mensagens iniciadas pela empresa fora da janela de atendimento de 24 horas devem usar template aprovado pela Meta e respeitar base legal/preferência aplicável. Aprovação do template pela Meta não substitui consentimento/base legal.
- Para recuperação de inativos, exigir finalidade, opt-in adequado, limite de frequência e mecanismo simples de saída; pode ficar desativada por padrão no MVP.

Esses controles ainda não existem no schema nem na integração atual.

## Segurança e governança

- Criptografar dados em trânsito e repouso, controlar acesso por tenant/papel e manter segredos isolados por tenant.
- Evitar transferir conversas/identificadores para OpenAI quando não necessários; avaliar contratos, região de processamento, retenção e transferências internacionais do fornecedor.
- Definir processo de resposta a incidentes, avaliação de risco, comunicação a titulares/ANPD quando aplicável e evidências de auditoria.
- Manter inventário de tratamentos, operadores, prazos, controles e avaliação de impacto conforme necessidade.
- Revisar retenções com jurídico e com as obrigações específicas de cada estabelecimento; os prazos sugeridos neste rascunho são parâmetros técnicos provisórios, não prazos legais.
