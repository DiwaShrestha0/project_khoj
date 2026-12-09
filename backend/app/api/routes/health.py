"""Liveness endpoint, intentionally unversioned."""
from __future__ import annotations

from fastapi import APIRouter

from app import __version__
from app.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Liveness probe",
)
async def health() -> HealthResponse:
    """Return service status and version without touching external systems."""
    return HealthResponse(status="ok", version=__version__)
