#!/usr/bin/env python3
"""Turn raw Gmail connector output into OneAI items.

This is the ingestion half of the pipeline: it classifies each message
(category, audience, dates, sender trust) and hands a clean item list to
oneai_rank.py, which does the filtering and ranking.

    python3 ingest_gmail.py --in /tmp/gm/recent.json /tmp/gm/opps.json \
        --out /tmp/oneai-run/items_input.json

--in takes the saved stdout of `gmail findEmail` (one or more files).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
from datetime import date, datetime, timedelta

MONTHS = {m: i for i, m in enumerate(
    ["january", "february", "march", "april", "may", "june", "july",
     "august", "september", "october", "november", "december"], start=1)}
MONTH_ABBR = {m[:3]: i for m, i in MONTHS.items()}

WEEKDAYS = {n: i for i, n in enumerate(
    ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"])}

EVENT_CATEGORIES = {"hackathon", "tech_talk", "info_session", "corporate_event",
                    "career_fair", "club_meeting", "competition"}

# Zero-width and combining padding that marketing mail injects to defeat filters.
NOISE_CHARS = "\u034f\u0364\u200b\u200c\u200d\u2060\ufeff\u00ad"


def clean(text: str) -> str:
    t = (text or "").translate({ord(c): None for c in NOISE_CHARS})
    t = t.replace("&#39;", "'").replace("&amp;", "&").replace("&quot;", '"')
    t = re.sub(r"&[a-z]+;", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def find_relative(text: str, today: date) -> date | None:
    """'today', 'tonight', 'tomorrow' -> the obvious date. These are the emails
    that actually need action in the next 24 hours."""
    low = text.lower()
    if re.search(r"\b(today|tonight|right now|happening now)\b", low):
        return today
    if re.search(r"\btomorrow\b", low):
        return today + timedelta(days=1)
    return None


def find_weekday(text: str, today: date) -> date | None:
    """'Friday, 7pm-8pm' -> the next Friday, but only when a time is present."""
    if not re.search(r"\d{1,2}\s*(?:am|pm)", text, re.I):
        return None
    m = re.search(r"\b(" + "|".join(WEEKDAYS) + r")\b", text, re.I)
    if not m:
        return None
    delta = (WEEKDAYS[m.group(1).lower()] - today.weekday()) % 7
    return today + timedelta(days=delta)

# Sender trust: how much a channel's mail deserves to be believed.
TRUST_RULES: list[tuple[str, float]] = [
    # hard bulk / marketing
    ("suburban park", 1), ("reply@ss.email", 1), ("nextdoor", 1),
    ("accounts.google.com", 1), ("security", 1), ("nfl", 1), ("ea.com", 1),
    ("expedia", 1), ("chess.com", 1), ("netflix", 1), ("netease", 1),
    ("spotify", 1), ("westfield", 1), ("fleet feet", 1), ("emailrelay", 1),
    # scholarship / job-alert mills
    ("fastweb", 2), ("scholarships.com", 2), ("scholarshipowl", 2),
    ("jobalerts", 3), ("jobs-noreply@linkedin", 3), ("indeed", 3),
    ("mitre", 4), ("ziprecruiter", 2), ("handshake", 7),
    # newsletters
    ("tldrnewsletter", 2), ("medium", 2), ("nytimes", 2), ("theathletic", 2),
    ("leetcode", 2), ("jetbrains", 3), ("sofi", 2), ("substack", 3),
    ("linkedin@em.linkedin.com", 3), ("newsletters-noreply", 3),
    ("u.s. news", 1), ("stevens institute", 1), ("smu transfer", 1),
    ("fastweb.com", 2), ("kaggle", 5), ("scholarship", 2),
    # real signal
    ("github.com", 8), ("hackberkeley.org", 8), ("mlh.io", 7),
    ("luma", 6), ("creao.ai", 6), (".edu", 8), ("recruiting", 9),
    ("careers", 8), ("university", 8), ("hackerrank", 8), ("talent", 7),
    ("recruiter", 8),
]

NEWSLETTER_SENDERS = ("tldrnewsletter", "medium", "nytimes", "theathletic",
                      "leetcode", "jetbrains", "sofi", "substack", "nfl",
                      "linkedin news", "scholarship", "fastweb")

CATEGORY_RULES: list[tuple[str, list[str]]] = [
    ("hackathon", ["cal hacks", "calhacks", "hackathon", "hackillinois", "mlh",
                   "hackerrank", "devpost"]),
    ("internship", ["internship", "intern ", "intern,", "interns", "co-op",
                    "co op", "early career", "new grad", "summer 2027"]),
    ("research", ["research", "reu ", "urop", "phd program", "lab position"]),
    ("scholarship", ["scholarship", "fafsa", "financial aid", "tuition"]),
    ("career_fair", ["career fair", "career expo", "job fair"]),
    ("info_session", ["info session", "information session", "webinar",
                      "meet the", "invited", "explore microsoft"]),
    ("tech_talk", ["tech talk", "opening ceremony", "speaker", "colloquium",
                   "demo day", "keynote"]),
    ("corporate_event", ["meet visa", "meet anthropic", "sponsor", "booth",
                         "build with", "credits"]),
    ("course", ["course", "workshop", "bootcamp", "tutorial"]),
    ("social", ["neighbors", "roommate", "anyone selling", "marketplace",
                "trending posts", "pizza"]),
]

# Words that mean "skip this" for this specific user — passed to the engine as
# tags, where the profile's negative/blocked keywords pick them up.
FLAG_TAGS = {
    "transfer": "transfer-marketing",
    "graduate program": "graduate-program",
    "phd": "phd",
    "doctoral": "phd",
    "remote role": "remote-job-alert",
    "security alert": "account-security",
    "security code": "account-security",
    "receipt": "receipt",
    "streak": "consumer-app",
}


def sender_email(sender: str) -> str:
    m = re.search(r"<([^>]+)>", sender or "")
    return (m.group(1) if m else (sender or "")).strip().lower()


def sender_name(sender: str) -> str:
    name = re.sub(r"<[^>]+>", "", sender or "").strip().strip('"')
    return name or sender_email(sender)


def sender_trust(sender: str) -> float:
    s = (sender or "").lower()
    for needle, trust in TRUST_RULES:
        if needle in s:
            return float(trust)
    return 6.0


def classify(text: str, sender: str) -> str:
    low = text.lower()
    s = (sender or "").lower()
    # An application receipt is a status update on something you already did --
    # it is not a new opportunity, even when the subject says "intern".
    if re.search(r"thanks for (taking|applying|completing|submitting)|we.ve received your application"
                 r"|submission confirmation|application (received|submitted)|your .{0,40}invitation", low):
        return "application_update"
    if "jobalerts" in s or "jobs-noreply@linkedin" in s or "job alerts" in low:
        return "job_alert"
    if any(n in s for n in NEWSLETTER_SENDERS):
        return "newsletter"
    for cat, needles in CATEGORY_RULES:
        if any(n in low for n in needles):
            return cat
    return "other"


def audience_from(text: str) -> list[str]:
    low = text.lower()
    out = []
    if re.search(r"\bph\.?d\b|\bdoctoral\b", low):
        out.append("phd")
    if "graduate program" in low or "graduate student" in low or "ms in" in low:
        out.append("masters")
    if "undergrad" in low:
        out.append("undergrad")
    for lvl in ("freshman", "freshmen", "sophomore"):
        if lvl in low:
            out.append("freshman" if lvl.startswith("freshman") else "sophomore")
    return sorted(set(out))


def find_date(text: str, today: date) -> date | None:
    """Pull the first explicit 'Month D' date out of the text."""
    for m in re.finditer(r"\b([A-Za-z]{3,9})\.?\s+(\d{1,2})(?:st|nd|rd|th)?\b", text):
        name = m.group(1).lower()
        month = MONTHS.get(name) or MONTH_ABBR.get(name[:3])
        if not month:
            continue
        day = int(m.group(2))
        if not (1 <= day <= 31):
            continue
        year = today.year
        try:
            d = date(year, month, day)
        except ValueError:
            continue
        if (today - d).days > 180:      # a date long past is next year's
            d = date(year + 1, month, day)
        return d
    return None


def to_item(msg: dict, today: date, idx: int) -> dict:
    subject = clean(msg.get("subject")) or "(no subject)"
    sender = msg.get("sender") or ""
    snippet = clean(msg.get("snippet"))
    text = f"{subject} {snippet}"
    cat = classify(text, sender)

    deadline = None
    if re.search(r"apply by|deadline|closes|due |applications? close|last day|apply now", text, re.I):
        deadline = find_date(text, today)

    event_date = None
    if cat in EVENT_CATEGORIES:
        event_date = find_relative(text, today) or find_weekday(text, today)

    tags = [t for needle, t in FLAG_TAGS.items() if needle in text.lower()]
    tags.append(cat)

    # A row is only actionable if it links somewhere. Gmail exposes the thread id,
    # so every mail-backed item gets a real deep link to the message itself.
    thread = msg.get("threadId") or msg.get("id")
    url = f"https://mail.google.com/mail/u/0/#all/{thread}" if thread else ""

    return {
        "id": f"gm-{msg.get('id', idx)}",
        "source": "gmail",
        "thread": sender_email(sender),
        "title": subject[:180],
        "org": sender_name(sender)[:80],
        "summary": snippet[:600],
        "url": url,
        "category": cat,
        "audience": audience_from(text),
        "deadline": deadline.isoformat() if deadline else None,
        "event_date": event_date.isoformat() if event_date else None,
        "posted_at": (msg.get("date") or "")[:10] or None,
        "tags": sorted(set(tags)),
        "trust": sender_trust(sender),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inputs", nargs="+", required=True,
                    help="saved gmail findEmail output files")
    ap.add_argument("--out", required=True)
    ap.add_argument("--today", help="override today (YYYY-MM-DD)")
    a = ap.parse_args()

    today = (datetime.strptime(a.today, "%Y-%m-%d").date() if a.today else date.today())

    files: list[str] = []
    for pat in a.inputs:
        files.extend(sorted(glob.glob(pat)) or [pat])

    msgs: list[dict] = []
    seen: set[str] = set()
    for path in files:
        try:
            payload = json.load(open(path, encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        ret = payload.get("ret") if isinstance(payload, dict) else None
        batch = (ret or {}).get("messages") if isinstance(ret, dict) else ret
        for m in batch or []:
            if m.get("id") in seen:
                continue
            seen.add(m.get("id"))
            msgs.append(m)

    items = [to_item(m, today, i) for i, m in enumerate(msgs)]
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"items": items}, f, indent=2)

    by_cat: dict[str, int] = {}
    for it in items:
        by_cat[it["category"]] = by_cat.get(it["category"], 0) + 1
    print(f"ingested {len(items)} messages -> {a.out}")
    for k, v in sorted(by_cat.items(), key=lambda kv: -kv[1]):
        print(f"  {k:16s} {v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
