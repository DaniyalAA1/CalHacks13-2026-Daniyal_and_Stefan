
# OneAI

**Your whole information life on one screen — read-only, and ranked for you specifically.**

Students don't have an information problem anymore. They have a *relevance* problem. Internships, tech talks, info sessions, corporate events, hackathons, research openings and recruiting mail arrive across Gmail, Slack, Outlook, Discord, LinkedIn, Handshake and GitHub — and every one of those platforms is designed to make you check it, not to tell you whether it matters to *you*.

OneAI reads all of it, throws away what you can't act on, merges the same event arriving in four places, and ranks what's left against a profile of who you actually are.

## Submission links

| | |
|---|---|
| **CREAO agent ID** | `893e4d53-fcf1-4d65-a1b0-04322137aa35` |
| **Agent run share link** | https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912 |
| **Repository** | https://github.com/DaniyalAA1/CalHacks13-2026-Daniyal_and_Stefan |
| **Live dashboard** | `oneai-dashboard.html` (in repo `/dashboard` and in the run artifacts) |

## The problem, measured

The connected Gmail account holds **26,035 messages**. In the last 14 days, **114 items** arrived that were plausibly relevant. Of those:

- **5** you could not act on at all (PhD-only roles, expired deadlines, commission-only sales)
- **79** were real but irrelevant to this person
- **10** were duplicates of items already counted — the same event, arriving in two or three places
- **20** actually deserved attention

That's 114 things to open and judge, to find 20 worth reading. OneAI does the judging.

## What it does

1. **Reads every platform** — Gmail, GitHub, Slack and Outlook through CREAO connectors; Discord, LinkedIn, Handshake and internship sites through the same item schema.
2. **Filters before it scores** — you cannot be shown a PhD-only role, an expired deadline, or a commission-only sales job no matter how fresh or keyword-rich it is.
3. **Merges duplicates across platforms** — one event mentioned in Discord and Slack becomes one row, with a trust boost for the confirmation.
4. **Ranks against a profile of one person** — six weighted signals, and a plain-language reason line for every single decision, including the ones it suppressed.

## Why this is an AI-first product (CREAO track)

OneAI cannot exist as a rules engine. "Is this a paid undergrad research position open to freshmen in a lab I'd actually want?" is not a keyword query — it's an interpretation of an email written by a department administrator, a Slack message written in shorthand, and a GitHub issue title written by a bot.

The CREAO agent does the core work of the product on every run:

- resolves and runs the bundled ranking engine (not a chat answer — an actual pipeline)
- generates the person's profile from a plain-language self-description
- classifies each gathered item into a category, an audience, and a date
- produces the ranked dashboard as its output artifact

**Agent:** OneAI — Relevance Engine, v2.0.1, on agent.creao.ai.
**Run:** https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912

```
Gather (connectors, read-only)
   └─ Normalize → item schema (category, audience, deadline, sender trust)
        └─ HARD FILTERS ── expired · audience_mismatch · blocked_keyword · negative_interest
             └─ Cross-source duplicate merge
                  └─ Weighted score /100 → surfacing bar
                       └─ Dashboard (ranked, explained) + brief.json
```

### The design decision that matters

Filters run **before** scoring. Every suppressed item keeps a *shadow score* — what it would have ranked if you were eligible. In the recorded run, the graduate-only IonQ quantum internship scored **58** in shadow, and the PhD-only theory REU scored **35**. A conventional feed ranks those on freshness and keywords and puts them near the top. OneAI cuts them first, then shows you the shadow score so you can see the bullet you dodged.

### Scoring rubric

| Signal | Max | What it measures |
|---|---|---|
| Interest | 30 | whole-phrase keyword match against your stated interests, minus your dislikes |
| Value | 20 | how directly this advances a career (internship 20, research 17, mass job alert capped at 8) |
| Urgency | 20 | distance to the nearest deadline or event |
| Freshness | 10 | how recently it arrived |
| Trust | 10 | platform + sender reliability; +1.5 when a second platform confirms it |
| Career | 10 | hiring, referral, mentorship, freshman-eligible, paid |

## The proof that it's personalized

The same 114 items, ranked for two different students, produce opposite verdicts:

| Item | CS + Philosophy freshman | Pre-med sophomore |
|---|---|---|
| UROP paid research assistant (HCI lab) | **#1 — 86, "Apply"** | **#1 — 86, "Apply"** |
| HackIllinois 2027 (apps close Nov 1) | **#3 — 82.3, "Apply today"** | **hard-suppressed** — `negative_interest` |
| Cal Hacks 13.0 opening ceremony | surfaced, top 10 | **hard-suppressed** — `negative_interest` |
| FAFSA 2027–28 | not surfaced | surfaced — "Read" |
| PhD-only theory REU | suppressed — `audience_mismatch` (shadow 35) | suppressed — `audience_mismatch` |

Same data. Same engine. Same day. **20 items surfaced for one, 3 for the other.** That's what "personalized" means here — not a different colour scheme, a different answer.

## Read-only by design

OneAI has no send, reply, archive, delete, or label-modify capability, and the agent's procedure forbids those calls explicitly. The header of every dashboard says so.

This is a product decision, not a limitation. An assistant with write access to your inbox is a liability you have to supervise; an assistant that reads everything and decides what deserves your attention is one you can leave running. The hardest part of information overload is judgment, and judgment is what we automated — not errands.

## Honest limitations

- **Gmail and GitHub are live** in the recorded run (100 and 1 items). **Slack and Outlook are not yet authorized** in that workspace, so their rows come from labelled seed fixtures. Every seed row and the dashboard footer say `seed` — nothing is presented as a live message.
- Classification is deterministic and rule-based today. It handles the traffic we tested well; a resume-shaped PDF or a screenshot-only flyer would need the vision pass we haven't built.
- The profile is keywords, not a learned preference model. Thumbs-up/down feedback on rows is designed but not wired.

## Running it

**As an agent:** open OneAI — Relevance Engine in CREAO, describe yourself in `about_you`, pick sources, set `lookback_days`, choose Dashboard output. It returns `oneai-dashboard.html` plus `brief.json`.

**Locally:**
```bash
python3 ingest_gmail.py --in raw-gmail.json --out items_gmail.json
python3 oneai_rank.py --items items_gmail.json --profile profile.json --format md
python3 build_dashboard.py --items items_gmail.json seed.json \
  --profiles profile.example.json profile.premed.json profile.founder.json \
  --template oneai-dashboard-template.html --css oneai-dashboard-styles.css \
  --out oneai-dashboard.html
python3 tests_oneai.py     # 21 tests, all passing
```

## Tracks submitted

- **Creao AI — Best AI-First Disruptor.** The agent performs the core relevance work; the product is unbuildable without it.
- **Microsoft — Built for the Real World.** Not a demo concept: it ran on a real 26k-message inbox and found a real NVIDIA application that needed follow-up.
- **Cal Hacks — Best People-First Social Impact.** Attention is the resource being spent. The dashboard is ranked, finite, and declares what it hid, rather than infinite and designed to keep you scrolling.
- **MLH — Commit Fellowship.** A tool every student needs, built by two people with an agent stack.

## What's next

Authorize the remaining connectors (Slack, Outlook, Discord via bot, LinkedIn, Handshake), add thumbs-up/down that rewrites the profile weights, and ship the digest email that summarizes the day's surfaced items in five lines.
