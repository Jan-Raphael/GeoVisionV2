"""Baseline — empty schema

Establishes the migration chain so later revisions have a parent. No tables
exist at M0; the first entities (User, ProjectMember) arrive in M1.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-08-10

"""
from __future__ import annotations

from collections.abc import Sequence

revision: str = "0001_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
