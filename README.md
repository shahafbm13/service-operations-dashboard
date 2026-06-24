# Service Operations Dashboard

A full-stack internal operations tool for engineering teams to track service issues, prioritize incidents, and update issue status from a React dashboard.

## Project Summary

Service Operations Dashboard simulates the kind of tooling engineering and operations teams use to monitor operational issues across microservices. It provides filtering, sorting, deterministic priority scoring, and status workflows — packaged as a clean, portfolio-ready project with Docker-based local development.

## Main Features

- **Issue tracking** — CRUD-style API for operational issues with rich metadata (service, environment, category, severity, status)
- **Priority scoring engine** — Deterministic scoring based on severity, environment, user impact, customer-facing flag, recurrence, and status
- **Dashboard overview** — Summary cards and top-priority issue list
- **Issues table** — Filterable, sortable table with badges for severity, status, and flags
- **Issue detail view** — Full details, score explanation, recommended action, and status update control
- **Automation scripts** — Seed data and random issue generator for demo and testing
- **Backend tests** — pytest coverage for API endpoints and priority engine

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Frontend | React, TypeScript, Vite, React Router, TanStack Query |
| Backend | Python, FastAPI, Pydantic, SQLAlchemy |
| Database | PostgreSQL |
| Infrastructure | Docker, Docker Compose |
| Testing | pytest, httpx |

## Architecture Overview

```
┌─────────────────┐     HTTP/JSON      ┌─────────────────┐
│  React Frontend │ ◄────────────────► │  FastAPI Backend │
│  (port 5173)    │                    │  (port 8000)     │
└─────────────────┘                    └────────┬────────┘
                                                │
                                                │ SQLAlchemy
                                                ▼
                                       ┌─────────────────┐
                                       │   PostgreSQL    │
                                       │   (port 5432)   │
                                       └─────────────────┘
```

**Backend layers:**
- `routers/` — HTTP endpoints
- `services/` — Business logic and query building
- `priority_engine.py` — Standalone scoring module
- `models.py` / `schemas.py` — Database and API models

**Frontend layers:**
- `pages/` — Route-level views (Overview, Issues, Issue Detail)
- `api/` — Typed API client
- `components/` — Reusable UI (Layout, Badges, State messages)
- `types/` — Shared TypeScript interfaces

## Local Setup

### Option 1: Docker Compose (recommended)

```bash
git clone <repo-url>
cd service-operations-dashboard
docker compose up --build
```

Then open:
- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API docs:** http://localhost:8000/docs

The database is seeded automatically on first startup.

### Option 2: Manual setup

**Prerequisites:** Python 3.12+, Node.js 18+, PostgreSQL 16+

**Backend:**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Set database URL
export DATABASE_URL=postgresql://postgres:postgres@localhost:5432/service_ops

python scripts/seed_data.py
uvicorn app.main:app --reload
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

## API Examples

**Health check:**
```bash
curl http://localhost:8000/health
```

**List all issues:**
```bash
curl http://localhost:8000/issues
```

**Filter production critical issues:**
```bash
curl "http://localhost:8000/issues?environment=production&severity=critical"
```

**Sort by priority score:**
```bash
curl "http://localhost:8000/issues?sort_by=priority_score&sort_order=desc"
```

**Get issue summary:**
```bash
curl http://localhost:8000/issues/summary
```

**Get top priority issues:**
```bash
curl http://localhost:8000/issues/top-priority?limit=5
```

**Update issue status:**
```bash
curl -X PATCH http://localhost:8000/issues/1/status \
  -H "Content-Type: application/json" \
  -d '{"status": "in_progress"}'
```

## How Priority Scoring Works

The priority engine calculates a deterministic score from operational context:

| Factor | Points |
|--------|--------|
| Severity: low / medium / high / critical | 10 / 25 / 50 / 80 |
| Environment: dev / staging / production | 0 / 5 / 20 |
| Affected users: 1–9 / 10–99 / 100–999 / 1000+ | 2 / 5 / 10 / 15 |
| Customer-facing | +10 |
| Recurring issue | +8 |
| Status multiplier: open / in_progress / resolved / ignored | ×1.0 / ×0.85 / ×0.2 / ×0.1 |

**Tier thresholds:**
- **Critical:** score ≥ 75
- **High:** score ≥ 50
- **Medium:** score ≥ 25
- **Low:** score < 25

Each issue also receives a human-readable explanation and a recommended next action based on its tier and context.

## Automation Scripts

**Seed demo data:**
```bash
cd backend
python scripts/seed_data.py
```

**Generate random issues:**
```bash
cd backend
python scripts/generate_issues.py --count 10
```

## Running Tests

```bash
cd backend
pip install -r requirements.txt
pytest -v
```

## Screenshots

> Add screenshots here after running the app locally.

Suggested captures for your README and CV:

1. **Overview page** — Summary cards + top priority issues list
2. **Issues table** — Full table with filters applied (e.g. production + open)
3. **Issue detail page** — Priority score, explanation, and status update
4. **API docs** — FastAPI Swagger UI at `/docs`

## Future Improvements

- User authentication and role-based access
- Issue assignment and team ownership
- Real-time updates via WebSockets
- Integration with alerting systems (PagerDuty, Slack)
- Historical trend charts and SLA tracking
- Database migrations with Alembic
- End-to-end tests with Playwright

## CV-Ready Project Description

**Service Operations Dashboard** | Personal Project  
React · TypeScript · Python · FastAPI · PostgreSQL · Docker

Built a full-stack internal operations dashboard for tracking service issues, prioritizing incidents, and updating issue status. Developed a FastAPI backend with PostgreSQL models, filtering and sorting APIs, deterministic priority scoring, and status workflows, plus a React TypeScript dashboard for operational summaries, issue triage, and detailed issue views. Added Docker Compose, seed data, automation scripts, and backend API tests to create a production-style local development workflow.

## License

MIT
