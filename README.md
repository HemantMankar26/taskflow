# TaskFlow

Distributed task orchestration & workflow automation platform.

TaskFlow lets you submit background jobs over a REST API, executes them
asynchronously across one or more Celery workers, and gives you a full
audit trail of every state transition (pending → running → success/failed/retrying).

## Architecture

- **FastAPI** — REST API for submitting and querying tasks (JWT-protected)
- **Celery + Redis** — distributed task queue; add more `worker` containers to scale horizontally
- **PostgreSQL** — task state and a full audit log (`task_events`) for every transition
- **Docker Compose** — one command spins up API, worker, Postgres, and Redis together

## Run it locally

```bash
docker compose up --build
```

This starts:
- `api` on http://localhost:8000 (interactive docs at `/docs`)
- `worker` — a Celery worker consuming tasks from Redis
- `db` — Postgres
- `redis` — broker + result backend

## Usage

```bash
# Get a demo JWT
curl -X POST "http://localhost:8000/token?username=demo"

# Submit a task
curl -X POST http://localhost:8000/tasks \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name": "send-report", "payload": "{\"report_id\": 42}"}'

# Check status
curl http://localhost:8000/tasks/<task_id> -H "Authorization: Bearer <token>"

# View full audit trail for a task
curl http://localhost:8000/tasks/<task_id>/events -H "Authorization: Bearer <token>"
```

Failed tasks automatically retry with exponential backoff up to `max_retries`,
and every attempt is logged to `task_events` for observability.

## Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

Tests run against SQLite for speed/isolation; the app itself targets Postgres
via `DATABASE_URL` in production/Docker.

## Tech Stack

Python · FastAPI · Celery · Redis · PostgreSQL · SQLAlchemy · Docker · GitHub Actions · JWT
