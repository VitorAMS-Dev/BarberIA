# Fluxos de conversa do WhatsApp

> Especificação anterior à implementação da IA. Nenhum fluxo abaixo está integrado atualmente. A IA deve conduzir apenas o diálogo; a API valida tenant, regras, disponibilidade e persistência.

## Regras comuns

- Resolver o tenant a partir da configuração confiável da conta/número WhatsApp que recebeu o evento, nunca de texto enviado pelo cliente.
- Validar assinatura do webhook, deduplicar eventos e limitar tamanho/frequência antes de processar.
- Informar que o atendimento é automatizado quando aplicável; coletar somente dados necessários.
- Não confirmar uma reserva até que o backend valide disponibilidade e persista a operação.
- Pedir confirmação explícita antes de criar, remarcar ou cancelar. Revalidar disponibilidade/estado no momento da gravação.
- Consultar opt-in/opt-out e preferências antes de iniciar mensagem; respeitar templates aprovados e janela Meta.
- Oferecer atendimento humano e um caminho de saída em todos os fluxos. Não revelar dados de outros clientes ou tenants.
- Armazenar estado de conversa com prazo e minimização definidos; no schema atual não há entidade de conversa nem estado persistente.

## Agendar

- **Gatilhos:** “quero marcar”, “agendar”, intenção de reservar ou seleção de opção “Agendar”.
- **Estados:** `inicio` → `identificar_servico` → `identificar_profissional` (opcional) → `coletar_periodo` → `consultar_disponibilidade` → `selecionar_horario` → `confirmar_dados` → `criar_agendamento` → `concluido`.
- **Dados coletados:** serviço, preferência de profissional, período/data, slot escolhido, nome e telefone; pedir email apenas se necessário. Se cliente existente, confirmar identidade com informação mínima, sem expor cadastro.
- **Validações:** serviço ativo e do tenant; profissional habilitado para o serviço; data em formato inequívoco e fuso do estabelecimento; slot livre, expediente e bloqueios respeitados; vínculos no mesmo tenant; consentimento/preferência aplicável.
- **Confirmação:** mostrar serviço, preço, profissional, horário local e política relevante; pedir “confirmo”/ação inequívoca. API valida de novo e só então grava.
- **Erros:** sem horários → sugerir alternativas; serviço/profissional inválido → oferecer opções atuais; conflito no momento de gravar → não afirmar sucesso, atualizar opções; dados ambíguos → perguntar de forma objetiva.
- **Fallback:** após duas tentativas sem entendimento, pedido explícito ou dado incompleto persistente, transferir para humano.

## Remarcar

- **Gatilhos:** “remarcar”, “mudar horário” ou seleção do agendamento para alteração.
- **Estados:** `inicio` → `localizar_agendamento` → `verificar_identidade` → `confirmar_agendamento_atual` → `coletar_nova_preferencia` → `consultar_disponibilidade` → `confirmar_alteracao` → `atualizar_agendamento` → `concluido`.
- **Dados coletados:** referência do agendamento ou identificação mínima, novo período/horário e motivo opcional.
- **Validações:** o agendamento pertence ao tenant e ao titular autenticado pelo canal; estado permite remarcação; regras de antecedência; novo horário válido/disponível; não revelar informações antes de validação suficiente.
- **Erros:** mais de um agendamento compatível → pedir desambiguação sem listar dados sensíveis; nenhum → encaminhar para humano; novo slot ocupado → voltar a oferecer disponibilidade; janela de alteração encerrada → explicar e escalar.
- **Fallback:** qualquer dúvida sobre titularidade, cobrança/política excepcional ou conflito de identidade deve parar a automação.

## Cancelar

- **Gatilhos:** “cancelar”, “desmarcar” ou ação equivalente.
- **Estados:** `inicio` → `localizar_agendamento` → `verificar_identidade` → `mostrar_resumo_minimo` → `confirmar_cancelamento` → `cancelar_na_api` → `concluido`.
- **Dados coletados:** identificação mínima do agendamento e motivo opcional.
- **Validações:** tenant e titular corretos; status atual ainda cancelável; política/antecedência; confirmação explícita antes de alterar.
- **Erros:** já cancelado/concluído → informar estado atual; não encontrado → evitar confirmar existência de registro de terceiros; falha da API → dizer que não foi possível concluir e transferir, sem declarar cancelado.
- **Fallback:** solicitação contestada, possível taxa/exceção, baixa confiança ou indisponibilidade da API.

