#!/usr/bin/env python3
"""Build the OneAI dashboard: one page, every platform, personalized per person.

    python3 build_dashboard.py \
        --items items_gmail.json seed_items.json \
        --profiles profile.example.json profile.premed.json profile.founder.json \
        --out ../files/oneai-dashboard.html

Layout lives in dashboard/template.html, styling in dashboard/styles.css.
Every number on the page comes from a real engine run. Nothing is mocked.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date

try:
    import oneai_rank as R
except ModuleNotFoundError:                       # repo layout: ../engine/oneai_rank.py
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
    import oneai_rank as R

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TPL_DIR = next(
    (d for d in (os.path.join(HERE, "dashboard"), HERE, os.path.join(HERE, "..", "dashboard"))
     if os.path.exists(os.path.join(d, "template.html"))),
    os.path.join(HERE, "dashboard"),
)

SOURCE_META = [
    ("gmail", "Gmail"),
    ("outlook", "Outlook"),
    ("slack", "Slack"),
    ("discord", "Discord"),
    ("github", "GitHub"),
    ("linkedin", "LinkedIn"),
    ("handshake", "Handshake"),
    ("web", "Internship sites"),
]

EVENT_CATS = {"tech_talk", "info_session", "corporate_event", "career_fair",
              "hackathon", "club_meeting", "competition"}
OPP_CATS = {"internship", "new_grad_role", "research", "fellowship",
            "scholarship", "job_alert", "application_update"}


def load_template(tpl_dir: str, tpl_file: str | None = None,
                  css_file: str | None = None) -> tuple[str, str]:
    """Resolve the layout and stylesheet.

    Flat filenames win when given, because bundled app files are staged flat --
    a nested dashboard/ folder does not survive promotion.
    """
    tpl_path = tpl_file or os.path.join(tpl_dir, "template.html")
    css_path = css_file or os.path.join(tpl_dir, "styles.css")
    for path in (tpl_path, css_path):
        if not os.path.exists(path):
            print(f"error: missing {path}", file=sys.stderr)
            raise SystemExit(2)
    with open(tpl_path, encoding="utf-8") as f:
        tpl = f.read()
    with open(css_path, encoding="utf-8") as f:
        css = f.read()
    return tpl, css


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--profiles", nargs="+", required=True)
    ap.add_argument("--out", default="../files/oneai-dashboard.html")
    ap.add_argument("--template-dir", default=DEFAULT_TPL_DIR)
    ap.add_argument("--template", help="path to the layout HTML (overrides --template-dir)")
    ap.add_argument("--css", help="path to the stylesheet (overrides --template-dir)")
    ap.add_argument("--today")
    a = ap.parse_args()

    today = R.parse_date(a.today) if a.today else date.today()

    items, seen = [], set()
    for path in a.items:
        payload = json.load(open(path, encoding="utf-8"))
        batch = payload["items"] if isinstance(payload, dict) else payload
        for it in batch:
            key = it.get("id") or it.get("title")
            if key in seen:
                continue
            seen.add(key)
            items.append(it)

    personas = []
    for path in a.profiles:
        prof = json.load(open(path, encoding="utf-8"))
        brief = R.run(items, prof, today)
        personas.append({
            "id": prof.get("id") or os.path.basename(path).split(".")[1],
            "name": prof.get("name", "you"),
            "degree": prof.get("degree_level", ""),
            "school": prof.get("school", ""),
            "majors": ", ".join(prof.get("majors") or []),
            "about": prof.get("about", ""),
            "positives": list((prof.get("positive_keywords") or {}).keys()),
            "negatives": list((prof.get("negative_keywords") or {}).keys()),
            "blocks": list((prof.get("blocked_keywords") or {}).keys()),
            "brief": brief,
        })

    by_src: dict[str, int] = {}
    for it in items:
        s = it.get("source", "web")
        by_src[s] = by_src.get(s, 0) + 1

    sources = [{"id": sid, "label": label, "count": by_src.get(sid, 0),
                "status": "live" if sid == "gmail" else "seed"}
               for sid, label in SOURCE_META]

    tpl, css = load_template(a.template_dir, a.template, a.css)
    html = (tpl
            .replace("__STYLES__", css)
            .replace("__DATE__", today.isoformat())
            .replace("__TODAY__", today.isoformat())
            .replace("__EVENTS__", json.dumps(sorted(EVENT_CATS)))
            .replace("__OPPS__", json.dumps(sorted(OPP_CATS)))
            .replace("__DATA__", json.dumps({"personas": personas, "sources": sources},
                                            ensure_ascii=False).replace("</", "<\\/")))

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(html)

    print(json.dumps({"type": "generated_file", "path": os.path.abspath(a.out),
                      "name": os.path.basename(a.out)}))
    for p in personas:
        s = p["brief"]["stats"]
        print(f"  {p['name']:8s} surfaced={s['surfaced']:3d} suppressed={s['suppressed']:3d} "
              f"merged={s['duplicates_merged']:3d} noise={s['noise']:3d} of {s['raw_items']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
