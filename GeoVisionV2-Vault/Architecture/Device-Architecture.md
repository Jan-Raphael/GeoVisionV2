---
type: architecture
updated: 2026-08-10
canonical: documentation/PRODUCT_SPEC.md §1.B.2, CLAUDE.md
status: NOT YET IMPLEMENTED — no firmware directory exists
---

# Device Architecture (ESP32-CAM)

> **Canonical:** `documentation/PRODUCT_SPEC.md` §1.B.2 (behaviour), `CLAUDE.md` (protocol).
> **Status: NOT YET IMPLEMENTED.** There is **no firmware directory in the repository at
> all** — the device side currently has no home. See D-D9.

---

## Hardware

ESP32-CAM + GPS/geotag module + microSD, powered by battery or powerbank, deep-sleeping
between captures.

---

## Capture cycle — USER REQUIREMENT

```
WAKE (at owner-configured time)
  → CAPTURE the site
  → GEOTAG  (GPS coordinates + timestamp)
  → CHECK WiFi
  → STORE TO microSD FIRST, ALWAYS
  → UPLOAD over WebSocket if WiFi available; else queue and retry next wake
  → SLEEP
```

**Storing before uploading is non-negotiable.** A failed upload must never lose a capture. The
corollary: **delete a local file only after an acknowledged upload.**

Backlog replays **oldest-first** so the timeline stays ordered.

---

## Pairing — USER REQUIREMENT

1. Owner presses **Pair an ESP32 Device** on the project folder
2. Modal collects **capture face** and **capture schedule**
3. Platform returns a **pairing token, shown exactly once**, as text **and a QR code**
4. Token is written into the ESP32 config; pairs that camera to that project for the whole
   project timeline
5. Owner can **unpair** at any time, revoking the token immediately

**The device never sends a project ID** — the folder is resolved from the token. Only the
token *hash* is stored server-side.

**Unpairing keeps the images** (D-D6, PROPOSED). They are project history, not device
property. Re-use on another project issues a new token and a new device record.

---

## Capture face and naming — USER REQUIREMENT

| Option | Faces | Initial |
|---|---|---|
| Front | 1 | `F` |
| **Front Diagonal** (default) | 2 | `FD` |
| Back | 1 | `B` |
| Back Diagonal | 2 | `BD` |

Diagonal is the default because two visible faces give the classifier substantially more
structure than a flat elevation.

```
Device name    ESP_{PROJECT_CODE}_{FACE}        ESP_NG_00_FD
Image filename {CODE}_{YYYYMMDD}_{HHMMSS}_{NN}.jpg   NG_00_20260810_143000_01.jpg
```

⚠️ **Filename parsing splits from the RIGHT.** The project code itself contains an underscore,
so `split("_")[0]` is wrong:

```python
code, date_s, time_s, seq = Path(filename).stem.rsplit("_", 3)
```

---

## Transport — DECIDED (D-D7)

**WebSocket**, per supervisor guidance, so the camera cycles wake–capture–upload–deep-sleep
unattended.

The device leg is **genuinely bidirectional** — this is the strongest justification:

1. **Config push.** The owner sets the capture schedule from the dashboard; that change must
   reach a device asleep almost all the time. The server pushes **schedule and server clock on
   connect** — a *required* protocol feature, not an extra.
2. **Backlog bursts.** One persistent connection avoids a TLS handshake per image when
   replaying SD-buffered images — real battery saving.
3. **Liveness.** Heartbeat feeds Offline detection without polling.

⚠️ **Authenticate in the first frame, never the query string** (D-D1) — query strings are
written to access logs in plaintext.

Protocol frames are specified in `CLAUDE.md`.

---

## The device is an untrusted input

An unattended microcontroller in a field. Treat its input accordingly:

| Input | Handling |
|---|---|
| **Token** | Only proof of identity. Store the hash, never the plaintext. |
| **GPS** (D-D3) | Validate against the project location; accept within a radius, **flag** outside it rather than discarding. "No fix" is `NULL`, **never `(0,0)`** — that would place sites in the Atlantic on the public map. |
| **Timestamp** (D-D4) | An ESP32 without NTP drifts and loses its clock on battery change. Store both `captured_at` and `received_at`; order by `captured_at`; flag implausible drift; sync the clock in every upload response. |
| **Size** | Reject before buffering, not after. |
| **Duplicates** (D-D2) | Content hash + semantic key. A retry must be **idempotent** — re-upload returns the existing result, not an error. |

> **Why idempotency matters here:** the correct firmware behaviour is to retry until
> acknowledged. If retries create duplicates, correct firmware behaviour actively corrupts the
> data — and the progress averages with it.

---

## ⚠️ Open: SD-card-full policy (D-D5)

With no connectivity for a long period, the card **will** fill. Recommended (PROPOSED):
**overwrite oldest** — the oldest images are most likely already uploaded, and recent progress
is what the system exists to report. The alternative (stop capturing) preserves history but
loses the present.

**This is a data-loss tradeoff and needs the user's ruling.** See [[Open-Questions]].

---

## Multiple cameras

Several cameras per project, progress averaged across them. See [[AI-Architecture]].

---

## Firmware location — PROPOSED (D-D9)

A top-level **`firmware/`** directory in this repository. The device contract and the backend
that serves it must version together; splitting them across repositories is how the two
silently drift apart. Create the directory at M0 so firmware work is never done outside the
repo — especially since the project is currently not under version control at all.

---

## Related

[[System-Architecture]] · [[Data-Flows]] · [[AI-Architecture]] · [[Open-Questions]] ·
[[API-Structure]]
