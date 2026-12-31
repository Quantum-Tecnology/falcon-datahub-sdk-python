# Changelog

Formato baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.0.0/).

## [0.1.1]

### Alterado
- Endereço padrão da API passa a ser `https://datahub-api.falcon-server.com.br`. O antigo
  (`beta.falcon-server.com.br`) continua funcionando: quem já usa não precisa
  mudar nada.

## [0.1.0] — 2026-12-17

Primeira versão.

### Adicionado
- Cliente `FalconDataHub` com token `fdx_` (argumento ou `DATAHUB_TOKEN`).
- Recursos: `vehicle`, `cnpj`, `cep`, `cnae`, `ncm`, `ip`, `action`, `bcb`,
  `market_data`, `fipe`, `states`, `cities`, `fiscal`, `brasil`, `validate`,
  `usage`.
- `ApiResponse` com paginação normalizada (`pagination`, raiz ou dentro de `data`).
- Hierarquia de exceções por status: `AuthError` (401), `ForbiddenError` (403,
  com `ability`), `NotFoundError` (404), `ValidationError` (422),
  `QuotaExceededError` (402, com `is_vehicle_daily_quota`/`resets_at`),
  `RateLimitError` (429, com `retry_after`), `ServerError` (5xx).
- Zero dependências de runtime (só a stdlib). User-Agent de navegador para passar
  pelo WAF (Cloudflare 1010).
