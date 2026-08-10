---
type: architecture
updated: 2026-08-10
canonical: CLAUDE.md
status: DOCUMENTED ONLY — no route file exists
---

# API Structure

> **Canonical:** `CLAUDE.md` owns the full endpoint list and exact signatures. This note is
> the shape of the surface, not the signatures — do not duplicate them here.
> **Status: DOCUMENTED ONLY.** `backend/app/api/routes/` is empty.

Base path: `/api/v1`

---

## Endpoint groups

| Group | Auth | Notes |
|---|---|---|
| `public/*` | **none** | Feed, public project, public profile, search |
| `contact` | none | Contact Us |
| `auth/*` | none → issues JWT | register (username, email, **account role**, password), login, me |
| `users/*` | JWT | Profile read/update, visibility toggle |
| `projects/*` | JWT (+ public read) | CRUD, archive, **approve** |
| `projects/{id}/members/*` | JWT | Collaboration — owner only |
| `projects/{id}/devices`, `devices/*` | JWT | Pairing, schedule, rotate token, unpair |
| `projects/{id}/assets`, `remarks` | JWT | Blueprints/renders; delay + weather notes |
| `upload`, `predict`, `history` | JWT | Image ingestion and history |
| `reports/csv`, `reports/pdf` | JWT | Export |
| `model/status`, `models/register` | JWT | Model registry |
| `ws/device` | device token | **WebSocket** — see [[Device-Architecture]] |
| `ws/dashboard` | JWT | **WebSocket** — live updates |

---

## The public surface is the risk surface

Every `public/*` query filters `is_public == True` **at the repository level, never in the
route**. Anonymous callers must never trigger an auth error — this is why
`get_current_user_optional()` exists and is required on every public route.

One `PublicProjectSchema` should be the **only** path to unauthenticated output (D-F3,
NEEDS USER DECISION). A single audited serializer is far easier to verify than per-field flags
scattered across endpoints — and verification is the part that matters.

**Never exposed publicly:** device tokens, device lists, member lists, emails, exact
coordinates, reference assets, reports, private remarks.

M6 includes a dedicated leak audit that asserts on **serialized payloads**, not on model
fields.

---

## Missing from the current specification

⚠️ **`GET /images/{id}/file` does not exist in any document.** Nothing serves image files to
the browser, yet both the dashboard and the public feed display images. Access control for a
private project's images is entirely undefined. Needed at **M3**. See [[Risks-and-Tech-Debt]].

Also absent from every document: password reset, pagination strategy.

---

## Removed from the earlier draft

`ws/public` (anonymous feed updates) is **proposed for removal** (D-F1). Visitors do not need
sub-second updates, and an unauthenticated socket is attack surface — specifically a channel
that could be mis-subscribed to a private project.

---

## Conventions

- Routes parse, authorize, delegate, serialize. **No business logic.**
- **Never return an ORM object** — always a Pydantic schema.
- Every access decision calls `core/permissions.py`. Routes never re-derive permissions.
- Errors are typed in `core/exceptions.py`, each with an HTTP status.

---

## Related

[[Backend-Architecture]] · [[Frontend-Architecture]] · [[Device-Architecture]] ·
[[Data-Flows]] · [[Database-Architecture]]
