"""Mock claim analysis endpoint (B2).

Responses follow docs/api-contract.md exactly, but the verdict is chosen by
simple keyword rules so the extension UI can be built and tested before the
real pipeline exists.

Mock-only query parameters (not part of the frozen contract):

    ?delay=<seconds>   wait before responding, to simulate slow analysis
    ?fail=1            respond with HTTP 500, to exercise the popup's error state
"""
from __future__ import annotations

import asyncio
from dataclasses import dataclass

from fastapi import APIRouter, HTTPException, Query

from app.schemas import AnalyzeRequest, AnalyzeResponse, SourceChecked, Verdict

router = APIRouter(tags=["analysis"])

#: Upper bound for ?delay, so a typo cannot park a request for hours.
MAX_DELAY_SECONDS = 10.0

#: Rules are evaluated top-down; the first match wins.
SCAM_MARKERS = ("esewa", "prize")
UNCERTAIN_MARKERS = ("breaking",)
FALSE_MARKERS = ("fake",)


@dataclass(frozen=True)
class MockProfile:
    """Everything needed to build a contract-shaped response for one verdict."""

    verdict: Verdict
    score: int  # credibility: 0 = certainly false/scam, 100 = certainly real
    scam_flag: bool
    reasons: tuple[str, ...]
    markers: tuple[str, ...]
    sources: tuple[tuple[str, str, bool], ...]  # (name, url, supports)
    explanation_ne: str
    explanation_en: str


#: ``score`` is a credibility score: 0 = certainly false or a scam, 100 =
#: certainly real. This matches the note in docs/api-contract.md; do not invert
#: it into a confidence-in-verdict value.
MOCK_PROFILES: dict[Verdict, MockProfile] = {
    Verdict.LIKELY_SCAM: MockProfile(
        verdict=Verdict.LIKELY_SCAM,
        score=5,
        scam_flag=True,
        reasons=(
            "Contains payment or prize-bait wording typical of scam campaigns.",
            "Promises a reward to push users into acting without verification.",
        ),
        markers=SCAM_MARKERS,
        sources=(
            ("Nepal Fact Check", "https://nepalfactcheck.org", False),
            ("Onlinekhabar", "https://www.onlinekhabar.com", False),
        ),
        explanation_ne=(
            "यो सन्देशमा ईसेवा वा पुरस्कारसँग सम्बन्धित प्रलोभन देखिन्छ, जुन प्रायः "
            "ठगी अभियानमा प्रयोग गरिन्छ। यस्ता सन्देशले व्यक्तिगत वा बैंक विवरण "
            "माग्न सक्छ। कृपया कुनै पनि लिंकमा क्लिक नगर्नुहोस् र आधिकारिक "
            "च्यानलबाट मात्र जानकारी जाँच्नुहोस्।"
        ),
        explanation_en=(
            "The text uses eSewa or prize-related bait that is typical of scam "
            "campaigns. Such messages often try to collect personal or banking "
            "details. Do not click any links and verify through official "
            "channels only."
        ),
    ),
    Verdict.UNCERTAIN: MockProfile(
        verdict=Verdict.UNCERTAIN,
        score=50,
        scam_flag=False,
        reasons=(
            "Breaking-news wording without a verifiable source.",
            "Available sources give incomplete or conflicting information.",
        ),
        markers=UNCERTAIN_MARKERS,
        sources=(
            ("Onlinekhabar", "https://www.onlinekhabar.com", True),
            ("Setopati", "https://www.setopati.com", False),
        ),
        explanation_ne=(
            "यो सामग्रीमा ताजा समाचारको दाबी गरिएको छ, तर पुष्टि गर्ने भरपर्दो "
            "स्रोत अझै फेला परेको छैन। प्रारम्भिक जानकारी प्रायः अपूर्ण हुन्छ। "
            "थप आधिकारिक जानकारी आएपछि पुनः जाँच्नुहोस्।"
        ),
        explanation_en=(
            "The content claims to be breaking news, but no reliable source "
            "confirms it yet. Early reports are often incomplete. Re-check once "
            "official information is available."
        ),
    ),
    Verdict.LIKELY_FALSE: MockProfile(
        verdict=Verdict.LIKELY_FALSE,
        score=12,
        scam_flag=False,
        reasons=(
            "Wording commonly accompanies fabricated or previously debunked claims.",
            "No matching coverage found in established Nepali outlets.",
        ),
        markers=FALSE_MARKERS,
        sources=(
            ("Onlinekhabar", "https://www.onlinekhabar.com", False),
            ("Kathmandu Post", "https://kathmandupost.com", False),
        ),
        explanation_ne=(
            "यो दाबी झुटो वा भ्रामक रहेको संकेत भेटिएको छ। यससँग मिल्ने कुनै "
            "भरपर्दो समाचार स्रोत फेला परेन। थप पुष्टि नभएसम्म यसलाई विश्वास "
            "नगर्नुहोस्।"
        ),
        explanation_en=(
            "The claim shows signs of being false or misleading. No reliable news "
            "coverage matching it was found. Treat it as unverified until it is "
            "confirmed elsewhere."
        ),
    ),
    Verdict.LIKELY_REAL: MockProfile(
        verdict=Verdict.LIKELY_REAL,
        score=92,
        scam_flag=False,
        reasons=(
            "Consistent with reporting from established Nepali outlets.",
            "No scam or fabrication markers detected in the text.",
        ),
        markers=(),
        sources=(
            ("Onlinekhabar", "https://www.onlinekhabar.com", True),
            ("Kathmandu Post", "https://kathmandupost.com", True),
        ),
        explanation_ne=(
            "यो दाबी स्थापित नेपाली सञ्चारमाध्यमको समाचारसँग मिल्दोजुल्दो छ। "
            "पाठमा ठगी वा मनगढन्ते संकेत भेटिएको छैन। तैपनि निर्णय गर्नुअघि "
            "मूल स्रोत जाँच्नु राम्रो हुन्छ।"
        ),
        explanation_en=(
            "The claim aligns with reporting from established Nepali outlets. No "
            "scam or fabrication markers were detected in the text. Still, "
            "checking the original source before acting is advisable."
        ),
    ),
}


