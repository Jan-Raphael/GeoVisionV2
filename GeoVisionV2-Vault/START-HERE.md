---
type: index
updated: 2026-08-10
---

# START HERE — GeoVisionV2 Knowledge Vault

Persistent context layer for AI-assisted development of **GeoVisionV2**.

> ## Claude Code: your standing instructions
>
> 1. **Read [[Current-Context]] first, every session.** It is the fastest complete picture of
>    project state.
> 2. **`documentation/` is authoritative, not this vault.** The vault navigates and
>    summarises; the canonical docs decide. On any conflict the canonical doc wins — fix the
>    vault, do not "correct" the doc to match.
> 3. **Update this vault whenever you change anything.** Code, docs, decisions, or state.
>    An out-of-date vault is worse than no vault, because it is trusted. See
>    [[#Vault maintenance]] below.
> 4. **Never promote a PROPOSED decision to DECIDED.** Only the user does that. See
>    [[Status-Vocabulary]].
> 5. **Inspect real files before changing them.** Never work from vault summaries alone.

---

## The map

### Start of session
| Note | Responsible for |
|---|---|
| [[Current-Context]] | **Read first.** State, active milestone, constraints, open decisions, what to inspect |
| [[Status-Vocabulary]] | The 9 status labels and the rules for using them |

### Project
| Note | Responsible for |
|---|---|
| [[Project-Overview]] | What GeoVisionV2 is, who it serves, thesis framing, scope boundaries |
| [[Repository-State]] | Verified file-by-file inventory; what exists vs. what is only claimed |
| [[Roadmap]] | Milestones M0–M9, ordering rationale, current position |
| [[Development-Log]] | Change history — what happened in each session and why |

### Architecture
| Note | Responsible for |
|---|---|
| [[System-Architecture]] | The five components and the boundary rules between them |
| [[Backend-Architecture]] | FastAPI layering; where each kind of logic belongs |
| [[Frontend-Architecture]] | React structure, routes, user flows |
| [[AI-Architecture]] | Three-tier perception/policy design; the progress formula problem |
| [[Dataset-and-Model-Strategy]] | Annotation status, dataset versioning, model registry, retraining |
| [[Database-Architecture]] | The 7 required tables — and what is deliberately *not* a table |
| [[API-Structure]] | Endpoint groups, public vs. authenticated surface |
| [[Device-Architecture]] | ESP32 lifecycle, pairing, WebSocket protocol, offline behaviour |
| [[Data-Flows]] | The five workflows that cross component boundaries |

### Decisions
| Note | Responsible for |
|---|---|
| [[Decision-Index]] | All 36 decisions with labels and status, grouped |
| [[Open-Questions]] | The 7 unresolved items, with what each blocks |

### Practice
| Note | Responsible for |
|---|---|
| [[Development-Rules]] | Guardrails that apply to all implementation work |
| [[Testing-Strategy]] | What to test, at which layer, per milestone |
| [[Risks-and-Tech-Debt]] | Known defects, risks, and debt carried from the scaffold |

---

## Canonical documentation

**These files decide. The vault summarises them.**

| File | Authoritative for |
|---|---|
| `documentation/PRODUCT_SPEC.md` | Product behaviour — user-facing |
| `documentation/ARCHITECTURE.md` | Technical design |
| `documentation/DECISIONS.md` | All decisions, status, rationale |
| `documentation/ROADMAP.md` | State, gap analysis, milestones |
| `documentation/ANNOTATION_SPEC.md` | Dataset contract — element classes, geometry, labelling rules *(PROPOSED)* |
| `CLAUDE.md` | Implementation guide — signatures, schema shapes |
| `README.md` | Quick start |

---

## What this vault deliberately does NOT contain

Duplication is the main way a knowledge base rots. These live **only** in `documentation/`:

- The full 36-entry decision write-ups (problem / options / recommendation / consequences).
  The vault indexes them and links; it does not restate them.
- The complete requirements gap-analysis matrix (7 tables) — `ROADMAP.md` §3.
- Full API endpoint signatures and Pydantic schema shapes — `CLAUDE.md`.
- The complete permission matrix — `PRODUCT_SPEC.md` §1.B.6.
- Detailed per-milestone task breakdowns — `ROADMAP.md` §4–5.
- The product specification narrative — `PRODUCT_SPEC.md`.

If you find yourself copying more than a few lines out of `documentation/` into a note,
link instead.

---

## Vault maintenance

**Update the vault as part of the work, not afterwards.** A change is not finished until the
vault reflects it.

| When you… | Update |
|---|---|
| Write or change code | [[Repository-State]], [[Current-Context]], [[Development-Log]] |
| Complete a milestone | [[Roadmap]], [[Current-Context]], [[Development-Log]] |
| Get a decision ruled by the user | `documentation/DECISIONS.md` **first**, then [[Decision-Index]], [[Open-Questions]], [[Current-Context]] |
| Change the design | `documentation/ARCHITECTURE.md` **first**, then the relevant Architecture note |
| Find a defect or risk | [[Risks-and-Tech-Debt]] |
| Discover a contradiction | [[Open-Questions]] — **record it, never silently resolve it** |
| End a working session | [[Development-Log]], and re-check [[Current-Context]] is still accurate |

Two rules that matter more than the rest:

- **Canonical first, vault second.** Never let the vault become the only record of a decision.
- **Record contradictions, do not resolve them.** If the docs disagree with each other or with
  reality, log it in [[Open-Questions]] and raise it with the user.
