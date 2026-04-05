# fastapi-logging-guide

Codice completo dell'articolo **"Logging Strutturato con FastAPI e Loguru"** pubblicato su [layerbylayer.dev](https://layerbylayer.dev).

## Articolo
→ [Leggi l'articolo completo](https://layerbylayer.dev/blog/fastapi-logging-guide)

## Quick Start

```bash
git clone https://github.com/layerbylayer-blog/fastapi-logging-guide
cd fastapi-logging-guide
cp .env.example .env
# edit .env with your values
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## Struttura

- `app/core/logging.py` — setup_logging, json_formatter, setup_sentry
- `app/middleware/correlation_id.py` — CorrelationIdMiddleware con context vars
- `app/services/quest_service.py` — QuestService con logging strutturato completo
- `app/routers/quests.py` — Endpoint con Sentry context
- `tests/test_quest_service.py` — Test logging con Loguru capture

## Features

- Correlation IDs per tracciare request end-to-end
- JSON structured logging per produzione
- Context enrichment automatico (user_id, correlation_id)
- Sentry integration opzionale
- Log rotation automatica (500MB, 10 giorni)

## Development vs Production

In sviluppo (`ENVIRONMENT=development`): output colorato e human-readable
In produzione: JSON strutturato per query e aggregazioni

## Esempio output JSON

```json
{
  "timestamp": "2025-02-05T18:32:15.123Z",
  "level": "INFO",
  "message": "Quest completed successfully",
  "correlation_id": "req_abc123",
  "user_id": "user456",
  "quest_id": "quest789",
  "xp_earned": 225,
  "duration_ms": 12
}
```
