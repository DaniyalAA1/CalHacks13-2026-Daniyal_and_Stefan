
# OneAI

<img src="design/logo.svg" width="300" alt="OneAI — every scattered platform feeding one screen">

**Your whole information life on one screen — ranked for you, with the next three moves and the link to make them.**

Students don't have an information problem anymore. They have a *relevance* problem. Internships, tech talks, info sessions, corporate events, hackathons, research openings and recruiting mail arrive across Gmail, Slack, Outlook, Discord, LinkedIn, Handshake and GitHub — and every one of those platforms is designed to make you check it, not to tell you whether it matters to *you*.

OneAI reads all of it, throws away what you can't act on, merges the same event arriving in four places, and ranks what's left against a profile of who you actually are.

## Submission links

| | |
|---|---|
| **CREAO agent ID** | `893e4d53-fcf1-4d65-a1b0-04322137aa35` |
| **Agent run share link** | https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912 |
| **Repository** | https://github.com/DaniyalAA1/CalHacks13-2026-Daniyal_and_Stefan |
| **Demo dashboard** | `demo/oneai-dashboard-demo.html` — a seed-data render you can open without anyone's inbox |
| **Figma design** | https://www.figma.com/make/blXMgN7puiIppjvaYbwuKW/OneAI-Opportunity-Board?p=f&t=U6dMxqOOT0a012Z1-0 (Figma Make) |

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
4. **Ranks against a profile of one person** — six weighted signals, and a plain-language reason line for every decision, including the ones it suppressed.
5. **Tells you the next three moves** — the top of the board is not a list, it's an instruction: `APPLY NOW · Databricks SWE Intern 2027 · 14d to apply · Apply →`, with the real posting link on the button. A Discord ping that a role opened becomes a click.

### The board is yours, the inbox is not

Read-only applies to your mail, not to your attention. On the board you can:

