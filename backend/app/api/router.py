"""Aggregates versioned API route modules."""
from __future__ import annotations

from fastapi import APIRouter

from app.api.routes import analyze

api_router = APIRouter()
api_router.include_router(analyze.router)
