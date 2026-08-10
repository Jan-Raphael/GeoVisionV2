"""FastAPI application entry point.

M0 scope: a runnable app with configuration, a database engine, error handling,
and a health endpoint. No product features — those begin at M1.
"""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.config import Settings, get_settings
from app.core.exceptions import GeoVisionError
from app.db.session import build_session_factory, create_engine_from_settings, dispose_engine

logger = logging.getLogger("geovision")

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings: Settings = get_settings()
    logging.basicConfig(level=settings.log_level.upper())

    if settings.is_production:
        problems = settings.check_production_safety()
        if problems:
            raise RuntimeError(
                "Unsafe configuration for production: " + "; ".join(problems)
            )
    else:
        for problem in settings.check_production_safety():
            logger.warning("config: %s", problem)

    app.state.settings = settings
    app.state.db_engine = create_engine_from_settings(settings)
    app.state.db_session_factory = build_session_factory(app.state.db_engine)

    # The AI predictor is deliberately absent at M0. `None` is a supported
    # state, not an error (D-C8): the system must run fully with inference
    # disabled, otherwise no frontend work could proceed before the model is
    # trained. M4 wires this up.
    app.state.predictor = None

    logger.info(
        "%s %s starting (env=%s, db=%s)",
        settings.app_name,
        settings.app_version,
        settings.environment,
        settings.database_url.split("://", 1)[0],
    )

    try:
        yield
    finally:
        await dispose_engine(app.state.db_engine)
        logger.info("shutdown complete")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Construction site monitoring platform",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(GeoVisionError)
    async def handle_geovision_error(_: Request, exc: GeoVisionError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content={"error": {"code": exc.code, "detail": exc.detail}},
        )

    @app.get("/health", tags=["infrastructure"])
    async def health() -> dict[str, str]:
        """Liveness probe. Deliberately does not touch the database — it answers
        'is the process up', which is what a container orchestrator needs."""
        return {
            "status": "ok",
            "app": settings.app_name,
            "version": settings.app_version,
            "environment": settings.environment,
        }

    app.include_router(api_router, prefix=API_PREFIX)
    return app


app = create_app()
