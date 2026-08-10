---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md
status: SCAFFOLDED — no code exists
---

# Backend Architecture

> **Canonical:** `documentation/ARCHITECTURE.md` §2. Signatures live in `CLAUDE.md`.
> **Implementation status: SCAFFOLDED.** All directories exist; all are empty.

---

## Layering

```
routes/        HTTP + WS handlers. Parse, authorize, delegate, serialize. NO business logic.
services/      Business logic. Progress math, status derivation, storage, reports, auth.
repositories/  ALL database access. Visibility filtering lives here.
models/        SQLAlchemy ORM.
schemas/       Pydantic request/response. NEVER return an ORM object from a route.
core/          Config, dependencies, permissions, exceptions, ws_manager.
```

**Placement test:** a route handler containing an `if` about *business* meaning (not
authorization) belongs in a service. A service writing SQL belongs in a repository.

---

## Why `schemas/` is separate from `models/`

ORM models carry fields the public must never see — `token_hash`, `hashed_password`, exact
coordinates. **Serialising an ORM object directly is the single most common way these leak.**
A route returns a Pydantic schema, always.

---

## Planned modules

| Module | Responsibility | Milestone |
|---|---|---|
| `core/config.py` | Pydantic `Settings`, validated at startup | M0 |
| `db/session.py` | Async engine + session factory, one per process | M0 |
| `main.py` | App, lifespan, CORS, `/health` | M0 |
| `core/permissions.py` | **The only** place authorization is decided | M1 |
| `services/auth_service.py` | Hashing, JWT | M1 |
| `services/image_storage.py` | Content-addressed storage, traversal-safe | M3 |
| `services/progress_service.py` | **The only** place the progress formula lives | M4 |
| `services/status_service.py` | Status precedence + delay flag | M7 |
| `core/ws_manager.py` | `ConnectionManager` for dashboard broadcast | M5 |

---

## Single-source-of-truth rules

Each of these has exactly **one** home. Duplicating any of them is how two answers to the same
question start to disagree:

- **Permissions** → `core/permissions.py`. Routes call it; routes never re-derive it.
- **Progress math** → `progress_service.py`. Includes the formula, multi-camera aggregation,
  and regression handling.
- **Status derivation** → `status_service.py`. Computed on read, never stored.
- **Visibility filtering** → repositories.
- **Settings** → `core/config.py`.

---

## Lifespan

One engine and one session factory **per process**, not per request. The predictor is loaded
once at startup and reused.

```python
@asynccontextmanager
async def lifespan(app):
    app.state.db_engine = create_engine_from_settings(settings)
    app.state.db_session_factory = build_session_factory(engine)
    app.state.predictor = load_predictor()      # may be None — legal, see D-C8
    app.state.connection_manager = ConnectionManager()
    yield
    # dispose engine, close sockets
```

**`load_predictor()` returning `None` is a supported state, not an error** (D-C8, PROPOSED).
The system must run fully with inference disabled — otherwise no frontend work can proceed
until the model is trained, which would serialise the whole schedule.

---

## Dependencies

Declared in `backend/requirements.txt`: FastAPI 0.104, SQLAlchemy 2.0 (asyncio), asyncpg,
aiosqlite, Pydantic 2.5 + pydantic-settings, python-jose, passlib[bcrypt], pillow,
python-multipart, alembic, pytest, pytest-asyncio, httpx.

**Missing and required — M0 must add:** `torch`, `torchvision`, `ultralytics` (D-C3),
`reportlab`, `qrcode[pil]`, `email-validator`. Also pin `bcrypt<4.1` against
`passlib==1.7.4`. See [[Risks-and-Tech-Debt]].

---

## Related

[[System-Architecture]] · [[Database-Architecture]] · [[API-Structure]] · [[Data-Flows]] ·
[[Testing-Strategy]]
