# Khoj API contract

## POST /analyze

Request
```json
{
  "text": "page or selected text",
  "url": "https://example.com/article",
  "title": "page title",
  "lang": "ne"
}
```

Response
```json
{
  "verdict": "likely_real | uncertain | likely_false | likely_scam",
  "score": 0,
  "scam_flag": false,
  "reasons": ["short reason 1", "short reason 2"],
  "flagged_phrases": ["phrase from the text"],
  "sources_checked": [{"name": "Onlinekhabar", "url": "...", "supports": true}],
  "explanation_ne": "2-3 sentence Nepali explanation",
  "explanation_en": "2-3 sentence English explanation"
}
```

Notes
- score is an integer 0-100.
- `score` is a credibility score: `0` means the content is certainly false or a
  scam, `100` means it is certainly real. It is not a confidence-in-verdict
  value.
- url, title, lang are optional in the request; text is required and non-empty.
- Fallback verdict on any failure is "uncertain".