- **Done** — the item leaves the queue and lands in Handled, with Undo
- **Save** — pins to the top of the queue and adds weight (it's the strongest signal you can give without writing a rule)
- **Not for me** — removes it and remembers the decision on this browser
- **j / k / enter / x / s** — move, open the posting, mark done, save, without touching the mouse

Choices persist in `localStorage`. OneAI still never sends, replies, archives, labels, or edits anything in Gmail, Slack, Outlook or GitHub — there is no write path to those platforms in the code.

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

OneAI has no send, reply, archive, delete, or label-modify capability, and the agent's procedure forbids those calls explicitly.

The distinction matters: the **inbox connection** is read-only, so nothing you do on the board can touch a real message, and nothing the agent does can act on your behalf inside someone else's system. The **board itself** is fully interactive — that's where you spend the ten seconds deciding what to do, and the decision is yours, not the agent's.

This is a product decision, not a limitation. An assistant with write access to your inbox is a liability you have to supervise; an assistant that reads everything and decides what deserves your attention is one you can leave running. The hardest part of information overload is judgment, and judgment is what we automated — not errands.

## Honest limitations

- **Gmail and GitHub are live** in the recorded run (100 and 1 items). **Slack and Outlook are not yet authorized** in that workspace, so their rows come from labelled seed fixtures. Every seed row and the dashboard footer say `seed` — nothing is presented as a live message.
- Classification is deterministic and rule-based today. It handles the traffic we tested well; a resume-shaped PDF or a screenshot-only flyer would need the vision pass we haven't built.
- The profile is keywords, not a learned preference model. Done / Save / Not-for-me stay in the browser and re-rank the view, but they don't yet rewrite the stored profile weights across devices.
- Action links are only as good as the source. Gmail rows deep-link to the thread; Discord, Slack and Outlook rows use whatever URL the message carried, and say `no link in source` when it carried none.

## Running it

**As an agent:** open OneAI — Relevance Engine in CREAO, describe yourself in `about_you`, pick sources, set `lookback_days`, choose Dashboard output. It returns `oneai-dashboard.html` plus `brief.json`.

**Locally:**
```bash
./run.sh                        # tests, ranks the fixture inbox, builds the dashboard
./run.sh fixtures/items.json    # or point it at your own items
```
`run.sh` runs the 21-test suite, ranks the items, writes `brief.md`, then composes
`oneai-dashboard.html`. Individual steps:

```bash
cd engine && python3 tests_oneai.py                       # 21 tests
python3 engine/oneai_rank.py --items fixtures/demo_items.json \
  --profile profiles/profile.example.json --format md
python3 dashboard/build_dashboard.py --items fixtures/demo_items.json \
  --profiles profiles/profile.example.json profiles/profile.premed.json profiles/profile.founder.json \
  --template dashboard/template.html --css dashboard/styles.css --out oneai-dashboard.html
```

## Repository layout

```
engine/
  oneai_rank.py        hard filters -> duplicate merge -> 6-signal score -> brief
  ingest_gmail.py      Gmail -> items (category, audience, dates, sender trust)
  tests_oneai.py       21 tests: filters, merge semantics, whole-word matching
dashboard/
  build_dashboard.py   composes one page from real engine output, one brief per persona
  template.html        platform rail, ranked feed, context column, keyboard nav
  styles.css           editorial dark theme, one accent, tabular numerals
profiles/              CS+Phil freshman · pre-med sophomore · founder
fixtures/              21-item seed inbox + seed rows for unconnected platforms
demo/                  rendered seed dashboard (no personal inbox content)
run.sh                 reproduce everything in one command
```

## Design

The interface is one column, warm paper instead of dark neon, sentence case instead of shouting, and exactly one accent colour used only for actions. That was a deliberate second pass — the first version looked like every generated dashboard this year.

The palette, type scale, radii and spacing live in `design/figma-tokens.json` as W3C design tokens. Those same values are the CSS variables at the top of `dashboard/styles.css`, so the design file and the shipped UI share one source of truth rather than drifting apart.

- **Logo:** `design/logo.svg` — eight platform glyphs (mail, chat, calendar, web, code, terminal, work, people) connected by thin curves into a single monitor holding the wordmark. Deliberately one monitor: the whole pitch is that scattered inputs become one screen. `design/mark.svg` is the monitor alone, used at 24px in the app header and as the favicon, where satellites would turn to mush.
- **Figma file (Figma Make):** https://www.figma.com/make/blXMgN7puiIppjvaYbwuKW/OneAI-%E2%80%94-Board?p=f&t=U6dMxqOOT0a012Z1-0 — a design exploration with sample items, used to settle the visual language. The shipped board with real ranking is `demo/oneai-dashboard-demo.html`. If the Figma link prompts for a sign-in, `files/oneai-figma-board.png` is the rendered design.
- **Figma frames, components and copy deck:** `design/UI-SPEC.md` — five frames (board, handled, filtered out, persona change, mobile), component specs in pixels, and the prompt the design was generated from.

## Tracks submitted

- **Creao AI — Best AI-First Disruptor.** The agent performs the core relevance work; the product is unbuildable without it.
- **Microsoft — Built for the Real World.** Not a demo concept: it ran on a real 26k-message inbox and found a real NVIDIA application that needed follow-up.
- **Cal Hacks — Best People-First Social Impact.** Attention is the resource being spent. The dashboard is ranked, finite, and declares what it hid, rather than infinite and designed to keep you scrolling.
- **MLH — Commit Fellowship.** A tool every student needs, built by two people with an agent stack.
- **Figma — Best Figma Workflow Hack / Most Creative.** The UI was designed in Figma Make from a written spec, and the palette and type scale ship as design tokens (`design/figma-tokens.json`) consumed directly by the CSS. Design tokens → Figma → code, not a mockup sitting next to an unrelated app.

## What's next

Authorize the remaining connectors (Slack, Outlook, Discord via bot, LinkedIn, Handshake), add thumbs-up/down that rewrites the profile weights, and ship the digest email that summarizes the day's surfaced items in five lines.
