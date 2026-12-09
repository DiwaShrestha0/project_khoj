"""Contract-level tests for /health and /analyze (docs/api-contract.md).

Complements tests/test_analyze.py (which covers the mock's delay/fail hooks,
keyword precedence and CORS) with explicit, one-test-per-verdict coverage and
strict schema validation against the Pydantic models.
"""
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import MAX_TEXT_LENGTH, AnalyzeResponse, HealthResponse, Verdict

client = TestClient(app)

CONTRACT_KEYS = {
    "verdict",
    "score",
    "scam_flag",
    "reasons",
    "flagged_phrases",
    "sources_checked",
    "explanation_ne",
    "explanation_en",
}


def _post_analyze(text: str, **extra: str) -> AnalyzeResponse:
    """POST to /analyze, assert 200, and validate the body against the model."""
    response = client.post("/api/v1/analyze", json={"text": text, **extra})

    assert response.status_code == 200, response.text
    body = response.json()
    assert set(body) == CONTRACT_KEYS
    return AnalyzeResponse.model_validate(body)


def _assert_fully_populated(result: AnalyzeResponse) -> None:
    assert result.reasons
    assert result.flagged_phrases
    assert result.sources_checked
    assert result.explanation_ne.strip()
    assert result.explanation_en.strip()
    assert 0 <= result.score <= 100


# --- /health --------------------------------------------------------------


def test_health_returns_valid_schema() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    health = HealthResponse.model_validate(response.json())
    assert health.status == "ok"
    assert health.version


# --- /analyze: one test per verdict --------------------------------------


def test_analyze_likely_scam() -> None:
    result = _post_analyze("Pay with eSewa and claim your prize", lang="ne")

    assert result.verdict is Verdict.LIKELY_SCAM
    assert result.scam_flag is True
    assert result.score < 50  # low credibility
    assert {"esewa", "prize"} <= {p.lower() for p in result.flagged_phrases}
    _assert_fully_populated(result)


def test_analyze_uncertain() -> None:
    result = _post_analyze("BREAKING: bridge collapses in Chitwan", lang="ne")

    assert result.verdict is Verdict.UNCERTAIN
    assert result.scam_flag is False
    assert result.score == 50  # neither credible nor discredited
    assert "breaking" in {p.lower() for p in result.flagged_phrases}
    _assert_fully_populated(result)


def test_analyze_likely_false() -> None:
    result = _post_analyze("This viral claim is fake", lang="ne")

    assert result.verdict is Verdict.LIKELY_FALSE
    assert result.scam_flag is False
    assert result.score < 50
    assert "fake" in {p.lower() for p in result.flagged_phrases}
    _assert_fully_populated(result)


def test_analyze_likely_real() -> None:
    result = _post_analyze("Kathmandu valley saw light rain today", lang="ne")

    assert result.verdict is Verdict.LIKELY_REAL
    assert result.scam_flag is False
    assert result.score > 50  # high credibility
    _assert_fully_populated(result)


# --- /analyze: input bounds ----------------------------------------------


def test_analyze_rejects_empty_text() -> None:
    response = client.post("/api/v1/analyze", json={"text": ""})

    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "text"]


def test_analyze_rejects_too_long_text() -> None:
    response = client.post(
        "/api/v1/analyze", json={"text": "a" * (MAX_TEXT_LENGTH + 1)}
    )

    assert response.status_code == 422
    detail = response.json()["detail"][0]
    assert detail["loc"] == ["body", "text"]
    assert detail["type"] == "string_too_long"
    assert MAX_TEXT_LENGTH == 5000


# --- /analyze: schema validity across verdicts ---------------------------


@pytest.mark.parametrize(
    "text",
    [
        "Pay with eSewa and claim your prize",
        "BREAKING: bridge collapses in Chitwan",
        "This viral claim is fake",
        "Kathmandu valley saw light rain today",
    ],
)
def test_analyze_response_validates_against_schema(text: str) -> None:
    response = client.post("/api/v1/analyze", json={"text": text, "lang": "ne"})

    assert response.status_code == 200
    body = response.json()
    assert set(body) == CONTRACT_KEYS

    result = AnalyzeResponse.model_validate(body)
    assert isinstance(result.verdict, Verdict)
    assert isinstance(result.score, int) and 0 <= result.score <= 100
    assert isinstance(result.scam_flag, bool)
    for source in result.sources_checked:
        assert source.name
        assert source.url
        assert isinstance(source.supports, bool)
