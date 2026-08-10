"""Health endpoint and app wiring.

M0's proof that the harness runs end to end: app construction, routing,
serialization, and the error handler.
"""

from __future__ import annotations

import pytest
from httpx import AsyncClient

from app.core.exceptions import NotFoundError, PermissionDeniedError


@pytest.mark.asyncio
async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == 200

    body = response.json()
    assert body["status"] == "ok"
    assert body["app"] == "GeoVision"
    assert "version" in body


@pytest.mark.asyncio
async def test_health_needs_no_credentials(client: AsyncClient) -> None:
    """The client sends no auth header — a probe must work unauthenticated."""
    assert "authorization" not in {k.lower() for k in client.headers}
    assert (await client.get("/health")).status_code == 200


@pytest.mark.asyncio
async def test_openapi_schema_is_served(client: AsyncClient) -> None:
    response = await client.get("/openapi.json")
    assert response.status_code == 200
    assert "/health" in response.json()["paths"]


@pytest.mark.asyncio
async def test_unknown_route_is_404(client: AsyncClient) -> None:
    assert (await client.get("/api/v1/does-not-exist")).status_code == 404


class TestErrorTypes:
    """Status codes live on the exception classes, not in route bodies."""

    def test_not_found_maps_to_404(self) -> None:
        assert NotFoundError().status_code == 404
        assert NotFoundError().code == "not_found"

    def test_permission_denied_maps_to_403(self) -> None:
        assert PermissionDeniedError().status_code == 403

    def test_detail_defaults_to_docstring(self) -> None:
        assert "does not exist" in NotFoundError().detail

    def test_detail_can_be_overridden(self) -> None:
        assert NotFoundError("project 7 not found").detail == "project 7 not found"
