---
type: overview
updated: 2026-08-10
canonical: documentation/PRODUCT_SPEC.md
---

# Project Overview

> **Canonical:** `documentation/PRODUCT_SPEC.md` owns product behaviour. This note is
> orientation only — it does not restate the spec.

---

## What it is

**GeoVisionV2** is a construction-site monitoring platform built as an academic thesis
prototype. It answers one question automatically and continuously: *how far along is this
construction site?*

Unattended battery-powered ESP32 cameras are installed at sites. Each wakes on a schedule,
photographs the site, geotags the image, buffers it to microSD, and uploads it over WebSocket
when WiFi is reachable. The backend runs an AI pipeline over each image to estimate the
construction stage, and derives project progress from that. Owners see progress, timelines,
and exportable reports; the public can browse whichever projects owners choose to publish.

**V2 is a clean restart.** No files, models, schemas, or APIs from V1 carry over. Do not
assume anything from V1 exists here.

---

## Who it serves

| Audience | Access |
|---|---|
| **Visitors** (not logged in) | Public homepage feed, public project pages, public profiles, search, contact, register/login |
| **Account holders** | A profile, projects they own or collaborate on, project creation |
| **Project owners** | Full control of a project: devices, collaborators, remarks, reports, and the final approval |
| **Collaborators** | Access to someone else's project at a granted permission level |
| **Devices** (ESP32) | Upload only, scoped to the one project they are paired with |

---

## The central design idea

**The AI can never complete a project.**

Four exterior stages — Foundation, Structural, Roofing, Finishing — each contribute 20%, so the
AI tops out at **80%**. The final **20%** is awarded only when the owner physically inspects
the site and marks it finished.

This is a **USER REQUIREMENT**, and it is also the platform's most defensible design feature:
a camera sees one or two faces of a building and cannot judge interior work, safety sign-off,
or handover. Reserving the last fifth for a human is honest about what computer vision can
actually establish.

See [[AI-Architecture]] for how progress is derived, and [[Open-Questions]] — the exact
formula is still unresolved (D-B2).

---

## Distinctive constraints

Things that make this project unlike a generic CRUD app, and that shape most decisions:

1. **The data source is an unattended microcontroller in a field.** It has a battery, an
   unreliable clock, intermittent WiFi, finite SD storage, and no operator. Its input is
   untrusted and its uploads must be idempotent.
2. **There is a public, unauthenticated surface.** Most of the product is behind login, but
   the homepage, search, and public project pages are open to anyone — so privacy leaks are
   real, not theoretical.
3. **The AI's output must remain historically reproducible.** Retraining must never rewrite
   past predictions, or every previously reported figure becomes unverifiable.
4. **It is a thesis.** Design choices must be *explicable and defensible*, not merely
   functional. "A neural network decided" is not an acceptable answer to "why 62%?"

---

## Technology

Locked by files already in the repository — see [[Repository-State]].

| Layer | Choice |
|---|---|
| Backend | FastAPI 0.104, SQLAlchemy 2.0 async, Pydantic v2, Alembic |
| Database | PostgreSQL 16 (prod) / SQLite via aiosqlite (dev) |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Frontend | React 18, TypeScript 5, Vite 5, Tailwind 3, React Router 6, Axios, Recharts |
| AI | PyTorch — ResNet18 classifier + YOLO element detector |
| Device | ESP32-CAM + GPS module + microSD, WebSocket upload |
| Timezone | `Asia/Manila` |

---

## Scope boundaries

**In scope for v2:** the public surface, project management, collaboration, device pairing and
automated capture, stage classification **and object detection**, progress estimation,
timelines, remarks, reference uploads, CSV/PDF reports.

**Not in scope:** payments, procurement, materials tracking, interior progress classification,
a mobile app, live video.

---

## Related

[[Current-Context]] · [[System-Architecture]] · [[AI-Architecture]] · [[Roadmap]] ·
[[Repository-State]]
