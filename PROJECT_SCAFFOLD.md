# GeoVision V2 Project Scaffold

This folder contains a **complete, ready-to-implement project structure** for building GeoVision from scratch.

> **Note on this document.** Its role — describing what exists and what to do next — is now
> owned more accurately by [documentation/ROADMAP.md](documentation/ROADMAP.md), which
> carries a verified file-by-file assessment, a gap analysis, and the milestone plan. This
> file is retained as the original scaffold rationale. **If the two disagree, ROADMAP.md is
> correct.** Consider retiring this file once M0 completes.
>
> Known inaccuracies here: the setup commands do not work yet (see
> [ROADMAP.md §2](documentation/ROADMAP.md) — Docker, frontend config, and Alembic are all
> non-functional as configured).

## What's Included

✅ **Complete Folder Structure**
- `backend/` → API + database + services
- `dashboard/` → React frontend with components
- `ai/` → Model inference folder
- `documentation/` → Setup, API, architecture guides
- `.claude/` → For future Claude session notes

✅ **Configuration Files**
- `.env.example` → All environment variables (copy to `.env`)
- `package.json` → Frontend dependencies
- `backend/requirements.txt` → Python dependencies
- `docker-compose.yml` → PostgreSQL + backend + frontend services
- `.gitignore` → Standard Python/Node ignores

✅ **Documentation**
- `documentation/PRODUCT_SPEC.md` → **What the product does** (read this first!)
  - Visitor vs. account-holder surfaces
  - Project folder, stage percentages, camera pairing
  - Profile privacy, collaboration, status lifecycle
- `CLAUDE.md` → **Master implementation guide**
  - Core domain rules (progress math, naming, permissions)
  - Complete architecture overview
  - 6-phase implementation steps (with exact APIs and signatures)
  - Design principles and patterns
  - Next steps for new Claude session

✅ **Empty but Organized**
- All folders created and ready for implementation
- No code yet — scaffold is design-only
- Follows exact structure from original GeoVision (proven working)

---

## Next Steps (For New Claude Session)

### Step 1: Read Documentation
```
1. Open documentation/PRODUCT_SPEC.md  (what to build)
2. Open CLAUDE.md                      (how to build it)
3. Internalize the Core Domain Rules   (progress math, naming, roles)
4. Follow Implementation Steps (Phases 1-6) in order
```

### Step 2: Set Up Local Dev
```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd dashboard
npm install
```

### Step 3: Copy Environment
```bash
cp .env.example .env
# Edit .env if needed (local dev uses SQLite by default)
```

### Step 4: Implement Phase by Phase
- **Phase 1**: Backend foundation (config, models, auth, session, permissions)
- **Phase 2**: API routes (public, projects, members, devices, assets, predict, WebSocket)
- **Phase 3**: AI integration (model loading, prediction, progress + status services)
- **Phase 4**: Frontend foundation (public pages, profiles, project folder, hooks)
- **Phase 5**: Integration, notifications, testing, documentation
- **Phase 6**: Public surface hardening (leak audit, rate limits, WS scoping)

### Step 5: Test Locally
```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# Start frontend (new terminal)
cd dashboard
npm run dev

# Visit http://localhost:5173
```

---

## Key Files to Read First

1. **documentation/PRODUCT_SPEC.md** — Functional spec (visitor flows, stages, cameras, collaboration)
2. **CLAUDE.md** — Complete implementation blueprint
3. **README.md** — Quick start guide
4. **docker-compose.yml** — If using Docker for PostgreSQL

---

## Architecture Highlights

- **Backend**: FastAPI + SQLAlchemy async ORM (type-safe)
- **Frontend**: React 18 + TypeScript + Tailwind (type-safe)
- **Public surface**: Anonymous homepage feed, search, and public project folders
- **Real-time**: WebSocket for device uploads + dashboard live updates
- **Database**: SQLite locally (auto-created), PostgreSQL in production
- **Auth**: JWT tokens + device pairing (token + QR)
- **Progress**: 4 stages x 20% AI ceiling + 20% owner approval gate
- **Privacy**: Independent project and profile visibility, one shared permission matrix
- **Collaboration**: Per-project membership roles distinct from account job titles

---

## For Claude Code Sessions

When you open this folder in a fresh Claude Code window:

1. Set working directory to `/f/geovisionV2`
2. Read `CLAUDE.md` (the master guide)
3. Follow the implementation steps **exactly** (order matters)
4. Each phase builds on the previous — don't skip ahead
5. Refer back to CLAUDE.md for API signatures and design decisions

**This scaffold is intentionally design-first, code-empty.** That way you can implement with full context and zero legacy baggage.

---

## Why This Approach?

- **No cruft**: Fresh start, no old code to refactor
- **Clear design**: CLAUDE.md specifies every API, every model, every component
- **Proven pattern**: Based on original GeoVision (which works)
- **Concise**: No unnecessary abstractions, just the essentials
- **Maintainable**: Follows consistent patterns throughout

Start with Phase 1. Happy building! 🚀
