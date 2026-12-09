# Khoj Credibility Rubric (T1)

Owner: Member 3 (Data, QA and Product) · Version 1.0 · 2026-12-09
Used by: the backend prompt (B4), the test-set labels (T4), and the evaluation (T5).
Any change to this file must be announced to all three members (it lives in `docs/`).

Khoj is an assistant for judgment, not a final authority. The rubric exists so
that a human labeler, the AI prompt, and the evaluation all mean the same thing
by each verdict.

---

## 1. The four verdicts

| Verdict | Meaning | Score band | `scam_flag` |
|---|---|---|---|
| `likely_real` | The central claim is confirmed by at least one trusted source (see `data-and-eval/trusted_sources.json`), or the content *is* a trusted source reporting normally, and no red flags are present. | 70–100 | `false` |
| `uncertain` | Not enough evidence either way. **This is the default.** Use it for unverified breaking news, single-source rumours, opinion without checkable facts, labelled satire, and anything where the AI or the cross-check failed. | 40–69 | `false` |
| `likely_false` | The central claim is contradicted by a trusted source or a published fact-check, **or** it is real media/text presented out of context (old event shown as new, other country shown as Nepal, AI-generated scene shown as real). Includes "misleading". | 0–39 | `false` |
| `likely_scam` | The main purpose of the content is to get money, an OTP/PIN, personal data, an app install, or a click from the reader under a false pretext. | 0–20 | `true` |

`score` is **credibility**, not confidence (matches `docs/api-contract.md`):
0 = certainly false or a scam, 100 = certainly real. A post the model is very
sure is a scam gets a *low* score (e.g. 3), not a high one.

### Invariants (the backend should enforce these after parsing the AI output)
1. `scam_flag == true` **if and only if** `verdict == "likely_scam"`.
2. `score` must fall inside the band of its verdict. If the AI returns a score
   outside the band, clamp it to the nearest edge of the band.
3. `likely_false` requires at least one entry in `reasons` that names *what* is
   contradicted and *by whom*. If the model cannot name a contradicting source
   or a concrete manipulation sign, downgrade to `uncertain`.
4. On any failure (timeout, invalid JSON, empty text) return `uncertain`, score 50.

---

## 2. Decision order

Apply top to bottom; the first rule that fits wins.

1. **Scam test.** Does the text ask the reader to pay a fee, share an OTP/PIN/password,
   send money to "claim" something, install an `.apk`/unknown app, or click a link
   to "verify/receive" a reward, and the offer cannot be confirmed on the
   organisation's official site? → `likely_scam`.
2. **Contradiction test.** Does a trusted source or fact-checker say the central
   claim is false, or is the media/event clearly from another time or place? → `likely_false`.
3. **Confirmation test.** Do one or more trusted sources report the same central
   claim (same who, what, where, roughly when)? → `likely_real`.
4. **Otherwise** → `uncertain`.

"Central claim" means the one thing the post wants you to believe or share.
Ignore small details (a slightly wrong number, a misspelled name) when deciding
the verdict, but mention them in `reasons`.

---

## 3. Special cases

| Case | Verdict | Why |
|---|---|---|
| **No corroboration found** for a local or very recent story | `uncertain` | Absence of coverage is not evidence of falsehood. Many true local stories never reach national outlets. (Risk table, Work Plan §8.) |
| **Breaking news**, first hours, only one outlet | `uncertain` (or `likely_real` if that one outlet is tier 1/2 and reports it as its own reporting) | Early reports change. Say "check again later". |
| **News article *about* a scam** (e.g. "Police warn of eSewa OTP fraud") | `likely_real` | The article is real; it is not itself a scam. `scam_flag` stays `false`. |
| **Legitimate brand promotion** with a prize (e.g. buy product, win car) from a known company, no fee or OTP requested | `likely_real` (or `uncertain` if the company cannot be identified) | Prizes alone are not scams. The scam signal is *paying to receive* or *giving credentials*. |
| **Satire, clearly labelled or from a known satire page** | `uncertain` | It is not factual reporting, but it is not trying to deceive. Reason must say "this appears to be satire". |
| **Satire stripped of its label** and circulating as real | `likely_false` | It now misleads. |
| **Opinion / editorial** by a named author in a trusted outlet, with accurate facts | `likely_real` | Reason must say "this is opinion; the facts it cites are accurate, the views are the author's". Do **not** judge whether the opinion is correct. |
| **Opinion presented as news**, unsourced claims, no author | `uncertain` | Flag the unsourced claims in `flagged_phrases`. |
| **A politician's statement accurately reported** by a trusted outlet, even if the statement itself is false | `likely_real` for the *report*; mention in `reasons` if a fact-check disputes the statement | We judge the content in front of the user: the outlet really did report that the person said it. |
| **True event + fake/AI image** (text is accurate, attached picture is not) | Judge the text only in Deliverable 1 (images are out of scope). Add a reason: "images not checked". | |
| **Recycled old event** presented as new ("today's flood", "yesterday's earthquake") | `likely_false` | Out-of-context is false. |
| **Health miracle cures / "doctors don't want you to know"** | `likely_false` if it contradicts medical consensus or MoHP guidance; otherwise `uncertain` | |
| **Content we cannot read** (image-only post, < 15 meaningful words) | `uncertain`, score 50 | Reason: "not enough text to check". |

