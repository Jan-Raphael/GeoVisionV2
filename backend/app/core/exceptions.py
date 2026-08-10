"""Typed application errors and their HTTP mapping.

Routes raise these; a single handler in `main.py` turns them into responses.
This keeps status codes out of route bodies and guarantees a consistent error
shape across the API.
"""

from __future__ import annotations

from fastapi import status


class GeoVisionError(Exception):
    """Base for all application errors."""

    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    code: str = "internal_error"

    def __init__(self, detail: str | None = None) -> None:
        self.detail = detail or self.__class__.__doc__ or "An error occurred"
        super().__init__(self.detail)


class AuthenticationError(GeoVisionError):
    """Authentication failed or credentials were missing."""

    status_code = status.HTTP_401_UNAUTHORIZED
    code = "authentication_failed"


class PermissionDeniedError(GeoVisionError):
    """The caller is not permitted to perform this action."""

    status_code = status.HTTP_403_FORBIDDEN
    code = "permission_denied"


class NotFoundError(GeoVisionError):
    """The requested resource does not exist, or is not visible to the caller."""

    status_code = status.HTTP_404_NOT_FOUND
    code = "not_found"


class InvalidUploadError(GeoVisionError):
    """The uploaded file failed validation."""

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    code = "invalid_upload"


class DevicePairingError(GeoVisionError):
    """Device pairing or token validation failed."""

    status_code = status.HTTP_401_UNAUTHORIZED
    code = "device_pairing_failed"


class ConflictError(GeoVisionError):
    """The request conflicts with existing state."""

    status_code = status.HTTP_409_CONFLICT
    code = "conflict"
