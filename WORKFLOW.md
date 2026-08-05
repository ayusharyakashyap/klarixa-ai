Presentation / Demo script

1) Quick intro (30s): what the service does: multi-channel notification backend with priorities, retries, and delivery tracking.
2) Show design: open [DESIGN.md](DESIGN.md) — mention trade-offs and scaling plan.
3) Run app (or show running app): open http://127.0.0.1:8000 -> Demo UI.
4) Create a notification via UI: show created id and delivery status in the UI.
5) Show API endpoints: open http://127.0.0.1:8000/docs and highlight endpoints used.
6) Show code structure: `main.py`, `models.py`, `worker.py`, `db.py`, `static/index.html`.
7) Tests & how to run: `pytest` (show one test run).
8) Next steps & extras: Docker, Redis/Celery migration, provider adapters.

What to say you implemented (good bullets for interview):
- Implemented REST API endpoints required by the assignment.
- Implemented background worker with prioritized delivery and retry logic.
- Stored preferences, templates, deliveries and implemented delivery tracking.
- Provided a small human-friendly demo UI and Docker support.
- Wrote README, DESIGN.md and tests.

Any assumptions to call out:
- Providers are simulated; real provider adapters would be plugged in later.
- Using SQLite for demo; production should use Postgres + Redis queue.
