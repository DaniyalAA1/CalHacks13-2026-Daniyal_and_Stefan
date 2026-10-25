#!/usr/bin/env python3
"""Tests for the OneAI relevance engine.  Run: python3 tests_oneai.py"""
import json
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import oneai_rank as R

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def data_path(name: str) -> str:
    """Find a fixture in either the flat dev layout or the repo layout."""
    for d in (HERE, os.path.join(ROOT, "profiles"), os.path.join(ROOT, "fixtures")):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    return name


PROFILE = json.load(open(data_path("profile.example.json"), encoding="utf-8"))
TODAY = date(2026, 10, 25)
PASS, FAIL = 0, 0


def check(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok   {name}")
    else:
        FAIL += 1
        print(f"  FAIL {name} {detail}")


def run(items, profile=PROFILE, today=TODAY):
    return R.run(items, profile, today)


def base(**kw):
    d = {
        "id": "x", "source": "gmail", "title": "Software engineering internship for freshmen",
        "org": "Acme", "summary": "Paid summer internship, no experience required.",
        "category": "internship", "audience": ["freshman"], "posted_at": "2026-10-24",
        "deadline": "2026-11-10",
    }
    d.update(kw)
    return d


print("hard filters")
b = run([base(audience=["phd"], title="PhD-only theory research internship")])
check("grad-only audience suppressed", b["stats"]["suppressed"] == 1 and b["suppressed"][0]["rule"] == "audience_mismatch")

b = run([base(category="research", deadline="2026-01-01", event_date=None, title="Expired research internship")])
check("past deadline suppressed as expired", b["suppressed"][0]["rule"] == "expired")

b = run([base(summary="Paid internship, 100% commission only, cold calling.", title="Sales internship")])
check("commission role suppressed", b["suppressed"][0]["rule"] == "negative_interest")

b = run([base(summary="Learn crypto airdrop farming and nft mint strategies.", title="Internship side hustle")])
check("blocked keyword beats good title", b["suppressed"][0]["rule"] == "blocked_keyword")

print("scoring and ranking")
b = run([base(), base(id="y", title="Free pizza in the atrium", category="social",
                      summary="Leftover pizza", audience=["any"], deadline=None)])
check("real opportunity outranks food", b["surfaced"][0]["id"] == "x")
check("every surfaced item has reasons", all(s["reasons"] for s in b["surfaced"]))
check("every surfaced item has an action", all(s["action"] for s in b["surfaced"]))

print("hard filter runs before scoring (the whole point)")
high = base(id="hi", title="PhD-only AI research internship, fully paid, hiring now",
            audience=["phd"], deadline="2026-10-27", posted_at="2026-10-25",
            summary="Hiring now. Paid. Freshman welcome to apply? No: PhD students only.")
low = base(id="lo", title="Stripe tech talk for freshmen", category="tech_talk", org="Stripe",
           summary="Engineers walk through a real problem. Recruiters present.",
           audience=["any"], posted_at="2026-10-24", deadline=None,
           event_date="2026-10-28")
b = run([high, low])
check("ineligible item never surfaces", [s["id"] for s in b["surfaced"]] == ["lo"])
check("suppressed item still records its shadow score", b["suppressed"][0]["score"] > 0)

print("dedupe")
b = run([
    base(id="a", source="discord", title="ACM SIG AI meeting: transformers from scratch",
         summary="Build a transformer.", category="club_meeting", audience=["any"], deadline=None,
         event_date="2026-10-29"),
    base(id="b", source="slack", title="ACM SIG AI meeting — Transformers from scratch (Thu)",
         summary="Weekly SIG AI session, beginners welcome.", category="club_meeting",
         audience=["any"], deadline=None, event_date="2026-10-29"),
])
check("cross-source duplicate merged into one card", len(b["surfaced"]) == 1, json.dumps(b["stats"]))
check("merged card lists both sources", sorted(b["surfaced"][0]["sources"]) == ["discord", "slack"])
check("merge boosts trust above its single-source baseline",
      b["surfaced"][0]["components"]["trust"] > R.SOURCE_TRUST["discord"])

b = run([base(id="a", title="Stripe internship info session", category="info_session", deadline=None,
              event_date="2026-11-02"),
         base(id="b", title="Jane Street tech talk", category="tech_talk", deadline=None,
              event_date="2026-11-03")])
check("different events are not merged", len(b["surfaced"]) == 2)

print("keyword matching")
check("'ai' does not match inside a word", R.kw_hits("airdrop farming", {"ai": 1.0}) == [])
check("'ai' matches as a whole word", R.kw_hits("AI research lab", {"ai": 1.0}) != [])
check("multi-word phrase matches", R.kw_hits("a freshmen info session tonight", {"info session": 1.0}) != [])
check("phrase does not match across words", R.kw_hits("info-only session", {"info session": 1.0}) == [])

print("profile sensitivity (the same item, two different people)")
cs = run([base()])["surfaced"][0]["score"]
humanist = dict(PROFILE, positive_keywords={"poetry": 1.0}, blocked_keywords={}, negative_keywords={})
h = R.run([base()], humanist, TODAY)
check("ranking is personal, not universal", cs > (h["surfaced"][0]["score"] if h["surfaced"] else 0))

print("stats")
b = run(json.load(open(data_path("demo_items.json"), encoding="utf-8"))["items"])
check("demo suppression rate is meaningful", b["stats"]["suppression_rate"] > 20, b["stats"])
check("demo merges the known duplicates", b["stats"]["duplicates_merged"] == 2, b["stats"])
check("no surfaced item is a suppressed-rule item", all("rule" not in s for s in b["surfaced"]))

print(f"\n{PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
