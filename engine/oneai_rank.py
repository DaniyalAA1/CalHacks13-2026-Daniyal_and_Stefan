#!/usr/bin/env python3
"""
OneAI relevance engine.

Core of the OneAI agent: takes raw items gathered from many communication
platforms (Gmail, Slack, Outlook, GitHub, Discord, LinkedIn, Handshake, web)
and returns a ranked, deduplicated "what actually matters to me today" brief,
with a human-readable reason line for every decision made.

Design rule: a hard filter runs BEFORE any weighted scoring. A perfectly fresh,
high-keyword item that you are not eligible for (PhD-only, expired, commission
sales) must never outrank a real opportunity just because it scored well.

Usage:
    python3 oneai_rank.py --items demo_items.json --profile profile.example.json
    python3 oneai_rank.py --items items.json --profile profile.json --format md
    python3 oneai_rank.py --items items.json --profile profile.json --out brief.json

Exit code 0 on success, 2 on bad input.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from difflib import SequenceMatcher
from typing import Any

# --------------------------------------------------------------------------
# Constants
# --------------------------------------------------------------------------

LEVELS = ["freshman", "sophomore", "junior", "senior", "undergrad", "masters", "phd"]

GRAD_ONLY = {"masters", "phd", "grad", "graduate", "doctoral", "postdoc", "ms", "phd-only"}

LEVEL_ALIASES = {
    "freshmen": "freshman", "freshman": "freshman", "first-year": "freshman", "1st year": "freshman",
    "sophomore": "sophomore", "sophomores": "sophomore",
    "junior": "junior", "juniors": "junior",
    "senior": "senior", "seniors": "senior",
    "undergrad": "undergrad", "undergraduate": "undergrad", "undergrads": "undergrad", "bs": "undergrad",
    "masters": "masters", "ms": "masters", "msc": "masters", "graduate student": "masters",
    "phd": "phd", "ph.d": "phd", "ph.d.": "phd", "doctoral": "phd", "doctorate": "phd", "postdoc": "phd",
    "any": "any", "all": "any", "everyone": "any", "open": "any",
}

# How much an opportunity is worth to someone optimizing for a career, by type.
CATEGORY_VALUE = {
    "internship": 20,
    "new_grad_role": 18,
    "research": 17,
    "fellowship": 16,
    "scholarship": 15,
    "hackathon": 15,
    "career_fair": 14,
    "application_update": 14,
    "tech_talk": 12,
    "info_session": 12,
    "corporate_event": 11,
    "competition": 11,
    "job_alert": 8,
    "club_meeting": 8,
    "course": 7,
    "social": 4,
    "newsletter": 2,
    "other": 6,
}

CAREER_KEYWORDS = {
    "hiring": 2.0, "recruiter": 2.0, "recruiting": 2.0, "referral": 2.0,
    "intern": 1.5, "internship": 1.5, "mentor": 1.5, "mentorship": 1.5,
    "resume": 1.5, "interview": 1.5, "freshman": 1.5, "freshmen": 1.5,
    "no experience required": 2.0, "paid": 1.5, "stipend": 1.5, "scholarship": 1.5,
    "portfolio": 1.0, "networking": 1.0, "alumni": 1.0, "sponsorship": 1.0,
}

SOURCE_TRUST = {
    "outlook": 8,      # institutional / Siebel corporate events
    "handshake": 8,
    "github": 7,       # stuff on your own watched repos is signal
    "gmail": 7,
    "slack": 7,
    "linkedin": 6,
    "discord": 5,
    "web": 4,
}

SURFACE_THRESHOLD = 45   # below this, an item is noise (not suppressed, just not surfaced)
DEDUPE_THRESHOLD = 0.74

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def norm(text: str) -> str:
    """Lowercase, collapse whitespace, keep word characters and spaces."""
    text = (text or "").lower()
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"[^a-z0-9+#. ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def kw_hits(text: str, keywords: dict[str, float]) -> list[tuple[str, float]]:
    """Whole-word / whole-phrase keyword matching.

    Substring matching is deliberately avoided: 'ai' must not fire inside
    'airdrop', and 'sales' must not fire inside 'wholesale'.
    """
    hits: list[tuple[str, float]] = []
    ntext = f" {norm(text)} "
    for kw, weight in keywords.items():
        pattern = r"(?<![a-z0-9])" + re.escape(norm(kw)) + r"(?![a-z0-9])"
        if re.search(pattern, ntext):
            hits.append((kw, weight))
    return hits


def parse_date(value: Any) -> date | None:
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    s = str(value).strip()
    if not s:
        return None
    s = s.replace("Z", "+00:00")
    for fmt in (None, "%Y-%m-%d", "%m/%d/%Y", "%m/%d/%y", "%Y/%m/%d", "%b %d %Y", "%B %d %Y"):
        try:
            if fmt is None:
                return datetime.fromisoformat(s).date()
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    # last resort: leading YYYY-MM-DD of a longer timestamp
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def days_until(d: date | None, today: date) -> int | None:
    if not d:
        return None
    return (d - today).days


def dedupe_key(title: str) -> str:
    return " ".join(norm(title).split())


def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, dedupe_key(a), dedupe_key(b)).ratio()


# --------------------------------------------------------------------------
# Normalization
# --------------------------------------------------------------------------


@dataclass
class Item:
    id: str
    title: str
    source: str
    org: str = ""
    summary: str = ""
    url: str = ""
    category: str = "other"
    audience: list[str] = field(default_factory=list)
    deadline: date | None = None
    event_date: date | None = None
    posted_at: date | None = None
    tags: list[str] = field(default_factory=list)
    trust: float | None = None   # per-item override for source trust
    extra: dict[str, Any] = field(default_factory=dict)
    # merge accumulators
    mentions: list[dict[str, str]] = field(default_factory=list)

    @property
    def text(self) -> str:
        # NOTE: category is intentionally excluded — it is a controlled field and
        # would otherwise make every item in a category look like it matched the
        # keyword for that category.
        return " ".join([self.title, self.summary, self.org, " ".join(self.tags)])

    def as_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "org": self.org,
            "source": self.source,
            "sources": sorted({m["source"] for m in self.mentions}) or [self.source],
            "mentions": self.mentions,
            "summary": self.summary,
            "url": self.url,
            "category": self.category,
            "audience": self.audience,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "event_date": self.event_date.isoformat() if self.event_date else None,
            "posted_at": self.posted_at.isoformat() if self.posted_at else None,
            "tags": self.tags,
        }


def normalize_levels(raw: Any) -> list[str]:
    if not raw:
        return []
    if isinstance(raw, str):
        raw = re.split(r"[,/|]", raw)
    out = []
    for token in raw:
        key = str(token).strip().lower()
        mapped = LEVEL_ALIASES.get(key, key)
        if mapped in LEVELS or mapped == "any":
            out.append(mapped)
    return sorted(set(out))


def item_from_raw(raw: dict[str, Any], idx: int) -> Item:
    source = str(raw.get("source") or "web").strip().lower()
    if source not in SOURCE_TRUST:
        source = "web"
    it = Item(
        id=str(raw.get("id") or f"item-{idx}"),        title=str(raw.get("title") or "").strip() or "(untitled)",
        source=source,
        org=str(raw.get("org") or raw.get("organization") or "").strip(),
        summary=str(raw.get("summary") or raw.get("body") or raw.get("snippet") or "").strip(),
        url=str(raw.get("url") or "").strip(),
        category=str(raw.get("category") or "other").strip().lower(),
        audience=normalize_levels(raw.get("audience") or raw.get("audience_levels")),
        deadline=parse_date(raw.get("deadline") or raw.get("apply_by")),
        event_date=parse_date(raw.get("event_date") or raw.get("starts_at") or raw.get("date")),
        posted_at=parse_date(raw.get("posted_at") or raw.get("received_at") or raw.get("sent_at")),
        tags=[str(t).strip().lower() for t in (raw.get("tags") or []) if str(t).strip()],
        trust=float(raw["trust"]) if raw.get("trust") is not None else None,
    )
    if it.category not in CATEGORY_VALUE:
        it.category = "other"
    it.mentions = [{
        "source": source,
        "ref": str(raw.get("thread") or raw.get("channel") or raw.get("repo") or raw.get("id") or ""),
    }]
    return it


# --------------------------------------------------------------------------
# Stage 1 — hard filters (run before any scoring)
# --------------------------------------------------------------------------


def hard_filter(it: Item, profile: dict[str, Any], today: date) -> tuple[str, str] | None:
    """Return (rule, reason) if the item must be suppressed, else None."""
    me = normalize_levels([profile.get("degree_level", "freshman")])
    if "undergrad" not in me:
        me = me + ["undergrad"]

    # 1. audience_mismatch — everyone the item is open to is a grad student.
    if it.audience:
        concrete = [a for a in it.audience if a not in ("any",)]
        if concrete and all(a in GRAD_ONLY for a in concrete):
            return (
                "audience_mismatch",
                f"open only to {'/'.join(concrete)} — you are a {profile.get('degree_level', 'freshman')}",
            )

    # 2. expired — the chance is gone, however good it looks.
    for label, d in (("deadline", it.deadline), ("event", it.event_date)):
        if d and (d - today).days < 0:
            return ("expired", f"{label} passed {abs((d - today).days)}d ago ({d.isoformat()})")

    # 3. blocked_keyword — hard no, no matter how strong the other signals.
    blocked = profile.get("blocked_keywords") or {}
    hits = kw_hits(it.text, blocked)
    if hits:
        return ("blocked_keyword", "matches blocked topic: " + ", ".join(k for k, _ in hits))

    # 4. negative_interest — you have told OneAI you do not want this class of thing.
    negatives = profile.get("negative_keywords") or {}
    neg_hits = kw_hits(it.text, negatives)
    neg_total = sum(w for _, w in neg_hits)
    if neg_total >= 1.2:
        return ("negative_interest", "matches your dislikes: " + ", ".join(k for k, _ in neg_hits))

    # 5. ineligible_requirement — explicit years-of-experience / degree requirements.
    summary = norm(it.text)
    if re.search(r"\b(phd|doctoral)\s+(students?\s+)?only\b", summary):
        return ("audience_mismatch", "explicitly PhD-only")

    return None


# --------------------------------------------------------------------------
# Stage 2 — weighted scoring, with a reason line per component
# --------------------------------------------------------------------------


def score_item(it: Item, profile: dict[str, Any], today: date) -> dict[str, Any]:
    reasons: list[str] = []

    # --- interest (30)
    pos = profile.get("positive_keywords") or {}
    hits = kw_hits(it.text, pos)
    pos_total = sum(w for _, w in hits)
    neg = profile.get("negative_keywords") or {}
    neg_total = sum(w for _, w in kw_hits(it.text, neg))
    interest = max(0.0, min(30.0, pos_total * 10 - neg_total * 6))
    if hits:
        top = sorted(hits, key=lambda h: -h[1])[:3]
        reasons.append(f"interest {interest:.0f}/30: matches {', '.join(k for k, _ in top)}")

    # --- value (20)
    value = float(CATEGORY_VALUE.get(it.category, 6))
    if it.category in ("internship", "research", "fellowship", "new_grad_role"):
        reasons.append(f"value {value:.0f}/20: {it.category.replace('_', ' ')} directly builds your resume")
    # A mass job alert is a lead, not an offer. It cannot carry the same value as
    # a direct invitation, or job-board spam outranks real recruiter mail.
    if (it.trust is not None and it.trust <= 3) and value > 8:
        value = 8.0
        reasons.append("value 8/20: mass job alert — a lead, not a direct invitation")

    # --- urgency (20)
    d_deadline = days_until(it.deadline, today)
    d_event = days_until(it.event_date, today)
    nearest = min([d for d in (d_deadline, d_event) if d is not None], default=None)
    if nearest is None:
        urgency = 5.0
        reasons.append("urgency 5/20: no date given, no time pressure")
    elif nearest <= 3:
        urgency = 20.0
        reasons.append(f"urgency 20/20: {nearest}d left")
    elif nearest <= 7:
        urgency = 17.0
        reasons.append(f"urgency 17/20: closes in {nearest}d")
    elif nearest <= 14:
        urgency = 13.0
        reasons.append(f"urgency 13/20: {nearest}d left")
    elif nearest <= 30:
        urgency = 9.0
        reasons.append(f"urgency 9/20: {nearest}d left")
    else:
        urgency = 4.0
        reasons.append(f"urgency 4/20: {nearest}d out, plan later")

    # --- freshness (10): age of the item, not distance to it
    age = (today - it.posted_at).days if it.posted_at else None
    if age is None:
        fresh = 5.0
    elif age <= 2:
        fresh = 10.0
        reasons.append(f"freshness 10/10: posted {max(age, 0)}d ago")
    elif age <= 7:
        fresh = 8.0
        reasons.append(f"freshness 8/10: posted {age}d ago")
    elif age <= 21:
        fresh = 5.0
        reasons.append(f"freshness 5/10: posted {age}d ago")
    else:
        fresh = 2.0
        reasons.append(f"freshness 2/10: posted {age}d ago")

    # --- trust (10)
    base_trust = it.trust if it.trust is not None else SOURCE_TRUST.get(it.source, 4)
    trust = float(base_trust)
    if len({m["source"] for m in it.mentions}) > 1:
        trust = min(10.0, trust + 1.5)
        reasons.append(f"trust {trust:.1f}/10: confirmed in {len({m['source'] for m in it.mentions})} sources")
    elif trust >= 7:
        reasons.append(f"trust {trust:.0f}/10: {it.source} is a high-signal channel")
    elif trust <= 3:
        reasons.append(f"trust {trust:.0f}/10: bulk sender, {it.source} mail from this sender is mostly marketing")

    # --- career (10)
    career_hits = kw_hits(it.text, CAREER_KEYWORDS)
    career = min(10.0, sum(w for _, w in career_hits) * 2.2)
    if career_hits:
        reasons.append(f"career {career:.0f}/10: " + ", ".join(k for k, _ in sorted(career_hits, key=lambda h: -h[1])[:3]))

    total = interest + value + urgency + fresh + trust + career

    # --- seniority stretch: not a suppression, just honesty
    me = normalize_levels([profile.get("degree_level", "freshman")])
    concrete = [a for a in it.audience if a != "any"]
    stretch = False
    if concrete and "undergrad" not in concrete and not set(concrete) & set(me) and not set(concrete) & GRAD_ONLY:
        stretch = True
        total -= 3
        reasons.append(f"stretch -3: aimed at {'/'.join(concrete)}, above your year — still worth a shot")

    return {
        "score": round(max(0.0, total), 1),
        "components": {
            "interest": round(interest, 1),
            "value": round(value, 1),
            "urgency": round(urgency, 1),
            "freshness": round(fresh, 1),
            "trust": round(trust, 1),
            "career": round(career, 1),
        },
        "reasons": reasons,
        "stretch": stretch,
    }


# --------------------------------------------------------------------------
# Stage 3 — cross-source merge
# --------------------------------------------------------------------------


def merge_duplicates(items: list[Item]) -> list[Item]:
    merged: list[Item] = []
    for it in items:
        match = None
        for kept in merged:
            same_title = similarity(it.title, kept.title) >= DEDUPE_THRESHOLD
            same_org = bool(it.org) and norm(it.org) == norm(kept.org)
            if same_title or (same_org and similarity(it.title, kept.title) >= 0.55):
                match = kept
                break
        if match is None:
            merged.append(it)
            continue
        # keep the richest version of every field, union the mentions
        if len(it.summary) > len(match.summary):
            match.summary = it.summary
        if not match.url and it.url:
            match.url = it.url
        if not match.deadline:
            match.deadline = it.deadline
        if not match.event_date:
            match.event_date = it.event_date
        if match.posted_at is None or (it.posted_at and it.posted_at > match.posted_at):
            match.posted_at = it.posted_at
        if it.trust is not None:
            match.trust = max(match.trust or 0, it.trust)
        match.audience = sorted(set(match.audience) | set(it.audience))
        match.tags = sorted(set(match.tags) | set(it.tags))
        match.mentions.extend(it.mentions)
    return merged


# --------------------------------------------------------------------------
# Orchestration
# --------------------------------------------------------------------------


def run(items_raw: list[dict[str, Any]], profile: dict[str, Any], today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    items = [item_from_raw(r, i) for i, r in enumerate(items_raw)]

    suppressed: list[dict[str, Any]] = []
    survivors: list[Item] = []
    for it in items:
        verdict = hard_filter(it, profile, today)
        if verdict:
            rule, reason = verdict
            # Shadow score: what this item WOULD have ranked if you were eligible.
            # This is the whole argument for hard-filtering first — several of
            # these outrank real opportunities on raw signals.
            shadow = score_item(it, profile, today)
            suppressed.append({
                **it.as_dict(),
                "rule": rule,
                "reason": reason,
                "score": shadow["score"],
                "shadow": True,
                "components": shadow["components"],
            })
        else:
            survivors.append(it)

    deduped = merge_duplicates(survivors)
    scored = []
    for it in deduped:
        s = score_item(it, profile, today)
        scored.append({**it.as_dict(), **s})
    scored.sort(key=lambda x: -x["score"])

    surfaced = [s for s in scored if s["score"] >= SURFACE_THRESHOLD]
    below = [s for s in scored if s["score"] < SURFACE_THRESHOLD]
    for s in below:
        s["rule"] = "low_relevance"
        s["reason"] = f"scored {s['score']} — below the {SURFACE_THRESHOLD} surfacing bar"
    suppressed.sort(key=lambda x: -x.get("score", 0))

    for s in surfaced:
        s["action"] = next_action(s, today)

    total_raw = len(items_raw)
    by_source: dict[str, int] = {}
    for r in items_raw:
        src = str(r.get("source") or "web").strip().lower()
        by_source[src] = by_source.get(src, 0) + 1

    return {
        "generated_on": today.isoformat(),
        "profile": {
            "name": profile.get("name", "you"),
            "degree_level": profile.get("degree_level", "freshman"),
            "school": profile.get("school", ""),
        },
        "stats": {
            "raw_items": total_raw,
            "duplicates_merged": len(survivors) - len(deduped),
            "suppressed": len(suppressed),
            "surfaced": len(surfaced),
            "noise": len(below),
            "by_source": dict(sorted(by_source.items(), key=lambda kv: -kv[1])),
            "suppression_rate": round(100 * len(suppressed) / total_raw, 1) if total_raw else 0.0,
        },
        "surfaced": surfaced,
        "noise": below,
        "suppressed": suppressed,
    }


def next_action(item: dict[str, Any], today: date) -> str:
    if item.get("category") == "application_update":
        return "Track application"
    if item.get("category") == "job_alert":
        return "Open listing"
    if item.get("deadline"):
        d = days_until(parse_date(item["deadline"]), today)
        if d is not None and d <= 7:
            return f"Apply today — {d}d left"
        return "Apply"
    if item.get("event_date"):
        d = days_until(parse_date(item["event_date"]), today)
        if d is not None and d <= 3:
            return "RSVP / show up" if d >= 0 else "Passed"
        return "Register"
    return "Read"


def to_markdown(brief: dict[str, Any]) -> str:
    st = brief["stats"]
    lines = [
        f"# OneAI — {brief['generated_on']}",
        "",
        f"**{st['surfaced']} things actually worth your time** out of {st['raw_items']} raw items "
        f"({st['duplicates_merged']} duplicates merged, {st['suppressed']} suppressed, {st['noise']} noise).",
        "",
        "## Surfaced",
        "",
    ]
    for i, s in enumerate(brief["surfaced"], 1):
        sources = " + ".join(s["sources"])
        lines.append(f"### {i}. {s['title']} — {s['score']}")
        lines.append(f"{s['org']} · via {sources} · **{s['action']}**")
        if s["summary"]:
            lines.append(f"{s['summary']}")
        for r in s["reasons"]:
            lines.append(f"- ↳ {r}")
        if s["url"]:
            lines.append(f"- ↳ {s['url']}")
        lines.append("")
    if brief["suppressed"]:
        lines += ["## Suppressed (and why)", ""]
        for s in brief["suppressed"]:
            lines.append(
                f"- **{s['title']}** — would have scored {s.get('score', '-')}, "
                f"`{s['rule']}`: {s['reason']}"
            )
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="OneAI relevance engine")
    p.add_argument("--items", required=True, help="JSON file: list of raw items, or {profile, items}")
    p.add_argument("--profile", help="JSON file with your taste profile")
    p.add_argument("--format", choices=["json", "md"], default="json")
    p.add_argument("--out", help="write output here instead of stdout")
    p.add_argument("--today", help="override today's date (YYYY-MM-DD) for testing")
    args = p.parse_args(argv)

    try:
        with open(args.items, encoding="utf-8") as f:
            payload = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read items ({e})", file=sys.stderr)
        return 2

    if isinstance(payload, dict):
        items_raw = payload.get("items") or []
        profile = payload.get("profile") or {}
    else:
        items_raw = payload
        profile = {}

    if args.profile:
        try:
            with open(args.profile, encoding="utf-8") as f:
                profile = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"error: cannot read profile ({e})", file=sys.stderr)
            return 2

    if not isinstance(items_raw, list):
        print("error: items must be a list", file=sys.stderr)
        return 2

    brief = run(items_raw, profile, parse_date(args.today) if args.today else None)
    text = to_markdown(brief) if args.format == "md" else json.dumps(brief, indent=2)

    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
