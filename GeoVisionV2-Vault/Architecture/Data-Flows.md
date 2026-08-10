---
type: architecture
updated: 2026-08-10
canonical: documentation/ARCHITECTURE.md §4.2
status: DOCUMENTED ONLY
---

# Data Flows

The five workflows that cross component boundaries. These are where most bugs will live,
because each one spans layers owned by different notes.

---

## 1. Image ingestion — the central pipeline

**Transport-independent.** Every path — device WebSocket, manual browser upload, backlog
replay — runs the **same sequence**. This is why the transport sits behind a service
interface.

```
receive bytes + metadata
  → authenticate (token → device → project; or JWT → user → permission)
  → validate (size, extension, magic bytes, filename convention)
  → hash (sha256)
  → dedupe check ──────────── already present? return existing result, STOP
  → persist file to storage
  → create Image row (GPS, captured_at, received_at, photo_number)
  → COMMIT                    ←←← image is durable BEFORE inference runs
  → run inference
  → create Prediction row (model_id, class names, probability vector)
  → recompute project progress
  → broadcast to dashboard listeners
```

### Two orderings that must not be changed

**Commit before inference.** Inference is the slowest and most failure-prone step. If it ran
inside the upload transaction, a model crash would lose the image — and the device may already
have deleted its SD copy after an acknowledged upload. Persist first, analyse second; a failed
prediction can always be retried against a stored image.

**Dedupe before persist.** A retry that reaches storage before the dedupe check wastes disk
and races the unique constraint.

Related: [[Device-Architecture]] · [[Database-Architecture]] · [[AI-Architecture]]

---

## 2. Inference and progress — revised for D-B10

```
IMAGE
  → PREPROCESS              normalize; perspective/angle + lighting correction
                            (record transform params — needed for reproducibility)
  → [frame-validity gate]   🔓 D-C9 — if adopted, unusable frames stop HERE
                            (stored and shown, but excluded from aggregation)
  → YOLOv8 DETECT           elements; admit detections above the threshold
  → ELEMENT EVIDENCE        per class: counts (discrete) + coverage (continuous, union-of-area)
  → RUBRIC                  🔓 D-B9 — weighted indicators per stage
        · unobserved indicators renormalized, NOT scored 0
        · transient elements (formwork, scaffolding): absence after presence = progress
  → 4 INDEPENDENT STAGE SCORES     each 0–20, may overlap
  → per-camera vector → project vector   (REPORTING cameras only — D-B4)
  → ratchet + flag drops    (D-B3; advances accepted, regressions confirmed — D-B6)
  → OVERALL = sum, capped at 80
  → if >= 80% AND not approved → prompt the Project Handler
  → broadcast
```

Three rules that must not be violated:

> **Confidence admits evidence; it never scales progress.** A detection either counts or it
> does not. Progress comes from *how much* was found.

> **Unobserved is not zero.** A stage whose indicators are not visible is *unobserved*.
> Scoring it 0% reports a hidden completed roof as not started.

> **Store the evidence, not just the scores.** Rubric weights will change during evaluation;
> stored evidence lets progress be recomputed without re-running inference.

⚠️ All of this lives **only** in `progress_service.py`. Never inline it.

Related: [[AI-Architecture]] · [[Backend-Architecture]] · [[Dataset-and-Model-Strategy]]

---

## 3. Device pairing and configuration

```
owner: Pair device → choose face + schedule
  → server generates token, stores ONLY the hash
  → returns plaintext token ONCE, as text + QR
  → owner writes it into the ESP32

later, on every device connect:
  device presents token in the FIRST FRAME (never the query string)
  → server resolves project from the token hash
  → server PUSHES capture schedule + server clock   ←←← required, not optional
  → device uploads (see flow 1), heartbeats, sleeps
```

The schedule push is what makes "the owner can change capture time from the dashboard"
actually work against a device that is asleep almost all the time.

Related: [[Device-Architecture]] · [[API-Structure]]

---

## 4. Public browsing (anonymous)

```
visitor → homepage feed
  → repository filters is_public == True   ←←← at the REPOSITORY, never in the route
  → PublicProjectSchema serializes          ←←← the ONLY path to unauthenticated output
      name · intended use · location text · APPROXIMATE gps (D-F4, unresolved)
      progress · stages · timeline · status · latest image + timestamp
      handler name (link only if their profile is public — D-A5)
  → click through → public project page → map link
```

**Never in this output:** device tokens, device lists, member lists, emails, exact
coordinates, assets, reports, private remarks.

Anonymous callers must never trigger an auth error — hence `get_current_user_optional()` on
every public route.

Related: [[API-Structure]] · [[Frontend-Architecture]] · [[Open-Questions]]

---

## 5. Completion and approval

```
AI progress reaches 80%   (hard ceiling — the AI can NEVER exceed this)
  → status AWAITING_APPROVAL
  → owner prompted to inspect the site physically
  → owner marks finished  → +20% → 100%, status COMPLETED
```

The prompt is a **computed state** (`progress >= 80 AND approved_at IS NULL`), not a stored
notification — which is why there is no `Notification` table.

Approval is **owner-only**. Proposed mechanics (D-B1): overridable below 80% with a recorded
reason, and reversible.

Related: [[AI-Architecture]] · [[Database-Architecture]] · [[Project-Overview]]

---

## Related

[[System-Architecture]] · [[Backend-Architecture]] · [[Device-Architecture]] ·
[[Database-Architecture]] · [[AI-Architecture]]
