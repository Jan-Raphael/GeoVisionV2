"""Aggregating API router.

Route modules are registered here as each milestone lands. Empty by design at
M0 — the only endpoint is `/health`, mounted directly in `main.py` because it
is infrastructure rather than API surface.

Planned (see documentation/ROADMAP.md):
    M1  auth, users
    M2  projects
    M3  upload, images
    M4  predict, history
    M5  devices, ws_device
    M6  public, search, contact
    M7  members, remarks
    M8  reports, assets
"""

from __future__ import annotations

from fastapi import APIRouter

api_router = APIRouter()
