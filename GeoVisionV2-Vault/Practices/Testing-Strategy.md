---
type: practice
updated: 2026-08-10
canonical: documentation/ROADMAP.md
status: SCAFFOLDED — no tests, no conftest.py
---

# Testing Strategy

> **Status: SCAFFOLDED.** `backend/tests/{unit,integration}/` exist and are empty. `pytest`,
> `pytest-asyncio`, and `httpx` are declared. There is **no `conftest.py`, no `pytest.ini`,
> and no test**.

---

## Layers

| Layer | Scope | Tool |
|---|---|---|
| **Unit** | Pure logic — no database, no network | pytest |
| **Integration** | Routes end-to-end against a test database | pytest + httpx |
| **Type** | Frontend compile-time correctness | `tsc --noEmit` |
| **Manual** | Hardware and browser flows | — |

---

## What must be tested — by risk, not by coverage

These are the places where a defect is silent, expensive, or both.

### Highest risk

| What | Why | Milestone |
|---|---|---|
| **Filename parsing** including the underscore-in-code case | `split("_")[0]` is wrong and *looks* right; would silently misattribute every device image | M3 |
| **Permission matrix — one case per cell** | Table-driven. An access-control gap is invisible until exploited | M1 |
| **Public payload leak audit** | Assert on the **serialized payload**, not model fields. Tokens, emails, member lists, exact coordinates | M6 |
| **Upload idempotency** | Correct firmware retries; if retries duplicate, correct behaviour corrupts data | M3 |
| **Progress formula** | Boundary values, transitions, and that it cannot exceed 80% | M4 |

### Also required

- **Private project invisible to non-members** — listing, detail, and search
- **Private profile** returns only the "account is private" state
- **Membership grants access** to a private project at the right level
- **Approval gate:** owner-only, requires ≥80%, awards exactly 20%
- **Failed inference** is recorded, not dropped, and does not roll back the upload
- **The system runs fully with no model loaded** (D-C8)
- **Multi-camera aggregation** excludes non-reporting cameras rather than zeroing them
- **Device token** hashing and immediate revocation on unpair
- **GPS/clock validation** flags rather than silently storing bad values
- **Path traversal** attempt on upload
- **Oversize / wrong-type** rejection before buffering

---

## Fixtures needed at M0

- In-memory SQLite session fixture (`aiosqlite` is already declared)
- `httpx` async client fixture
- **An anonymous client fixture** — public endpoints must be tested *without* a token, and it
  is easy to accidentally test them while authenticated

---

## Principles

**Test behaviour, not implementation.** Assert on serialized API responses, not on internal
call sequences.

**Every bug gets a regression test** before the fix.

**Never mark work complete without a test.** Finished-but-untested is PARTIALLY IMPLEMENTED —
see [[Status-Vocabulary]].

**Test the empty states.** Most of this project's life is spent with no images and no model.
Those paths will run more often than the happy path for months.

---

## What is impractical to automate

- ESP32 wake/sleep cycles, battery behaviour, SD-card exhaustion
- GPS acquisition in the field
- Real WiFi loss and backlog replay timing
- Model *accuracy* (that is evaluation, not testing — it belongs in
  [[Dataset-and-Model-Strategy]])

Test the **backend's handling** of these instead: malformed timestamps, out-of-order arrivals,
duplicate submissions, implausible coordinates. The device can be simulated; the field cannot.

---

## M0 target

One real passing test — `GET /health` returns 200 — plus working fixtures. Its purpose is to
prove the harness runs, not to prove behaviour.

---

## Related

[[Development-Rules]] · [[Roadmap]] · [[Backend-Architecture]] · [[Risks-and-Tech-Debt]]
