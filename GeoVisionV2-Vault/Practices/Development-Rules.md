---
type: guardrails
updated: 2026-08-10
---

# Development Rules

Guardrails for all implementation work on GeoVisionV2.

---

## Before touching anything

1. **Inspect before modifying.** Never assume a file's contents from its name. This repository
   specifically contains claims that are false of the code — see [[Risks-and-Tech-Debt]].
2. **Check [[Open-Questions]].** If the work depends on an unresolved decision, stop and raise
   it. Do not pick a default and proceed.
3. **Check [[Roadmap]].** Is this milestone's turn? Does the work already have a scope and a
   Definition of Done?
4. **Read the canonical doc for the area** — `documentation/ARCHITECTURE.md` for design,
   `CLAUDE.md` for signatures, `PRODUCT_SPEC.md` for behaviour.

---

## Project-specific rules

**V1 does not apply.** GeoVisionV2 is a restart. Do not carry over files, models, schemas,
APIs, or assumptions from any previous version.

**Do not recreate existing functionality.** Search before writing. Reuse before adding.

**One responsibility, one home.** Never create a second system for something that already has
one:

| Concern | The only home |
|---|---|
| Permissions | `core/permissions.py` |
| Progress math | `services/progress_service.py` |
| Status derivation | `services/status_service.py` |
| Visibility filtering | repositories |
| Settings | `core/config.py` |

**No new dependencies without justification.** The stack is already chosen
([[Repository-State]]). Recharts is the chart library — do not re-litigate it.

**Keep boundaries clear.** Backend, frontend, AI, database, and hardware are separate. The AI
runtime never touches the database. The dashboard never touches storage. The device never
names its own project. See [[System-Architecture]].

**Prefer simple over clever.** This is a thesis prototype that must be *explicable*. A design
you cannot defend in two sentences is the wrong design here, even if it is technically
superior.

---

## Status discipline

Labels are defined in [[Status-Vocabulary]]. Two rules break most often:

> **Never mark something complete unless it is implemented *and* tested.**
> Finished-but-untested is PARTIALLY IMPLEMENTED. A folder is not a feature; a dependency is
> not a feature; a config key is not a feature.

> **Never promote a PROPOSED decision to DECIDED.** Only the user does that. Implementing
> against a proposal does not ratify it — it stays reversible. If a proposal turns out to be
> load-bearing and unruled, raise it rather than quietly hardening it.

The reverse also holds: never soften a **USER REQUIREMENT** into a proposal because it seems
awkward. Raise the concern, record it, implement what was asked.

---

## Correctness rules that are easy to get wrong

These have already caused, or would cause, real defects:

1. **Parse project codes from the RIGHT.** `NG_00_20260810_143000_01.jpg` — the code contains
   an underscore. Use `stem.rsplit("_", 3)`, never `split("_")[0]`.
2. **Store class names, not indices**, in predictions. Retraining reorders class lists.
3. **Every prediction records its `model_id`.** Non-negotiable for reproducibility.
4. **Commit the image before running inference.** A model crash must not lose an image the
   device may already have deleted.
5. **Never return an ORM object from a route.** They carry `token_hash` and
   `hashed_password`.
6. **`account_role` never drives authorization.** Only `ProjectMember.role` does.
7. **Client filenames never become storage paths.** Path traversal.
8. **Uploads must be idempotent.** Correct firmware retries; if retries duplicate, correct
   firmware corrupts your data.
9. **Timestamps are timezone-aware in UTC**, displayed in `Asia/Manila`.
10. **The AI can never exceed 80%.** The last 20% is a human gate.

---

## Documentation rules

**Canonical first, vault second.** Update `documentation/` before the vault. Never let the
vault become the only record of a decision.

**Do not duplicate.** If information has a canonical home, link to it. See
[[START-HERE]] for what the vault deliberately does not contain.

**Record contradictions; never silently resolve them.** If documents disagree with each other
or with reality, log it in [[Open-Questions]] and raise it.

**Update the vault as part of the work, not afterwards.** A change is not finished until the
vault reflects it. Append to [[Development-Log]] every session — the repository has no git
history to fall back on.

---

## Testing

Never mark work done without tests. See [[Testing-Strategy]].

---

## Related

[[START-HERE]] · [[Current-Context]] · [[Status-Vocabulary]] · [[Testing-Strategy]] ·
[[Risks-and-Tech-Debt]]