## Consultar horários

- **Gatilhos:** “quais horários”, “tem vaga”, “agenda de hoje/amanhã” sem intenção ainda confirmada de reservar.
- **Estados:** `inicio` → `coletar_data/periodo` → `coletar_servico_ou_profissional` (se necessário) → `consultar_api` → `apresentar_opcoes` → `encerrar_ou_agendar`.
- **Dados coletados:** data/período e, quando necessário, serviço/profissional.
- **Validações:** converter expressão relativa para data com fuso do estabelecimento; limitar período consultado; API retorna apenas slots daquele tenant; não prometer reserva sem confirmação/criação.
- **Erros:** período ambíguo → pedir data; sem opções → oferecer outro dia; serviço/profissional não localizado → pedir escolha válida.
- **Fallback:** indisponibilidade persistente ou pedido para consultar agendas de diferentes estabelecimentos.

## Consultar serviços e preços

- **Gatilhos:** perguntas sobre catálogo, duração, preço ou descrição.
- **Estados:** `inicio` → `consultar_catalogo_api` → `apresentar_resultados` → `oferecer_agendamento`.
- **Dados coletados:** termo de busca/preferências, sem exigir dados pessoais.
- **Validações:** catálogo atual do tenant; serviço ativo; preço apresentado conforme API e moeda/formatação acordada; não inventar desconto, duração ou política.
- **Erros:** resultado ausente → sugerir categorias/opções disponíveis; dados inconsistentes → não estimar, encaminhar ao humano.
- **Fallback:** desconto, pacote, preço excepcional ou questão fora das informações publicadas.

## Falar com humano

- **Gatilhos:** pedido de pessoa/atendente; baixa confiança; repetição de erro; reclamação; exceção comercial; assunto sensível; necessidade de verificação não suportada.
- **Estados:** `detectar_transferencia` → `informar_espera` → `enfileirar/avisar_equipe` → `confirmar_transferencia` → `pausar_automacao` → `retomar_com_contexto_minimo`.
- **Dados coletados:** motivo e identificador da conversa; contexto resumido somente se necessário e permitido.
- **Validações:** transferir ao tenant correto; remover segredos/dados excessivos do resumo; evitar resposta automática concorrente enquanto humano atende.
- **Erros:** equipe indisponível → informar horário/canal alternativo e prazo realista configurado; falha ao encaminhar → admitir falha e oferecer canal de contato.
- **Fallback:** nunca simular transferência concluída sem confirmação do sistema de atendimento.

## Regras de transferência e encerramento

Transferir imediatamente quando o usuário pedir, houver assunto de privacidade/segurança, denúncia, contestação, conflito de titularidade ou risco de ação indevida. Transferir também quando:

- a interpretação tiver baixa confiança ou permanecer ambígua após duas perguntas;
- a API estiver indisponível, houver erro repetido ou estado inconsistente;
- houver pedido de exceção a política, cobrança, desconto ou situação não coberta;
- a IA não puder responder usando fonte autorizada.

Na transferência, pausar ações que alterem agendamento, informar ao cliente o que foi e não foi concluído e compartilhar com a equipe somente um resumo mínimo. Permitir encerrar a conversa e registrar opt-out separado do estado de atendimento.

## Mensagens fora da janela de 24 horas

Quando a conversa estiver fora da janela de atendimento definida pela Meta, mensagens iniciadas pela empresa devem usar um template aprovado e aplicável ao propósito. O texto exato, categoria, idioma, opt-in e estado de aprovação devem ser verificados antes do envio.

- **Lembretes:** template aprovado para lembrete/atualização de agendamento; personalizar com dados mínimos; checar cancelamento, remarcação, consentimento/preferência e horário de envio imediatamente antes de enviar.
- **Recuperação de inativos:** template aprovado para a finalidade apropriada; campanha desativada por padrão; exigir base legal/opt-in validado, limite de frequência e opt-out simples. Não enviar só porque o número existe na base.
- **Dentro da janela:** ainda respeitar opt-out, limites de frequência e política da Meta; mensagem livre não autoriza marketing sem base válida.

Template aprovado pela Meta não substitui consentimento, base legal ou preferência registrada. No repositório atual não há templates, webhook, registro de consentimento, scheduler ou envio WhatsApp implementados.
