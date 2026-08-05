Notification Service — Quick Start

Overview
- FastAPI backend that accepts notifications, stores them, and processes delivery via a background worker (simulated providers).

Quick run (local, minimal):

1. Create virtualenv and install:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Run the app:

```bash
uvicorn main:app --reload
```

3. API endpoints:
- POST /notifications -> send a notification (creates and queues)
- GET /notifications/{id} -> get notification status
- GET /users/{user_id}/notifications -> list notifications for a user
- POST /users/{user_id}/preferences -> set channel preferences

Tests and CI
- Run tests locally:

```bash
.venv/bin/pytest -q
```

CI is provided via GitHub Actions in `.github/workflows/ci.yml` (runs tests and a `black` check).

Notes
- SQLite used for demo. Swap to Postgres by changing `DATABASE_URL` in `db.py`.
- Delivery is simulated; no external providers called.
