---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md
status: PROPOSED (unless marked otherwise)
---

# System Architecture

> **Canonical:** `documentation/ARCHITECTURE.md` §1–2. Everything here is **PROPOSED** unless
> labelled otherwise — see [[Status-Vocabulary]].

---

## Five components

```
┌─────────────┐   WebSocket    ┌──────────────────────────────┐
│  ESP32-CAM  │───────────────>│           BACKEND            │
│  + GPS + SD │   (DECIDED)    │       FastAPI + async        │
└─────────────┘                │   API · Services · Repos     │
┌─────────────┐   REST + WS    │                              │
│  DASHBOARD  │<──────────────>│                              │
│ React + TS  │                └──────────────┬───────────────┘
└─────────────┘                               │
                     ┌─────────────┬──────────┴──────┬──────────────┐
                ┌────▼────┐  ┌─────▼─────┐     ┌──────▼──────┐
                │ POSTGRES│  │  STORAGE  │     │  AI RUNTIME │
                │ /SQLite │  │  images   │     │  in-process │
                └─────────┘  └───────────┘     └─────────────┘
```

| Component | Responsibility |
|---|---|
| **ESP32-CAM** | Capture, geotag, buffer to SD, upload. See [[Device-Architecture]] |
| **Backend** | All logic, persistence, authorization, orchestration. See [[Backend-Architecture]] |
| **Dashboard** | Presentation only. See [[Frontend-Architecture]] |
| **Database** | See [[Database-Architecture]] |
| **Storage** | Image and asset files, content-addressed |
| **AI runtime** | In-process inference. See [[AI-Architecture]] |

---

## Boundary rules

These are the rules that cost the most to violate. Full reasoning in `ARCHITECTURE.md` §1.

1. **The dashboard never talks to the AI runtime or storage directly.** Everything goes
   through the backend API. No signed direct-upload URLs in v2.
2. **The device never sends a project ID.** It presents a pairing token and the backend
   resolves the project — a device that could name its own project could write into any
   project.
3. **The AI runtime never touches the database.** It takes an image path and returns a plain
   result object. Persistence is the caller's job. This keeps the model testable without a
   database and swappable without touching the schema.
4. **Training never runs inside the API process.** Training is an offline script producing a
   checkpoint; the API only ever *loads* checkpoints.
5. **Repositories own visibility filtering.** A route must never hand-write a
   `WHERE is_public` clause — that is how private data leaks when someone adds an endpoint.

---

## Transport — DECIDED (D-D7)

| Channel | Transport | Why |
|---|---|---|
| Device → backend | ✅ **WebSocket** | Persistent connection avoids a TLS handshake per image on backlog replay; server pushes capture schedule + clock on connect; heartbeat gives Offline detection without polling |
| Backend → dashboard | ✅ **WebSocket** | Server-initiated push to an open browser — this is what removes the refresh |
| Backend → public feed | ❌ **None** | Visitors do not need sub-second updates; an unauthenticated socket is attack surface for no benefit (D-F1, PROPOSED) |

The device leg is **genuinely bidirectional**: the owner changes the capture schedule from the
dashboard, and that change must reach a device that is asleep almost all the time. Pushing
schedule and server clock on connect is a **required** protocol feature.

Authentication happens in the **first frame, never the query string** — query strings are
written to access logs in plaintext.

---

## Configuration

All tunables come from environment variables via a Pydantic `Settings` object — see
`.env.example`. Stage weights, status thresholds, and confidence thresholds are **config, not
literals**: they will be tuned during evaluation, and a thesis needs those values stated in one
auditable place.

Settings validate at startup. A missing or malformed value fails the process, never a request.

---

## Related

[[Backend-Architecture]] · [[Frontend-Architecture]] · [[AI-Architecture]] ·
[[Database-Architecture]] · [[Device-Architecture]] · [[Data-Flows]] · [[API-Structure]]
