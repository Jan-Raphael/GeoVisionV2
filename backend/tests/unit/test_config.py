"""Settings behaviour.

Config is validated at startup, so these guard the failure modes that would
otherwise surface as confusing runtime errors.
"""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from app.core.config import Settings


def _settings(**overrides: object) -> Settings:
    base: dict[str, object] = {
        "database_url": "sqlite+aiosqlite:///:memory:",
        "backend_secret_key": "test-secret",
    }
    base.update(overrides)
    return Settings(**base)  # type: ignore[arg-type]


class TestDerivedValues:
    def test_cors_origins_split_and_stripped(self) -> None:
        s = _settings(backend_cors_origins="http://a.test , http://b.test,")
        assert s.cors_origins_list == ["http://a.test", "http://b.test"]

    def test_image_extensions_lowercased(self) -> None:
        s = _settings(allowed_image_extensions=".JPG, .Jpeg")
        assert s.allowed_image_extensions_set == {".jpg", ".jpeg"}

    def test_construction_stages_parsed(self) -> None:
        s = _settings()
        assert len(s.construction_stages_list) == 4
        assert s.construction_stages_list[0] == "Foundation"

    def test_max_upload_size_in_bytes(self) -> None:
        assert _settings(max_upload_size_mb=15).max_upload_size_bytes == 15 * 1024 * 1024


class TestProgressModelInvariants:
    """The 80/20 split is a USER REQUIREMENT — these encode it."""

    def test_four_stages_at_twenty_percent_reach_the_ai_cap(self) -> None:
        s = _settings()
        stages = s.construction_stages_list
        assert len(stages) * s.stage_weight_percent == s.ai_progress_cap

    def test_ai_cap_plus_approval_is_one_hundred(self) -> None:
        s = _settings()
        assert s.ai_progress_cap + s.approval_weight_percent == 100


class TestValidation:
    @pytest.mark.parametrize("bad", [-0.1, 1.1, 2.0])
    def test_rejects_out_of_range_admission_threshold(self, bad: float) -> None:
        with pytest.raises(ValidationError):
            _settings(detection_admission_threshold=bad)

    def test_rejects_empty_stage_list(self) -> None:
        with pytest.raises(ValidationError):
            _settings(construction_stages="  ,  ")

    def test_rejects_duplicate_stages(self) -> None:
        with pytest.raises(ValidationError):
            _settings(construction_stages="Foundation,Roofing,Foundation")


class TestProductionSafety:
    # 32+ chars, no placeholder marker — what a real deployment would use.
    REAL_SECRET = "8f2c1a94be7d40e6b35c07af19d8e2b6c4517a3ded9f0821"

    def test_flags_insecure_defaults(self) -> None:
        s = Settings(
            backend_secret_key="dev-only-insecure-key-change-in-production",
            database_url="sqlite+aiosqlite:///./dev.db",
            backend_cors_origins="http://localhost:5173",
        )
        assert len(s.check_production_safety()) == 3

    @pytest.mark.parametrize(
        "secret",
        [
            "dev-only-insecure-key-change-in-production",  # config.py default
            "your-secret-key-change-this-in-production",  # .env.example default
            "change-me",
            "short",  # under 32 chars
        ],
    )
    def test_flags_every_shipped_placeholder_and_short_secrets(self, secret: str) -> None:
        s = Settings(
            backend_secret_key=secret,
            database_url="postgresql+asyncpg://u:p@db:5432/geovision",
            backend_cors_origins="https://geovision.example",
        )
        assert any("secret_key" in p for p in s.check_production_safety())

    def test_clean_production_config_has_no_problems(self) -> None:
        s = Settings(
            environment="production",
            backend_secret_key=self.REAL_SECRET,
            database_url="postgresql+asyncpg://u:p@db:5432/geovision",
            backend_cors_origins="https://geovision.example",
        )
        assert s.check_production_safety() == []
