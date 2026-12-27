# ADR 0007: Instantes persistidos e transportados em UTC

- **Status:** schema parcialmente compatível; normalização e contrato UTC pendentes.

## Contexto

Agendamentos e bloqueios atravessam fusos e mudanças de horário; comparar instantes sem offset pode gerar ambiguidade.

## Decisão

Representar instantes de agenda com timestamp timezone-aware, aceitar/transportar ISO 8601 com offset e normalizar para UTC na API e persistência. Horários de funcionamento recorrentes continuam como hora local associada ao fuso configurado do estabelecimento; o fuso do tenant ainda precisa ser modelado/definido.

## Consequências

- `Appointment` e `BlockedTime` usam `DateTime(timezone=True)` e timestamps de auditoria também são timezone-aware.
- O schema atual não exige offset ou normalização para UTC; a coluna do tenant não armazena fuso local.
- Implementar validação/conversão e definir tratamento de horário de verão antes de expor agenda.
- Não interpretar `BusinessHour.start_time`/`end_time` como UTC: são horários do relógio local, sem data/fuso.
