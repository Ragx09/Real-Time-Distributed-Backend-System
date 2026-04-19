# Real-Time Distributed Backend System

Production-oriented Django backend with REST APIs, JWT auth, Redis-backed WebSockets, Celery workers, PostgreSQL persistence, and Docker Compose orchestration.

## Stack

- Django + Django REST Framework
- Channels + Redis channel layer
- Celery + Celery Beat + Redis broker/result backend
- PostgreSQL
- Docker Compose

## Architecture

```text
Client
  -> REST API (Django/DRF)
    -> PostgreSQL for durable writes
    -> Redis cache for hot reads
    -> Celery task queue for async work
  -> WebSocket (Channels/ASGI)
    -> Redis channel layer
    -> User groups and event broadcast groups

User registration
  -> create user
  -> enqueue welcome notification task
  -> persist notification
  -> push over /ws/notifications/

Event creation
  -> persist event
  -> enqueue process_event_task
  -> enqueue broadcast notification
  -> broadcast over /ws/events/
```

## Project Layout

```text
project/
  apps/
    core/
    users/
    notifications/
    events/
    realtime/
  config/
  celery_app/
  scripts/
```

## Endpoints

### REST

- `POST /api/auth/register/`
- `POST /api/auth/login/`
- `GET /api/notifications/`
- `PATCH /api/notifications/<id>/read/`
- `GET /api/events/`
- `POST /api/events/`
- `GET /health/`

### WebSockets

- `ws://localhost:8000/ws/notifications/?token=<jwt_access_token>`
- `ws://localhost:8000/ws/events/?token=<jwt_access_token>`

Message format:

```json
{
  "type": "notification",
  "payload": {}
}
```

Heartbeat:

```json
{
  "type": "ping",
  "payload": {}
}
```

The server answers with:

```json
{
  "type": "pong",
  "payload": {}
}
```

## Run With Docker

```bash
cd project
docker-compose up --build
```

The entrypoint waits for PostgreSQL and Redis, generates migrations, and applies them automatically.

## Local Development

```bash
cd project
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
python manage.py makemigrations users notifications events
python manage.py migrate
uvicorn config.asgi:application --host 0.0.0.0 --port 8000
celery -A celery_app worker -l info -Q default,notifications,events,maintenance
celery -A celery_app beat -l info
```

## Testing

```bash
python manage.py test apps
python scripts/ws_load_sim.py --url "ws://localhost:8000/ws/events/?token=<jwt>" --clients 50 --duration 10
```

## Scaling Notes

- Channels uses Redis group fan-out, which avoids per-node sticky state.
- WebSockets are async and avoid blocking I/O in consumer handlers.
- Celery isolates background work from request/response latency.
- PostgreSQL queries are indexed for notification and event access paths.
- Redis caching reduces repeated reads for paginated notifications and hot event lookups.
- Horizontal scaling is straightforward: add more `web` and `celery-worker` replicas behind a load balancer.

## Observability

- JSON-style structured logs
- Request logging middleware
- Global error handling middleware
- Celery task logging
- `/health/` endpoint

## Tradeoffs

- WebSocket auth uses JWT query parameters for simplicity and easy client interoperability; in stricter environments you may prefer subprotocol/header-based token transport through a trusted proxy.
- Auto-generating migrations in the container boot path is convenient for demos and onboarding, but production deployments usually build migrations in CI and apply them in a controlled release step.
- Broadcast notification fan-out currently enqueues one task per user for durability. For very large fleets, move to topic-based notification preferences and batched delivery workers.
