# ADR 0006: IA acessa o sistema somente via API

- **Status:** princípio arquitetural proposto; integração de IA ausente.

## Contexto

Um modelo de linguagem pode interpretar mensagens, mas não deve contornar autenticação, autorização, isolamento de tenant ou regras transacionais.

## Decisão

A IA recebe contexto mínimo e não possui conexão direta ao banco. Consultas e ações passam por endpoints/ferramentas explícitas da API. O backend valida tenant, papel, consentimento e dados; ações com efeito externo exigem confirmação adequada.

## Consequências

- Ferramentas devem ser allowlisted e tipadas; não expor SQL genérico nem credenciais.
- Saída do modelo é entrada não confiável e deve passar por validação de domínio.
- Baixa confiança, prompt injection, pedido sensível ou indisponibilidade encaminham para humano.
- Nenhuma integração ou salvaguarda de IA está implementada no estado atual.
