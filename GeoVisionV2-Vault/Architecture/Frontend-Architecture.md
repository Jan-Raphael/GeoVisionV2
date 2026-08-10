---
type: architecture
updated: 2026-08-10
canonical: CLAUDE.md, documentation/PRODUCT_SPEC.md
status: SCAFFOLDED — no code exists; cannot currently build
---

# Frontend Architecture

> **Canonical:** `CLAUDE.md` (routes, components) and `documentation/PRODUCT_SPEC.md` (flows).
> **Implementation status: SCAFFOLDED.** `dashboard/src/**` is entirely empty and the build
> configuration is missing — see [[Risks-and-Tech-Debt]].

---

## Stack — DECIDED (locked by `package.json`)

React 18 · TypeScript 5 · Vite 5 · Tailwind 3 · React Router 6 · Axios · **Recharts**

Recharts is already chosen. Do not re-litigate the charting library.

**Missing build config — M0 must create:** `vite.config.ts` (with `@/` alias),
`tsconfig.json`, `index.html`, `tailwind.config.js`, `postcss.config.js`, `src/main.tsx`,
`src/App.tsx`. Also `@typescript-eslint/*`, without which `npm run lint` cannot parse TS.

⚠️ **`package.json` is at the repository root**, but `README.md` and `CLAUDE.md` both say
`cd dashboard`. M0 must relocate it — moving the file is the smaller change.

---

## Routes

| Route | Access | Purpose |
|---|---|---|
| `/` | public | Homepage — public construction feed |
| `/search` | public | Owner / location / project search |
| `/contact` | public | Contact Us |
| `/login`, `/register` | public | Auth; register captures the account role |
| `/u/:username` | public | Profile, or "This account is private." |
| `/projects/:id` | public\* | Project folder — renders public or member view |
| `/me` | auth | **Post-auth landing** — profile, projects, Create Project |
| `/dashboard` | auth | Aggregate stats across accessible projects |
| `/projects/:id/upload` | auth | Drag-drop upload + prediction |

\* public projects only; private ones require membership.

**The post-auth landing is `/me`, not `/dashboard`** — the profile is the hub. This is a
USER REQUIREMENT ("after registering… they will be directed to their page profiles").

---

## Key structural decisions

**The public surface must work with no token attached.** The Axios interceptor adds a bearer
token when one exists; every public endpoint must function without it. An anonymous caller
must never trigger an auth error.

**The project page carries eight distinct concerns** — images, AI results, progress, timeline,
reports, cameras, collaborators, remarks. It needs a tabbed or sectioned layout **from the
start**; retrofitting navigation onto a monolithic page is expensive. Note that
`dashboard/src/components/` already contains empty `layouts/` and `navigation/` directories
anticipating exactly this.

**The stage bar renders five segments** — four 20% AI stages plus a visually distinct, locked
20% approval segment. That the final fifth is a human gate should be legible at a glance.

---

## User flows

All **NOT YET IMPLEMENTED**. Detail in `documentation/ROADMAP.md` §6.

```
VISITOR   Homepage → Search → Public project → Public profile → Register/Login
USER      Register → /me → Create Project → Project page
OWNER     Project → Images → AI results → Progress → Timeline
                  → Reports · Cameras · Collaborators · Remarks
```

---

## Hooks

`useAuth` (module-level token + `useSyncExternalStore`) · `useApi<T>` · `useWebSocket`
(dashboard live updates) · `usePublicFeed` · `useDisclosure`

---

## Empty states are first-class

Most of this project's life will be spent with no data. These are **required**, not polish
(D-C8, PROPOSED):

- **Project with no images** → "no data yet", **not 0%**. Zero percent falsely asserts nothing
  has been built. It is also the first thing a new user sees after registering.
- **No trained model** → "awaiting analysis". Uploads, GPS, timestamps, gallery, and timeline
  all still work.

---

## Related

[[System-Architecture]] · [[API-Structure]] · [[Data-Flows]] · [[Project-Overview]] ·
[[Risks-and-Tech-Debt]]
