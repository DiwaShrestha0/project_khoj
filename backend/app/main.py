"""FastAPI application factory and ASGI entrypoint.

Run with: ``uvicorn app.main:app --reload`` from the ``backend/`` directory.
"""
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.api.router import api_router
from app.api.routes import health
from app.core.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the application, wiring in config-dependent middleware."""
    settings = settings or get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=__version__,
        debug=settings.debug,
    )

    # Explicit origins (localhost, deployed frontend) plus a regex so any
    # chrome-extension://<id> origin from the extension can call the API.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_origin_regex=settings.chrome_extension_origin_regex,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)  # /health stays unversioned
    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
