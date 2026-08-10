# GeoVision V2

Construction site monitoring platform combining AI-based progress estimation with a real-time dashboard and unattended camera devices.

## Quick Start

### Local Development (SQLite)

```bash
cp .env.example .env

# Backend — run from backend/, not the repo root
cd backend
python -m venv .venv
source .venv/bin/activate               # PowerShell: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload

# Frontend (new terminal) — run from dashboard/, package.json lives there
cd dashboard
npm install
npm run dev
```

> PowerShell needs the leading `.\` on `Activate.ps1`. Both commands must be run from their
> own subdirectory — see [SETUP.md §7](./documentation/SETUP.md) if either fails.

Visit http://localhost:5173 (frontend) and http://localhost:8000/docs (backend API docs).

The AI stack is optional until M4 — `pip install -r requirements-ai.txt` adds it.

### Docker (PostgreSQL) — ⚠️ unverified

```bash
docker compose up --build
```

Full instructions and per-step verification status: **[documentation/SETUP.md](./documentation/SETUP.md)**.

## Status

**Milestone M0 complete — the repository runs.** Backend, frontend, migrations, and tests all
work; there are **no product features yet** (those begin at M1). See
[documentation/ROADMAP.md](./documentation/ROADMAP.md).

Docker is configured but **unverified** — see [SETUP.md §5](./documentation/SETUP.md).

## Documentation

- **[documentation/PRODUCT_SPEC.md](./documentation/PRODUCT_SPEC.md)** — What the product does (visitor + account-holder flows, stage math, camera pairing, collaboration)
- **[documentation/ARCHITECTURE.md](./documentation/ARCHITECTURE.md)** — Technical design (system boundaries, data model, AI architecture)
- **[documentation/DECISIONS.md](./documentation/DECISIONS.md)** — Open architectural decisions awaiting a ruling
- **[documentation/ROADMAP.md](./documentation/ROADMAP.md)** — Current state, gap analysis, milestone plan
- **[CLAUDE.md](./CLAUDE.md)** — Implementation guide for AI coding sessions
- **[documentation/SETUP.md](./documentation/SETUP.md)** — Local dev, Docker, deployment (with verification status per step)
- **[documentation/ANNOTATION_SPEC.md](./documentation/ANNOTATION_SPEC.md)** — Dataset contract: element classes, geometry, labelling rules *(proposed)*
- `documentation/API.md` — *planned (M1)*: endpoint summary, once an API exists

## Project Structure

```
backend/       → FastAPI + SQLAlchemy + WebSocket
dashboard/     → React + TypeScript + Tailwind
ai/            → Model loading + inference
documentation/ → Setup, API, architecture guides
```

## Key Features

- **Public feed**: Visitors browse public construction sites with GPS, map links, and the timestamp of the latest capture — no account required
- **Search**: Find project owners, locations, or projects by name
- **Profiles**: Every account holder has a profile, set public or private, listing the projects they handle
- **Authentication**: JWT tokens + device pairing; registration captures a construction-domain role
- **Project folders**: Progress, timeline graph, deadline, status, stage percentages, remarks, blueprint/render uploads
- **AI Pipeline**: ResNet18 (4-stage classification) + optional YOLOv8 (objects)
- **Progress model**: 4 exterior stages x 20% = 80% AI ceiling, + 20% awarded only by owner inspection
- **ESP32-CAM**: QR/token pairing, scheduled wake-and-capture, geotagging, SD buffering, automatic WebSocket upload
- **Multi-camera**: Several cameras per site, weighted-average progress across captured faces
- **Real-time**: Device -> Backend -> Dashboard via WebSocket, no refresh needed
- **Collaboration**: Add other account holders to a project as manager, editor, engineer, employee, or viewer
- **Privacy**: Independent project and profile visibility, enforced by a single permission matrix
- **Reports**: CSV/PDF export of full project progression
- **Model Registry**: Switch between trained checkpoints

## Technology Stack

**Backend**: FastAPI, SQLAlchemy, PostgreSQL/SQLite, WebSocket  
**Frontend**: React 18, TypeScript, Tailwind CSS, Recharts  
**AI**: PyTorch (ResNet18, YOLOv8), PIL  
**Auth**: JWT (FastAPI), localStorage (React)

## Environment Variables

Copy `.env.example` to `.env` and fill in:

```bash
cp .env.example .env
```

Key variables:
- `DATABASE_URL`: SQLite for dev, PostgreSQL for production
- `BACKEND_SECRET_KEY`: JWT signing key
- `BACKEND_CORS_ORIGINS`: Allowed frontend origin
- `RESNET18_WEIGHTS_PATH`: Path to trained model checkpoint

## Testing

```bash
# Backend unit tests
cd backend
pytest tests/unit/

# Backend integration tests (requires database)
pytest tests/integration/

# Frontend type check
cd dashboard
npm run type-check
```

## Deployment

1. Set `DATABASE_URL` to production PostgreSQL
2. Register AI model weights via `/models/register` endpoint
3. Run migrations: `alembic upgrade head`
4. Start backend: `uvicorn app.main:app --workers 4`
5. Build frontend: `npm run build`, serve `dist/` folder

## Contributing

- Follow existing code patterns (see original GeoVision repository)
- Add tests for new features
- Keep API routes concise (logic in services)
- Use Pydantic schemas for all request/response validation
- Update documentation alongside code changes

## License

Academic thesis project. *(A LICENSE file is planned in M0 — it does not exist yet.)*
