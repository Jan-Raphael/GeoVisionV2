# GeoVision V2 — Product Specification

Functional spec for the GeoVision platform. This is the **what** and **why**; see
[CLAUDE.md](../CLAUDE.md) for the **how** (models, endpoints, implementation phases).

Section numbers mirror the original requirements brief so requirements stay traceable.

---

## 0. Vocabulary

| Term | Meaning |
|---|---|
| **Visitor** | Not logged in. Read-only access to public surfaces. |
| **Account holder** | Registered user. Has a profile, may own or be a member of projects. |
| **Project Owner** | The account that created a project folder. Full control. |
| **Collaborator** | An account added to someone else's project with a membership role. |
| **Project Folder** | The page/record for one construction site — the core unit of the product. |
| **Device** | A paired ESP32-CAM rig (camera + geotag module) bound to one project folder. |
| **Account role** | Descriptive job title chosen at registration (engineer, manager…). Not a permission. |
| **Membership role** | Per-project permission level. This is what authorization checks read. |

> **Critical distinction:** *account role* is profile metadata (what you do for a living).
> *Membership role* is authorization (what you may do inside a given project folder).
> Never let one be read as the other.

---

## 1.A — Visitors (not logged in)

### Accessible surfaces

Visitors may reach exactly these, and nothing else:

1. **Homepage** — the public construction feed
2. **Project Folder page** — for projects the owner marked public
3. **Profile page** — for accounts the owner marked public
4. **Search** — by owner, location, or project name
5. **Contact Us**
6. **Login / Register**

Any other route redirects to `/login`.

### Homepage — public construction feed

A grid/list of public projects. Each card shows:

- Project name (e.g. "Jollibee Branch — Naga") and its intended public use
- Construction site location (text) plus **GPS coordinates**
- **Timestamp of the most recent image**
- Latest image thumbnail
- Estimated progress %
- Project handler (owner display name) — a link to their profile **only if that profile is public**

Clicking a card opens the Project Folder page.

### Project Folder page (public view)

Shows only the fields the owner has published:

- Estimated progress and the progress calculator breakdown
- Timeline graph of progression over time
- Stage percentages (Foundation / Framing / Roofing / Finishing)
- Project handler — linked to their profile if public
- Latest image with its GPS coordinates and timestamp
- **A map link** that opens the coordinates in an external map app
- Status badge and any public remarks

Never exposed to visitors: device tokens, device list, member list, raw upload
history, reports, blueprints/reference assets, contact details.

### Search

One search box, three result types — owners, locations, project names:

- **Owner results** — display name, account role, company, project count.
  A **private** profile still appears in results (so the person is findable) but its page renders
  only *"This account is private."*
- **Location results** — public projects at or near that location
- **Project results** — public projects matching the name or code

Private projects never appear in any result set.

### Registration

Required at sign-up: **username, email, account role, password.**

Account role is a construction-domain job title — manager, project handler, engineer,
home owner, architect, foreman, surveyor, contractor, other. `other` accepts free text.

---

## 1.B — Account holders

### Post-registration landing

New accounts land on **their own profile page**, not a generic dashboard. The profile shows:

- Username and account role (set at registration, editable)
- **Company** — optional, set here
- **Projects section** — every project they own or collaborate on, each with a status
  badge: *Setup · Active · Offline · Inactive · Awaiting Approval · Completed*, plus a
  *Delayed* flag where applicable
- **Create Project** button

### Creating a project

The create form collects:

| Field | Required | Notes |
|---|---|---|
| Project name | yes | e.g. "Jollibee" |
| Location | yes | Address text + GPS coordinates (map picker) |
| **Project format / code** | yes | `LETTERINITIALS_PROJECTNUMBER` — `NG_00`, `BM_01`, `AYU_05`. Also becomes the prefix for every captured image filename. |
| Estimated / contract deadline | yes | Drives delay detection |
| Number of workers | no | Skippable, editable later |
| Visibility | yes | Public or private |

