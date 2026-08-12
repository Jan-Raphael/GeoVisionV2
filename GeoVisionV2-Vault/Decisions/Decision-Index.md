---
type: index
updated: 2026-08-10
canonical: documentation/DECISIONS.md
---

# Decision Index

> **Canonical:** `documentation/DECISIONS.md` holds all 36 entries in full — problem, options,
> recommendation, thesis fit, consequences, and timing. **This note indexes only.** Read the
> canonical entry before implementing anything.
>
> Labels defined in [[Status-Vocabulary]]. **Never promote PROPOSED → DECIDED.**

**Totals:** 44 decisions · 5 USER REQUIREMENT · 3 USER DECISION · 1 DECIDED · 26 PROPOSED ·
1 SUPERSEDED · **9 open**
*(mixed-provenance entries — D-B1, D-B4, D-D5 — count under two labels)*

---

## ✅ Resolved

| ID | Ruling | Label | Date |
|---|---|---|---|
| **D-B10** | **Detection-first evidence pipeline**; overlapping stages; progress from aggregated evidence, not classification | USER REQUIREMENT | 2026-08-10 |
| **D-C3** | Object detection **is** in scope — part of the stated research contribution | USER REQUIREMENT | 2026-08-10 |
| **D-D7** | **WebSocket** for the device upload leg (and the dashboard leg) | DECIDED | 2026-08-10 |
| **D-B8** | Stage 2 is **Structural**; 4 stages × 20% = 80% + 20% manual | USER DECISION | 2026-08-10 |
| **D-A3** | Soft-deactivate; transfer ownership; no hard delete while owning; history preserved | USER DECISION | 2026-08-10 |
| **D-A7** | Projects **archived, never deleted**; owner can restore | USER DECISION | 2026-08-10 |
| **D-B2** | ⚠️ **SUPERSEDED** by D-B10 — resolved structurally, not by ruling. No terminal class needed | — | 2026-08-10 |

---

## 🔴 Open — 9

Full detail and urgency in [[Open-Questions]].

| ID | Question | Needed by |
|---|---|---|
| **D-C10** | Boxes vs. polygons; final element class list | 🔥 **URGENT — blocks annotation now** |
| **D-C9** | Does ResNet18 stay, and in what role? | **before annotation** |
| **D-C11** | Evaluation methodology and ground truth | **decide with D-C10** |
| **D-B9** | The stage evidence rubric (domain knowledge) | M4 |
| D-A2 | Permission matrix per project role | M1 |
| D-F3 | Which project fields are public | M2 |
| D-D5 | SD-card-full policy | M5 |
| D-E5 | Deployment target / device reachability | M5 (lead time) |
| D-F4 | Public GPS precision | M6 |

---

## A — Access, ownership, lifecycle

| ID | Topic | Label |
|---|---|---|
| D-A1 | Account role vs. project role — two separate concepts | PROPOSED |
| D-A2 | Permission matrix per project role | 🔴 NEEDS USER DECISION |
| D-A3 | Ownership transfer, account deletion | ✅ USER DECISION |
| D-A4 | Member removal keeps content and attribution | PROPOSED |
| D-A5 | Profile visibility independent of project visibility | PROPOSED |
| D-A7 | Archive only, never delete | ✅ USER DECISION |

## B — Progress and stages

| ID | Topic | Label |
|---|---|---|
| D-B1 | 80% + 20% approval model; override and reversibility | USER REQUIREMENT + PROPOSED |
| D-B2 | Confidence vs. progress; terminal class | ⚠️ SUPERSEDED by D-B10 |
| D-B3 | Progress regression — flag, never silently clamp | PROPOSED |
| D-B4 | Multi-camera aggregation; exclude non-reporting cameras | USER REQUIREMENT + PROPOSED |
| D-B5 | Camera disagreement is information, not noise | PROPOSED |
| D-B6 | Stage regression needs confirmation; advances do not | PROPOSED |
| D-B7 | Global stage list, not per-project-type table | PROPOSED |
| D-B8 | Stage 2 is **Structural** | ✅ USER DECISION |
| D-B9 | The stage evidence rubric — defines progress | 🔴 NEEDS USER DECISION |
| D-B10 | **Detection-first evidence pipeline; overlapping stages** | ✅ USER REQUIREMENT |

## C — AI architecture

| ID | Topic | Label |
|---|---|---|
| D-C1 | Classifier + **one** element detector + deterministic policy | PROPOSED |
| D-C3 | Object detection in scope | ✅ USER REQUIREMENT |
| D-C4 | Dataset versioning by manifest | PROPOSED |
| D-C5 | Model registry; class names not indices; history immutable | PROPOSED |
| D-C6 | Offline training; explicit promotion | PROPOSED |
| D-C7 | Failed inference recorded, never dropped | PROPOSED |
| D-C8 | No model / no images are first-class states | PROPOSED |
| D-C9 | Does ResNet18 stay, and in what role? | 🔴 NEEDS USER DECISION |
| D-C10 | Boxes vs. polygons; final element class list | 🔥 NEEDS USER DECISION |
| D-C11 | Evaluation methodology and ground truth | 🔴 NEEDS USER DECISION |
| D-C12 | 3D reference deferred; expected-quantities form instead | PROPOSED |

## D — Devices

| ID | Topic | Label |
|---|---|---|
| D-D1 | Token in first frame, never the query string | PROPOSED |
| D-D2 | Dedupe by content hash + semantic key | PROPOSED |
| D-D3 | GPS validated against project location; no-fix is NULL | PROPOSED |
| D-D4 | Store both device and server time; flag drift | PROPOSED |
| D-D5 | Offline buffering; **SD-full policy open** | USER REQUIREMENT + 🔴 NEEDS USER DECISION |
| D-D6 | Unpairing keeps images | PROPOSED |
| D-D7 | **WebSocket** device transport | ✅ DECIDED |
| D-D9 | `firmware/` lives in this repository | PROPOSED |

## E / F / G — Storage, public surface, reporting

| ID | Topic | Label |
|---|---|---|
| D-E1 | Filesystem storage behind a service interface | PROPOSED |
| D-E4 | Status computed on read, never stored | PROPOSED |
| D-E5 | Deployment target / ESP32 reachability + TLS | 🔴 NEEDS USER DECISION |
| D-F1 | No public WebSocket | PROPOSED |
| D-F2 | Search via SQL `ILIKE` | PROPOSED |
| D-F3 | Which project fields are public | 🔴 NEEDS USER DECISION |
| D-F4 | Public GPS precision | 🔴 NEEDS USER DECISION |
| D-G1 | Reports generated synchronously | PROPOSED |
| D-G2 | Reports annotate model version and flag boundaries | PROPOSED |

---

## Related

[[Open-Questions]] · [[Status-Vocabulary]] · [[Current-Context]] · [[Development-Log]]
