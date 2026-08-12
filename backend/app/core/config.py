"""Application settings.

Single source of truth for configuration. Every tunable comes from the
environment (see `.env.example`) — never a literal in code. Settings are
validated at import time so a bad value fails the process at startup rather
than a request at runtime.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

# Repository root — three levels up from backend/app/core/config.py
REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- General ----
    environment: Literal["development", "staging", "production"] = "development"
    app_name: str = "GeoVision"
    app_version: str = "2.0.0"
    log_level: str = "INFO"
    timezone: str = "Asia/Manila"

    # ---- Backend ----
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    backend_secret_key: str = "dev-only-insecure-key-change-in-production"
    backend_access_token_expire_minutes: int = 60
    backend_cors_origins: str = "http://localhost:5173,http://localhost:3000"

    # ---- Database ----
    database_url: str = "sqlite+aiosqlite:///./geovision_dev.db"

    # ---- File storage ----
    upload_dir: Path = Path("dataset/raw")
    max_upload_size_mb: int = 15
    allowed_image_extensions: str = ".jpg,.jpeg,.png"
    asset_upload_dir: Path = Path("dataset/assets")
    max_asset_size_mb: int = 50

    # ---- AI / model serving ----
    # Pipeline (D-B10): preprocess -> YOLOv8 detection -> evidence -> rubric -> stages
    device: str = "cpu"
    yolov8_weights_path: str = ""
    inference_batch_size: int = 1
    # Admits a detection as EVIDENCE. Never scales progress — see ARCHITECTURE.md 5.3.
    detection_admission_threshold: float = 0.5
    # ResNet18 has no assigned role pending D-C9. Empty by default.
    resnet18_weights_path: str = ""

    # ---- Progress model ----
    # Four INDEPENDENT stages, 20% each. Final 20% is manual approval only.
    construction_stages: str = "Foundation,Structural,Roofing,Finishing"
    stage_weight_percent: int = 20
    ai_progress_cap: int = 80
    approval_weight_percent: int = 20
    stage_rubric_path: Path = Path("ai/rubric/v1.json")
    stage_rubric_version: str = "v1"
    multi_camera_window_hours: int = 24

    # ---- Project status thresholds ----
    project_code_pattern: str = r"^[A-Z]{2,5}_[0-9]{2,3}$"
    project_offline_after_missed_captures: int = 2
    project_inactive_after_days: int = 14
    project_delayed_behind_schedule_percent: int = 10

    # ---- Devices ----
    device_token_bytes: int = 32
    device_heartbeat_seconds: int = 60

    # ---- Public surface ----
    public_feed_page_size: int = 12
    search_results_per_type: int = 20

    # ---- Reporting ----
    reports_output_dir: Path = Path("outputs/reports")
    report_timezone: str = "Asia/Manila"

    # ------------------------------------------------------------------
    # Derived values
    # ------------------------------------------------------------------

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]

    @property
    def allowed_image_extensions_set(self) -> set[str]:
        return {e.strip().lower() for e in self.allowed_image_extensions.split(",") if e.strip()}

    @property
    def construction_stages_list(self) -> list[str]:
        return [s.strip() for s in self.construction_stages.split(",") if s.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    # ------------------------------------------------------------------
    # Validation — fail at startup, never at request time
    # ------------------------------------------------------------------

    @field_validator("detection_admission_threshold")
    @classmethod
    def _threshold_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError("detection_admission_threshold must be between 0 and 1")
        return v

    @field_validator("database_url")
    @classmethod
    def _anchor_relative_sqlite_path(cls, v: str) -> str:
        """Resolve a relative SQLite path against the repo root, not the cwd.

        `sqlite+aiosqlite:///./geovision_dev.db` is relative to the working
        directory, so `uvicorn` started from backend/ and `alembic` run from the
        repo root would silently use two different database files. Anchoring the
        path makes the location deterministic.
        """
        prefix = "sqlite+aiosqlite:///"
        if not v.startswith(prefix):
            return v

        raw = v[len(prefix) :]
        if raw.startswith(":memory:") or not raw:
            return v

        path = Path(raw)
        if path.is_absolute():
            return v

        return f"{prefix}{(REPO_ROOT / path).as_posix()}"

    @field_validator("construction_stages")
    @classmethod
    def _stages_non_empty(cls, v: str) -> str:
        stages = [s.strip() for s in v.split(",") if s.strip()]
        if not stages:
            raise ValueError("construction_stages must list at least one stage")
        if len(stages) != len(set(stages)):
            raise ValueError("construction_stages contains duplicates")
        return v

    def check_production_safety(self) -> list[str]:
        """Config problems that are tolerable in dev but not in production.

        Returned rather than raised so the caller decides severity — the same
        check is useful as a startup warning locally and a hard failure in prod.
        """
        problems: list[str] = []
        # Catch every placeholder that ships in the repo, not just one — the
        # default in config.py and the one in .env.example differ, and shipping
        # either to production is the same mistake.
        secret = self.backend_secret_key.lower()
        placeholder_markers = ("dev-only", "change-this", "change-me", "your-secret")
        if any(m in secret for m in placeholder_markers) or len(secret) < 32:
            problems.append("backend_secret_key is a placeholder or too short")
        if self.database_url.startswith("sqlite"):
            problems.append("database_url points at SQLite")
        if "localhost" in self.backend_cors_origins:
            problems.append("backend_cors_origins still allows localhost")
        return problems


@lru_cache
def get_settings() -> Settings:
    """Cached accessor. One Settings instance per process."""
    return Settings()
