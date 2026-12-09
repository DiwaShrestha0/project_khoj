# data-and-eval/ (Member 3: Data, QA and Product)

| File | Task | What it is | Who uses it |
|---|---|---|---|
| [`../docs/rubric.md`](../docs/rubric.md) | T1 | Definitions of the four verdicts, score bands, special cases (satire, opinion, news about scams), neutrality rules, explanation style | Everyone; Member 2 for the prompt and output checks |
| [`scam_patterns.md`](scam_patterns.md) | T2 | Scam and misinformation patterns in Nepali, Romanized Nepali and English, each with a real Nepal source. Part C is a prompt-ready block | Member 2 (B4 prompt) |
| [`trusted_sources.json`](trusted_sources.json) | T3 | 34 outlets, fact-checkers, government bodies and service providers with domains, tiers and verified RSS feeds | Member 2 (B5 cross-check) |
| [`test_set.csv`](test_set.csv) | T4 | 62 labelled examples (59 ready + 3 quiz placeholders) | T5 evaluation, A3 integration days |
| [`tools/validate_data.py`](tools/validate_data.py) | — | Checks the CSV and JSON against the rubric; `--check-urls` tests every link | Run before every PR that touches these files |

Planned later: `eval/run_eval.py` (T5), `results/` (T5/T6), `user-testing/` (T7).

## Run the validator

```powershell
# from the repo root; Python 3.10+, no packages needed
python data-and-eval/tools/validate_data.py
python data-and-eval/tools/validate_data.py --check-urls   # needs internet, ~30 s
```

## test_set.csv columns

| Column | Meaning |
|---|---|
| `id` | `REAL-`, `OPN-`, `SAT-`, `FALSE-`, `UNC-`, `SCAM-`, `QUIZ-` + number. Never reuse an id. |
| `status` | `ready` = used in evaluation; `todo` = placeholder, skipped. |
| `category` | `real_news`, `real_claim`, `scam_report` (news *about* a scam), `promotion`, `opinion`, `satire`, `false_claim`, `health_misinfo`, `rumour`, `scam`, `quiz`. |
| `language_form` | `ne` (Devanagari), `en`, `romanized` (Nepali in Latin letters), `mixed`. |
| `lang` | Value to send in the API request `lang` field (`ne` or `en`). |
| `text`, `title`, `url` | Exactly what the extension would send to `POST /analyze`. `url`/`title` are empty for social-media-style posts. |
| `expected_verdict` | The single best label under the rubric. |
| `expected_scam_flag` | `true` only when `expected_verdict` is `likely_scam` (rubric invariant 1). |
| `acceptable_verdicts` | `|`-separated labels that are also defensible. Report **strict accuracy** (exact match) and **lenient accuracy** (in this set) separately. |
| `difficulty` | `easy` / `medium` / `hard`, the labeler's judgment. Hard rows are the ones to discuss in error analysis. |
| `provenance` | Where the row came from (see below). |
| `evidence_url` | The page that justifies the label (outlet report, fact-check, or official warning). |
| `label_rationale` | One or two sentences on why this label, citing the rubric. |

### Provenance: what is real and what is constructed

Honesty matters here, because the examiners will ask.

| Provenance | Count | Meaning |
|---|---|---|
| `real_news_excerpt` | 18 | Verbatim excerpt from a trusted outlet's RSS feed or article description, collected 2026-12-09. |
| `real_claim_from_factcheck` | 19 | A real claim that circulated on social media, written as it was shared according to the fact-check article (Nepal Factcheck, NepalCheck). The exact original post wording is not always published, so the text is a close reconstruction of the claim, not a screenshot. |
| `real_event_romanized_by_labeler` | 2 | A real event (linked) rewritten by the labeler in Romanized/mixed Nepali to test those language forms. |
| `constructed_from_documented_pattern` | 20 | Written by the labeler to match a scam or rumour pattern that is documented in a real police/NRB warning (linked in `evidence_url`). **All phone numbers (98XXXXXXXX) and links in these rows are fictional. Do not visit them.** |
| `quiz_from_opening_slides` | 3 | Placeholders; see below. |

### Current balance (ready rows)

- Verdicts: likely_real 21, likely_false 19, likely_scam 13, uncertain 6
- Language: Nepali 29, English 19, Romanized 8, mixed 3
- Political false claims cover several sides (UML, NCP, Nepali Congress, RSP, the government). This is not yet a matched-pair bias test; that is T6.

Known gaps to fill as the project goes on: more real `uncertain` examples (real
unverified viral posts), more Romanized real posts collected from Facebook, and
the three quiz items.

## How the evaluation (T5) should score

- **Verdict accuracy**: strict and lenient (see `acceptable_verdicts`).
- **Scam recall**: of rows with `expected_scam_flag=true`, the share where the API returns `scam_flag=true`.
- **False-alarm rate**: of rows with `expected_verdict` in {likely_real, uncertain}, the share labelled `likely_false` or `likely_scam`. This matters most, because a wrong "false" on real news causes real harm.
- **Scam false alarms on hard negatives**: REAL-14, REAL-15, REAL-17 must not get `scam_flag=true`.
- Break results down by `language_form` and `difficulty`.

## Adding rows

1. Add the row (Google Sheets or VS Code; if you use Excel, import as UTF-8 and save as **CSV UTF-8**, then check that Nepali text still displays correctly).
2. Every non-constructed row needs a working `evidence_url`.
3. Label using `docs/rubric.md`; if the rubric does not cover the case, update the rubric first and announce it.
4. Run `validate_data.py --check-urls`; it must print `OK`.