---

## 4. Signals the AI should weigh

Detailed phrase lists are in `data-and-eval/scam_patterns.md`.

**Raise credibility**
- Same claim reported by a tier-1 or tier-2 source in `trusted_sources.json`
- Named, checkable sources inside the text (police spokesperson by name, ministry notice number, date and place)
- Byline, date, and publisher present; calm, specific language

**Lower credibility (toward `uncertain` / `likely_false`)**
- Urgency and fear: "तुरुन्त सेयर गर्नुहोस्", "share before it's deleted", "मिडियाले देखाउँदैन"
- No source, or a vague one: "सुनियो रे", "विश्वस्त स्रोतका अनुसार" with no outlet
- Emotional or insulting language aimed at a person, party, caste, religion or community
- Claims of a dramatic event that no trusted outlet mentions **and** that would certainly be covered if true (e.g. arrest of a minister)
- Typical out-of-context markers: "हालै", "आज" attached to disasters that a fact-check traced to earlier years

**Scam signals (toward `likely_scam`)**
- Request for OTP, PIN, MPIN, password, citizenship photo, or bank details
- "You have won" + "pay a fee / tax / delivery charge first"
- Job abroad / visa with "no interview", "guaranteed", payment to a personal wallet number
- Money doubling, "hyper fund", "daily 5% return", "risk-free"
- Personal eSewa/Khalti/IME Pay number or QR code given for "relief" or "registration"
- Links to look-alike domains, `.apk` files, or shortened URLs

---

## 5. Political neutrality

1. The verdict depends only on **evidence**, never on which person or party the claim
   is about or benefits. Swapping the names of two parties in the same text must not
   change the verdict (tested in T6 with matched pairs).
2. Never use a party's or leader's reputation as a reason. "This leader often lies"
   is not an acceptable reason; "Nepal Factcheck found the video is from 2015" is.
3. Political posts are the most harmful place for a wrong `likely_false`. When the
   evidence is thin, prefer `uncertain`.
4. Use neutral wording in explanations: "the claim", "the post", not "propaganda".

---

## 6. Explanation style (for `explanation_ne` / `explanation_en`)

- 2–3 short sentences, plain language a Class 10 student understands.
- Sentence 1: the verdict in words ("This looks like a scam", "यो दाबी पुष्टि भएको छैन").
- Sentence 2: the main reason, with the source name if there is one.
- Sentence 3: what the reader should do ("Do not share your OTP", "check again later on an official site").
- Nepali explanation is written in Devanagari, not Romanized, even when the input is Romanized.
- Never claim certainty: use "देखिन्छ", "likely", "we found no …".

---

## 7. Worked examples

| Text (short) | Verdict | Score | Reason |
|---|---|---|---|
| "सल्यानको सिद्धकुमाखमा जिप दुर्घटना हुँदा चार जनाको मृत्यु" (Ratopati, also Setopati) | `likely_real` | 90 | Two trusted outlets report the same event. |
| "आज मङ्सिर ८ गते भूकम्पले लडायो घर" with a video from 2015 | `likely_false` | 15 | Nepal Factcheck traced the video to the 2015 earthquake. |
| "eSewa Service Center: तपाईंको खातामा बोनस आयो, OTP भन्नुहोस्" | `likely_scam` | 3 | Asks for OTP; eSewa never asks for OTP by phone (Cyber Bureau warning). |
| "सुनियो रे, भोलिदेखि काठमाडौं ३ दिन बन्द" | `uncertain` | 45 | No source; no trusted outlet reports a shutdown. |
| "Nepal Police warn of scams targeting flood relief donations" (Kathmandu Post, 2026-08-27) | `likely_real` | 90 | Real news about a scam; not itself a scam. |
