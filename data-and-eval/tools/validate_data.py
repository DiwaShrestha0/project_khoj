"""Validate data-and-eval files against docs/rubric.md.

Usage (from the repo root, Python 3.10+, standard library only):

    python data-and-eval/tools/validate_data.py               # structure checks
    python data-and-eval/tools/validate_data.py --check-urls  # also fetch every link

Exit code 0 = no errors (warnings allowed), 1 = errors found.
Run this before opening a pull request that touches test_set.csv or
trusted_sources.json.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent
TEST_SET = DATA_DIR / "test_set.csv"
SOURCES = DATA_DIR / "trusted_sources.json"

VERDICTS = {"likely_real", "uncertain", "likely_false", "likely_scam"}
COLUMNS = [
    "id", "status", "category", "language_form", "lang", "text", "title", "url",
    "expected_verdict", "expected_scam_flag", "acceptable_verdicts", "difficulty",
    "provenance", "evidence_url", "label_rationale",
]
ALLOWED = {
    "status": {"ready", "todo"},
    "category": {"real_news", "real_claim", "scam_report", "promotion", "opinion",
                 "satire", "false_claim", "health_misinfo", "rumour", "scam", "quiz"},
    "language_form": {"ne", "en", "romanized", "mixed"},
    "lang": {"ne", "en"},
    "difficulty": {"easy", "medium", "hard"},
    "provenance": {"real_news_excerpt", "real_claim_from_factcheck",
                   "real_event_romanized_by_labeler", "constructed_from_documented_pattern",
                   "quiz_from_opening_slides"},
}
# Provenances whose evidence must be a real, checkable URL.
NEEDS_EVIDENCE = {"real_news_excerpt", "real_claim_from_factcheck",
                  "real_event_romanized_by_labeler"}
SOURCE_TYPES = {"news", "fact_check", "government", "regulator", "service_provider"}
MIN_READY_ROWS = 30
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def check_test_set(rep: Report) -> list[dict]:
    with TEST_SET.open(encoding="utf-8", newline="") as f:
        raw = f.read()
    if raw.startswith("﻿"):
        rep.error("test_set.csv starts with a BOM; save as plain UTF-8 (no BOM).")
    rows = list(csv.DictReader(raw.lstrip("﻿").splitlines(keepends=True)))
    if not rows:
        rep.error("test_set.csv has no rows")
        return rows
    if list(rows[0].keys()) != COLUMNS:
        rep.error(f"test_set.csv columns must be exactly: {','.join(COLUMNS)}")
        return rows

    ids = Counter(r["id"] for r in rows)
    for dup, n in ids.items():
        if n > 1:
            rep.error(f"duplicate id {dup} ({n} times)")

    for r in rows:
        rid = r["id"] or "<missing id>"
        for col, allowed in ALLOWED.items():
            val = r[col]
            if r["status"] == "todo" and col in {"language_form", "difficulty"} and not val:
                continue
            if val not in allowed:
                rep.error(f"{rid}: {col}={val!r} not in {sorted(allowed)}")

        if r["status"] == "todo":
            rep.warn(f"{rid}: status=todo (not used in evaluation until filled)")
            continue

        if not r["text"].strip():
            rep.error(f"{rid}: empty text")
        v = r["expected_verdict"]
        if v not in VERDICTS:
            rep.error(f"{rid}: expected_verdict={v!r} invalid")
            continue
        flag = r["expected_scam_flag"]
        if flag not in {"true", "false"}:
            rep.error(f"{rid}: expected_scam_flag must be true/false")
        elif (flag == "true") != (v == "likely_scam"):
            rep.error(f"{rid}: rubric invariant broken: scam_flag must be true iff verdict is likely_scam")
        acc = set(r["acceptable_verdicts"].split("|"))
        if not acc <= VERDICTS:
            rep.error(f"{rid}: acceptable_verdicts has invalid value(s): {acc - VERDICTS}")
        if v not in acc:
            rep.error(f"{rid}: expected_verdict must be listed in acceptable_verdicts")
        if r["provenance"] in NEEDS_EVIDENCE and not r["evidence_url"].startswith("http"):
            rep.error(f"{rid}: provenance {r['provenance']} requires an evidence_url")
        if v == "likely_false" and not r["evidence_url"]:
            rep.error(f"{rid}: likely_false label needs an evidence_url (rubric invariant 3)")
        if not r["label_rationale"].strip():
            rep.error(f"{rid}: label_rationale is empty")
        if r["category"] == "scam" and v not in {"likely_scam"}:
            rep.warn(f"{rid}: category scam but expected {v}")

    ready = [r for r in rows if r["status"] == "ready"]
    if len(ready) < MIN_READY_ROWS:
        rep.error(f"only {len(ready)} ready rows; Definition of Done needs {MIN_READY_ROWS}+")
    return rows


def check_sources(rep: Report) -> dict:
    try:
        data = json.loads(SOURCES.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        rep.error(f"trusted_sources.json is not valid JSON: {exc}")
        return {}
    seen_ids: set[str] = set()
    seen_domains: dict[str, str] = {}
    required = {"id", "name", "type", "tier", "languages", "homepage", "domains", "rss",
                "reachability", "use_for"}
    for s in data.get("sources", []):
        sid = s.get("id", "<missing id>")
        missing = required - s.keys()
        if missing:
            rep.error(f"source {sid}: missing fields {sorted(missing)}")
            continue
        if sid in seen_ids:
            rep.error(f"duplicate source id {sid}")
        seen_ids.add(sid)
        if s["type"] not in SOURCE_TYPES:
            rep.error(f"source {sid}: type {s['type']!r} not in {sorted(SOURCE_TYPES)}")
        if s["tier"] not in (1, 2, 3):
            rep.error(f"source {sid}: tier must be 1, 2 or 3")
        if s["reachability"] not in {"ok", "flaky"}:
            rep.error(f"source {sid}: reachability must be ok or flaky")
        for d in s["domains"]:
            if d.startswith("http") or d.startswith("www."):
                rep.error(f"source {sid}: domain {d!r} should be a bare hostname (no scheme or www.)")
            if d in seen_domains:
                rep.error(f"domain {d} listed under both {seen_domains[d]} and {sid}")
            seen_domains[d] = sid
    return data


def fetch(url: str) -> tuple[str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            head = resp.read(4000).decode("utf-8", "ignore")
            return url, f"{resp.status}" + (" feed" if ("<rss" in head or "<feed" in head) else "")
    except urllib.error.HTTPError as exc:
        return url, f"{exc.code}"
    except Exception as exc:  # network errors, TLS, timeouts
        return url, f"ERR {type(exc).__name__}"


def check_urls(rep: Report, rows: list[dict], sources: dict) -> None:
    targets: dict[str, str] = {}
    for r in rows:
        for col in ("url", "evidence_url"):
            if r[col].startswith("http"):
                targets[r[col]] = f"test_set {r['id']} {col}"
    for s in sources.get("sources", []):
        targets[s["homepage"]] = f"source {s['id']} homepage"
        for feed in s["rss"]:
            targets[feed] = f"source {s['id']} rss"
    print(f"Checking {len(targets)} URLs ...")
    with ThreadPoolExecutor(max_workers=12) as pool:
        results = dict(pool.map(fetch, targets))
    flaky = {s["homepage"] for s in sources.get("sources", []) if s["reachability"] == "flaky"}
    for url, status in sorted(results.items(), key=lambda kv: targets[kv[0]]):
        where = targets[url]
        ok = status.startswith("200")
        if where.endswith("rss") and "feed" not in status:
            rep.error(f"{where}: {url} -> {status} (not a feed)")
        elif not ok:
            (rep.warn if url in flaky else rep.error)(f"{where}: {url} -> {status}")


def summary(rows: list[dict]) -> None:
    ready = [r for r in rows if r["status"] == "ready"]
    print(f"test_set.csv: {len(rows)} rows, {len(ready)} ready")
    for col in ("expected_verdict", "category", "language_form", "provenance", "difficulty"):
        counts = Counter(r[col] for r in ready)
        print(f"  {col:17} " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items())))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check-urls", action="store_true", help="fetch every URL (needs internet)")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    rep = Report()
    rows = check_test_set(rep)
    sources = check_sources(rep)
    if args.check_urls:
        check_urls(rep, rows, sources)

    summary(rows)
    print(f"trusted_sources.json: {len(sources.get('sources', []))} sources")
    for w in rep.warnings:
        print(f"WARNING {w}")
    for e in rep.errors:
        print(f"ERROR   {e}")
    print("OK" if not rep.errors else f"FAILED with {len(rep.errors)} error(s)")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main())
