"""Tests for the B2 mock analyze endpoint (contract: docs/api-contract.md)."""
import time

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import MAX_TEXT_LENGTH, AnalyzeRequest, Verdict

client = TestClient(app)

RESPONSE_KEYS = {
    "verdict",
    "score",
    "scam_flag",
    "reasons",
    "flagged_phrases",
    "sources_checked",
    "explanation_ne",
    "explanation_en",
}

NEUTRAL_PAYLOAD = {
    "text": "काठमाडौंमा आज वर्षा भयो।",
    "url": "https://example.com/article",
    "title": "Example article",
    "lang": "ne",
}


def _assert_contract_shape(body: dict) -> None:
    assert set(body) == RESPONSE_KEYS
    assert body["verdict"] in {v.value for v in Verdict}
    assert isinstance(body["score"], int) and 0 <= body["score"] <= 100
    assert isinstance(body["scam_flag"], bool)
    assert body["reasons"] and all(isinstance(r, str) for r in body["reasons"])
    assert body["flagged_phrases"]
    assert all(isinstance(p, str) for p in body["flagged_phrases"])
    assert body["sources_checked"]
    for source in body["sources_checked"]:
        assert set(source) == {"name", "url", "supports"}
        assert isinstance(source["supports"], bool)
    assert body["explanation_ne"].strip()
    assert body["explanation_en"].strip()


# --- models ---------------------------------------------------------------


def test_verdict_enum_matches_contract() -> None:
    assert [v.value for v in Verdict] == [
        "likely_real",
        "uncertain",
        "likely_false",
        "likely_scam",
    ]


def test_request_lang_defaults_to_ne() -> None:
    request = AnalyzeRequest(text="केही पाठ")

    assert request.lang == "ne"
    assert request.url is None
    assert request.title is None


def test_request_accepts_max_length_and_rejects_over() -> None:
    assert AnalyzeRequest(text="a" * MAX_TEXT_LENGTH).text

    with pytest.raises(ValueError):
        AnalyzeRequest(text="a" * (MAX_TEXT_LENGTH + 1))


# --- verdict selection ----------------------------------------------------


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Pay now with eSewa and get your bonus", "likely_scam"),
        ("Congratulations, you won a prize!", "likely_scam"),
        ("BREAKING: bridge collapses in Chitwan", "uncertain"),
        ("This viral claim is fake", "likely_false"),
        ("Kathmandu valley saw light rain today", "likely_real"),
    ],
)
def test_verdict_selected_from_keywords(text: str, expected: str) -> None:
    response = client.post("/api/v1/analyze", json={"text": text})

    assert response.status_code == 200
    body = response.json()
    _assert_contract_shape(body)
    assert body["verdict"] == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("eSewa prize breaking fake", "likely_scam"),
        ("breaking news, claim looks fake", "uncertain"),
        ("fake screenshot circulating", "likely_false"),
    ],
)
def test_verdict_precedence(text: str, expected: str) -> None:
    response = client.post("/api/v1/analyze", json={"text": text})

    assert response.status_code == 200
    assert response.json()["verdict"] == expected


def test_only_scam_verdict_sets_scam_flag() -> None:
    for text, expected_flag in [
        ("eSewa cashback offer", True),
        ("breaking: new rule", False),
        ("fake letter", False),
        ("routine municipal notice", False),
    ]:
        body = client.post("/api/v1/analyze", json={"text": text}).json()
        assert body["scam_flag"] is expected_flag, text


def test_fallback_verdict_is_uncertain() -> None:
    from app.schemas import FALLBACK_VERDICT

    assert FALLBACK_VERDICT is Verdict.UNCERTAIN


def test_unknown_request_fields_are_ignored() -> None:
    response = client.post(
        "/api/v1/analyze", json={**NEUTRAL_PAYLOAD, "unexpected": "field"}
    )

    assert response.status_code == 200
    _assert_contract_shape(response.json())


# --- delay / fail simulation ---------------------------------------------


def test_delay_slows_the_response() -> None:
    started = time.perf_counter()
    response = client.post("/api/v1/analyze?delay=0.3", json=NEUTRAL_PAYLOAD)
    elapsed = time.perf_counter() - started

    assert response.status_code == 200
    assert elapsed >= 0.3


def test_delay_is_capped() -> None:
    response = client.post("/api/v1/analyze?delay=11", json=NEUTRAL_PAYLOAD)

    assert response.status_code == 422


def test_fail_returns_500() -> None:
    response = client.post("/api/v1/analyze?fail=1", json=NEUTRAL_PAYLOAD)

    assert response.status_code == 500
    assert "Simulated analysis failure" in response.json()["detail"]


# --- input validation -----------------------------------------------------


def test_analyze_rejects_empty_text() -> None:
    response = client.post("/api/v1/analyze", json={"text": ""})

    assert response.status_code == 422


def test_analyze_rejects_missing_text() -> None:
    response = client.post("/api/v1/analyze", json={"url": "https://example.com"})

    assert response.status_code == 422


def test_analyze_rejects_oversized_text() -> None:
    response = client.post(
        "/api/v1/analyze", json={"text": "a" * (MAX_TEXT_LENGTH + 1)}
    )

    assert response.status_code == 422


def test_analyze_accepts_text_at_max_length() -> None:
    response = client.post("/api/v1/analyze", json={"text": "a" * MAX_TEXT_LENGTH})

    assert response.status_code == 200


# --- CORS -----------------------------------------------------------------


def test_cors_allows_chrome_extension_origin() -> None:
    response = client.options(
        "/api/v1/analyze",
        headers={
            "Origin": "chrome-extension://abcdefghijklmnop",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "chrome-extension://abcdefghijklmnop"
    )


def test_cors_allows_localhost_origin() -> None:
    response = client.options(
        "/api/v1/analyze",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "POST",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
