"""Pydantic models mirroring docs/api-contract.md.

If the contract changes, this module and the handlers in app/api/routes are the
only places that need to move.
"""

from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class Verdict(str, Enum):
    """The four verdicts the API can return (contract order)."""

    LIKELY_REAL = "likely_real"
    UNCERTAIN = "uncertain"
    LIKELY_FALSE = "likely_false"
    LIKELY_SCAM = "likely_scam"


#: Contract guarantee: any failure falls back to this verdict.
FALLBACK_VERDICT = Verdict.UNCERTAIN

#: Upper bound on submitted text; longer payloads are rejected with HTTP 422.
MAX_TEXT_LENGTH = 5000


class AnalyzeRequest(BaseModel):
    """Payload accepted by ``POST /analyze``.

    ``text`` is required and non-empty; ``url``, ``title`` and ``lang`` are
    optional. ``lang`` defaults to ``"ne"`` (Nepali).
    """

    model_config = ConfigDict(extra="ignore")

    text: str = Field(
        min_length=1,
        max_length=MAX_TEXT_LENGTH,
        description="Page or selected text to analyze.",
    )
    url: str | None = Field(default=None, description="Page URL, when known.")
    title: str | None = Field(default=None, description="Page title, when known.")
    lang: str = Field(
        default="ne",
        description="Content language, e.g. 'ne' for Nepali.",
    )


class SourceChecked(BaseModel):
    """A single source consulted while verifying a claim."""

    model_config = ConfigDict(extra="forbid")

    name: str = Field(description="Human-readable source name.")
    url: str = Field(description="Source URL.")
    supports: bool = Field(
        description="Whether this source supports the claim being analyzed."
    )


class AnalyzeResponse(BaseModel):
    """Payload returned by ``POST /analyze``."""

    model_config = ConfigDict(extra="forbid")

    verdict: Verdict = Field(description="Overall verdict for the claim.")
    score: int = Field(
        ge=0, le=100, description="Confidence score, 0 (lowest) to 100 (highest)."
    )
    scam_flag: bool = Field(description="True when scam indicators were detected.")
    reasons: list[str] = Field(
        default_factory=list, description="Short, human-readable reasons."
    )
    flagged_phrases: list[str] = Field(
        default_factory=list,
        description="Phrases from the input that triggered the verdict.",
    )
    sources_checked: list[SourceChecked] = Field(
        default_factory=list, description="Sources consulted during analysis."
    )
    explanation_ne: str = Field(description="2-3 sentence Nepali explanation.")
    explanation_en: str = Field(description="2-3 sentence English explanation.")


class HealthResponse(BaseModel):
    """Payload returned by ``GET /health``."""

    status: str = "ok"
    version: str