The code must be unique per owner and is **immutable after the first image is uploaded** —
changing it would orphan every already-stored filename.

### Project Folder page (owner/member view)

- Estimated progress
- Timeline graph of progression
- Deadline and days remaining
- Status
- **Stage percentages** — Foundation, Framing, Roofing, Finishing
- Images from recent weeks/months, each with GPS coordinates and timestamp
- **Remarks** — delay notices, weather advisories ("typhoon expected, reasonable delay"),
  inactivity notes
- **Upload button** — for 3D renders, blueprints, and reference material the AI follows
- **Pair a Camera button** — ESP32 device registration
- **Device section** — which cameras are connected to this folder
- **Report button** — PDF/CSV export

### Progress and the stage model

Four exterior stages, each worth **20%**:

| Stage | Weight |
|---|---|
| Foundation | 20% |
| Structural \* | 20% |
| Roofing | 20% |
| Finishing | 20% |
| **AI-derived maximum** | **80%** |
| Checking / Approval (manual) | 20% |
| **Total** | **100%** |

\* 🔓 **D-B8 — naming unconfirmed.** Earlier documents and `.env.example` say **Framing**.
The clarified pipeline says **Structural**. Not yet applied to config; confirm before
stage-completion labelling begins.

**Stages are independent and may overlap.** They are *not* a sequence with a single "current"
position. A site can legitimately read:

```
Foundation  11 / 20        Roofing      0 / 20
Structural   5 / 20        Finishing    0 / 20      →  overall 16%
```

Each stage carries its own 0–20% score, derived by aggregating **multiple pieces of detected
visual evidence**. Detecting one element does not complete a stage. A stage that cannot be
observed — wrong camera face, occlusion, unusable frame — is marked **unobserved**, not 0%:
reporting a hidden completed roof as "not started" would be worse than reporting nothing.

The AI can never push a project past 80%. When the observable stages reach the appropriate
state, the platform **notifies the Project Handler** to physically inspect the site. Only they
can then mark the project finished, which awards the final 20% and sets status to *Completed*.

This is deliberate: the camera sees one or two faces of a building and cannot judge interior
work, safety sign-off, or handover. The last 20% is a human gate.

> The **UI shows four independent bars**, not a single stage badge. Where one label is
> unavoidable, it is *derived* from the highest-scoring advanced stage and must be presented
> as derived.

---

## 1.B.2 — Camera pairing

### Pairing flow

1. Owner opens the project folder and presses **Pair an ESP32 Device**
2. A registration modal collects the camera's **capture face** and **capture schedule**
3. The platform returns a **pairing token, shown exactly once**, rendered as both text and
   a **QR code** for firmware provisioning
4. The token is written into the ESP32 config and pairs that camera to that project folder
   for the whole project timeline
5. The owner can **unpair** at any time, which revokes the token immediately

### Capture face

| Option | Faces captured | Initial |
|---|---|---|
| Front | 1 | `F` |
| **Front Diagonal** (default, recommended) | 2 | `FD` |
| Back | 1 | `B` |
| Back Diagonal | 2 | `BD` |

Diagonal placement is the default because two visible faces give the classifier
substantially more structure to read than a flat elevation.

### Camera naming

Cameras are auto-named — never user-typed:

```
ESP_{PROJECT_CODE}_{FACE_INITIAL}
ESP_NG_00_FD
```

### Device capture cycle

The ESP32 runs on battery/powerbank and deep-sleeps between captures:

1. **Wake** at the owner-configured time
2. **Capture** the construction site
3. **Geotag** via the GPS module — timestamp + coordinates
4. **Check WiFi**
5. **Store to microSD first, always** — the local write happens before any upload attempt
6. **Upload over WebSocket if WiFi is available**; otherwise keep the file queued on SD and
   retry at the next wake, uploading the backlog oldest-first
7. **Sleep**