def _select_profile(text: str) -> MockProfile:
    """Pick a verdict by keyword, in the documented precedence order."""
    lowered = text.lower()
    if any(marker in lowered for marker in SCAM_MARKERS):
        return MOCK_PROFILES[Verdict.LIKELY_SCAM]
    if any(marker in lowered for marker in UNCERTAIN_MARKERS):
        return MOCK_PROFILES[Verdict.UNCERTAIN]
    if any(marker in lowered for marker in FALSE_MARKERS):
        return MOCK_PROFILES[Verdict.LIKELY_FALSE]
    return MOCK_PROFILES[Verdict.LIKELY_REAL]


def _flagged_phrases(text: str, markers: tuple[str, ...]) -> list[str]:
    """Return matched markers (original casing), else the opening of the text.

    The list is never empty because the UI renders it as a bullet list.
    """
    lowered = text.lower()
    phrases = []
    for marker in markers:
        start = lowered.find(marker)
        if start != -1:
            phrases.append(text[start : start + len(marker)])
    if phrases:
        return phrases
    words = text.split()
    return [" ".join(words[:8])] if words else [text]


def _build_response(text: str) -> AnalyzeResponse:
    profile = _select_profile(text)
    return AnalyzeResponse(
        verdict=profile.verdict,
        score=profile.score,
        scam_flag=profile.scam_flag,
        reasons=list(profile.reasons),
        flagged_phrases=_flagged_phrases(text, profile.markers),
        sources_checked=[
            SourceChecked(name=name, url=url, supports=supports)
            for name, url, supports in profile.sources
        ],
        explanation_ne=profile.explanation_ne,
        explanation_en=profile.explanation_en,
    )


@router.post(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Analyze a claim or page (mock)",
)
async def analyze(
    payload: AnalyzeRequest,
    delay: float = Query(
        default=0,
        ge=0,
        le=MAX_DELAY_SECONDS,
        description="Seconds to wait before responding (UI latency testing).",
    ),
    fail: bool = Query(
        default=False,
        description="When true, respond with HTTP 500 to test error states.",
    ),
) -> AnalyzeResponse:
    """Return a keyword-based mock verdict, optionally slow or failing."""
    if delay:
        await asyncio.sleep(delay)
    if fail:
        raise HTTPException(
            status_code=500,
            detail="Simulated analysis failure (fail=1).",
        )
    return _build_response(payload.text)
