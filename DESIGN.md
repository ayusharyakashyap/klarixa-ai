Design decisions (short)

Stack
- Python + FastAPI: matches assignment preference, quick to implement.
- SQLite for demo persistence, easily swapped to Postgres.
- Background worker: simple asyncio polling worker inside the app for demo speed.

Key features implemented
- Multi-channel delivery: Email, SMS, Push (simulated).
- Priority processing (critical/high/normal/low).
- Retry with exponential backoff (max 3 attempts).
- Delivery tracking per channel and overall notification status.
- User channel preferences stored and respected.
- Template support with variable substitution (Jinja2 templates stored in DB).

Tradeoffs
- Using in-process worker instead of queue/Redis/Celery for speed and simplicity; swap to Celery+Redis for production.
- SQLite chosen for quick setup; production should use Postgres.

How to scale
- Replace in-process worker with Celery/RQ and Redis broker.
- Move DB to Postgres and add connection pooling.
- Add provider integrations behind a provider adapter interface.