Storing before uploading is non-negotiable — a failed upload must never lose a capture.

### Upload and naming

The device identifies its project folder by the token it was paired with; it does not
send a project ID. Uploaded images are named from the owning folder's code:

```
{PROJECT_CODE}_{YYYYMMDD}_{HHMMSS}_{NN}.jpg
NG_00_20260810_143000_01.jpg
```

`NN` is the photo number within that capture cycle. Once received, the image runs the full
AI pipeline and then updates the latest upload, progress estimate, stage percentages, and
timeline graph.

Uploads are **automatic**. Nobody refreshes anything to make an image appear — this is the
entire reason the transport is a WebSocket rather than polled HTTP.

### Multiple cameras per project

A project may pair several cameras. Project progress is the **weighted average of each
camera's latest progress**:

```
(FrontProgress_cam1 + BackProgress_cam2) / 2
```

Cameras that did not report inside the current aggregation window are excluded rather than
counted as zero — a dead battery on one camera must not drag the project's progress down.

### Device section

Lists every camera on the folder: name, face, status (online / offline / unpaired), last
seen, capture schedule, image count, and its individual progress contribution.

---

## 1.B.3 — Shared surfaces

Account holders keep full access to the homepage feed and search engine, exactly as
visitors have — plus their own private projects surfaced within those views.

---

## 1.B.4 — Reports

A **Report** button on the project folder opens a modal offering **PDF or CSV** export of
the full progression data for that project: image history, stage transitions, progress over
time, remarks, device activity, and deadline variance. Available to the owner and to
members with manager-level rights.

---

## 1.B.5 — Profile visibility

Each account holder sets their profile **public** or **private**:

- **Public** — visitors can open the profile and see the account's public projects
- **Private** — the profile still appears in search results, but opening it shows only
  *"This account is private."*

Profile visibility and project visibility are independent. A public project owned by a
private account still appears in the public feed; its handler name simply is not a link.

---

## 1.B.6 — Collaboration

When two or more people run the same site, one creates the project folder and adds the
others as members by username. Each member gets a **membership role** describing the
working relationship and setting their permissions:

| Membership role | View | Upload | Manage devices | Edit settings | Add members | Approve final 20% |
|---|---|---|---|---|---|---|
| Owner | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Manager | ✅ | ✅ | ✅ | ✅ | — | — |
| Editor | ✅ | ✅ | — | — | — | — |
| Engineer | ✅ | ✅ | — | — | — | — |
| Employee | ✅ | — | — | — | — | — |
| Viewer | ✅ | — | — | — | — | — |

Rules:

- **Exactly one owner** per project. Ownership is transferable, never shared.
- Only the owner may add or remove members, or perform the final approval.
- Membership grants view access to a **private** project — this is the only way a private
  project is visible to anyone but its owner.
- A project appears in every member's profile projects section, labelled with their role.

---

## Status lifecycle

| Status | Meaning |
|---|---|
| **Setup** | Created; no camera paired or no images yet |
| **Active** | Cameras reporting on schedule, progress advancing |
| **Offline** | No paired camera has reported for N expected capture cycles — a *device* problem |
| **Inactive** | Images still arriving, but progress has not advanced for X days — a *site* problem |
| **Awaiting Approval** | AI progress reached 80%; owner inspection required |
| **Completed** | Owner approved; 100% |

**Delayed** is tracked separately as a flag, not a status, because it can coexist with any
of the above — a project can be simultaneously offline *and* behind schedule, and the
badge should say so ("Offline · Delayed"). It is raised when projected completion runs past
the deadline, or when elapsed schedule outpaces actual progress beyond a threshold.

Distinguishing *offline* from *inactive* matters operationally: one sends a technician to
the camera, the other sends a manager to the site.

---

## Non-goals for v2

- No payment, procurement, or materials tracking
- No interior progress classification — the camera sees exteriors only
- No mobile app; the dashboard is responsive web
- No live video; still captures on a schedule only
