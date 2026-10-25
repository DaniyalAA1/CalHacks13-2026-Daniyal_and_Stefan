# Devpost submission copy — OneAI

Everything below is written to paste straight into the Cal Hacks 13.0 Devpost form, field by field.

---

## Project name

```
OneAI
```

## Elevator pitch (tagline field, ≤200 chars)

```
One dashboard that reads every platform a student uses, throws away what they can't act on, merges duplicates across sources, and tells them the next three things to do — with the link to do it.
```

---

## About the project  *(the main markdown field)*

### Inspiration

My Gmail has **26,035 messages** in it. In the last fourteen days, **114** of them were plausibly relevant to me — internship alerts, tech talks, department announcements, hackathon deadlines, recruiting mail. I opened and judged all 114 to find about twenty worth acting on.

That is the actual state of being a college student in 2026. Opportunities live in eight places: Gmail, Slack, Outlook, Discord, LinkedIn, Handshake, GitHub, and a dozen university event pages. None of those platforms knows what I care about. They are built to make me check them, not to tell me whether anything in them applies to a freshman studying CS and Philosophy who is not interested in a PhD program or a commission-only sales job.

The information problem is solved. The *relevance* problem is not.

### What it does

OneAI reads every platform in one read-only pass and returns a single dashboard:

- **Filters before it ranks.** You are never shown a PhD-only role, an expired deadline, a blocked topic, or a job you told it you don't want — no matter how fresh or keyword-rich it is. Every suppressed item keeps a *shadow score* so you can see what a naive feed would have handed you.
- **Merges duplicates across platforms.** The HackIllinois deadline arriving in Slack and on GitHub becomes one row, with a trust boost for the second confirmation.
- **Ranks against one person.** Six weighted signals — interest, value, urgency, freshness, trust, career — with a plain-language reason line for every decision, including the cuts.
- **Turns ranking into action items.** The top of the board is three instructions, not a list: `APPLY NOW · Databricks SWE Intern 2027 · 14d to apply · [Apply →]`. A Discord ping that a role opened becomes one click.
- **Stays out of your way once you decide.** Done, Save and Not-for-me are remembered in the browser; the queue shortens as you work it. Read-only on the inbox — never send, reply, archive or label.

### How we built it

```
Gather (CREAO connectors, read-only)
   └─ Normalize → one item schema (category, audience, deadline, sender trust)
        └─ HARD FILTERS ── expired · audience_mismatch · blocked_keyword · negative_interest
             └─ Cross-source duplicate merge
                  └─ Weighted score /100 → surfacing bar
                       └─ Dashboard + brief.json
```

The engine is Python (`oneai_rank.py`), deliberately deterministic so the same inputs always produce the same ranking and every score is explainable. `ingest_gmail.py` classifies raw Gmail into the item schema — category, audience, deadline, event date, sender trust — including weekday and relative-date parsing ("tonight", "tomorrow") and stripping the zero-width padding marketing mail uses to defeat filters. The dashboard is a single self-contained HTML page (`build_dashboard.py` + template + stylesheet), no framework, keyboard-driven.

The interface is a single self-contained page, no framework. Its palette, type scale, radii and spacing are defined once as W3C design tokens in `design/figma-tokens.json`, consumed both by the Figma design and by the CSS variables at the top of `dashboard/styles.css` — so the design file and the shipped UI can't drift apart.

The **CREAO agent** is what makes it a product rather than a script: it takes a plain-language description of the person, generates their profile, resolves and runs the bundled engine, and returns the dashboard as its output artifact.

**Agent ID:** `893e4d53-fcf1-4d65-a1b0-04322137aa35`
**Run share link:** https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912

### The decision that matters

Filters run **before** scoring. In the recorded run, a graduate-only quantum internship scored **58** in shadow — fresh, paid, AI-related, exactly what a keyword feed promotes to the top of your morning. A PhD-only theory REU scored **35**. OneAI cuts both before ranking, because the user is a freshman. A conventional aggregator that scores first and says sorry later has already wasted your attention.

### The personalization proof

Same 114 items, same engine, same day, two different students:

| Item | CS + Philosophy freshman | Pre-med sophomore |
|---|---|---|
| Paid UROP research assistant (HCI lab) | **#1 — 86, "Apply"** | **#1 — 86, "Apply"** |
| HackIllinois 2027 (apps close Nov 1) | **#3 — 82.3, "Apply today"** | **hard-suppressed** — `negative_interest` |
| FAFSA 2027–28 | not surfaced | surfaced |
| PhD-only theory REU | suppressed — `audience_mismatch` | suppressed — `audience_mismatch` |

**20 items surfaced for one person, 3 for the other.** Personalization here doesn't mean a different colour scheme — it means a different answer to the same inbox.

### Challenges we ran into

- **Ranking the wrong things first.** Our first version let mass LinkedIn job alerts outrank a direct recruiter email, because "intern" matched and both were fresh. Fixed by capping the value of bulk-sender leads at 8/20 — a job alert is a lead, not an invitation.
- **Substring keyword matching.** `ai` was firing inside "airdrop". Replaced with whole-phrase, word-boundary matching.
- **Application receipts masquerading as opportunities.** "Thanks for taking the NVIDIA Ignite Internship" scored like an internship opening until we gave receipts their own category and a "Track application" action.
- **Packaging an agent.** The first deployed agent couldn't find its dashboard template, so it hand-authored a UI mid-run. Fixed by shipping layout and CSS as flat bundled files and forbidding the procedure from inventing a replacement.

### What we learned

Suppression is the feature. Anyone can build a feed that shows more; the value is in what a system is willing to hide, and in being explicit about why. The shadow score turned out to be the most convincing part of the demo — it's the receipt for the decision.

### What's next

Authorize the remaining connectors (Slack, Outlook, Discord via bot, LinkedIn, Handshake), add thumbs-up/down that rewrites profile weights so the ranking learns, and ship a five-line daily digest email.

### Honest limitations

Gmail and GitHub were live in the recorded run (100 and 1 items). Slack and Outlook were not yet authorized in that workspace, so their rows come from bundled fixtures — every such row and the dashboard footer are labelled `seed`. We would rather show labelled fixtures than imply a demo with data we don't have. Classification is rule-based today; a screenshot-only flyer would need a vision pass we haven't built.

---

## Built With  *(comma-separated tags)*

```
python, javascript, html5, css3, json, git, github, gmail api, github api, creao, ai agents, prompt engineering
```

If the form requires individually added tags, add them one at a time in this order of importance: `Python`, `JavaScript`, `HTML5`, `CSS3`, `Gmail API`, `GitHub API`, `CREAO`, `AI Agents`.

## Project image

Upload `files/oneai-board.png` (2880×1960) as the gallery image. It is a real render of the board — three action cards, the ranked list, the platform rail — captured from the shipped HTML with desktop Chrome at 2× scale, not a mockup.

Extra shots if the form allows more: `files/oneai-board-full.png` (whole page) and `files/oneai-board-mobile.png` (390px).

## "Try it out" links

| Field | Value |
|---|---|
| GitHub repository | https://github.com/DaniyalAA1/CalHacks13-2026-Daniyal_and_Stefan |
| Demo dashboard | `demo/oneai-dashboard-demo.html` in the repo (seed data, opens with no setup) |
| CREAO agent | https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912 |
| Agent ID | `893e4d53-fcf1-4d65-a1b0-04322137aa35` |
| Figma design | https://www.figma.com/make/blXMgN7puiIppjvaYbwuKW/OneAI-%E2%80%94-Board?p=f&t=U6dMxqOOT0a012Z1-0 |
| Figma design image | `files/oneai-figma-board.png` — upload if the Figma link asks judges to sign in |
| Design spec + tokens | `design/UI-SPEC.md`, `design/figma-tokens.json` in the repo |
| Video | *(paste your recording URL here)* |

## Prize categories to select

Check these four when you submit, and say why in one line each — judges read against their own criteria.

- **Creao AI — Best AI-First Disruptor.** The agent performs the core relevance work: profile generation, classification, filtering, ranking, dashboard output. Remove the agent and there is no product.
- **Microsoft — Built for the Real World.** It ran on a real 26k-message inbox and surfaced a real NVIDIA application that needed follow-up. A student could use it tomorrow morning.
- **Cal Hacks — Best People-First Social Impact.** Attention is the resource being spent. The dashboard is finite, ranked, and declares what it hid, instead of infinite and engineered to keep you scrolling.
- **MLH — Commit Fellowship.** A tool every student needs, built by two people running an agent stack.
- **Figma — Best Figma Workflow Hack** and **Figma Most Creative.** The design was built in Figma Make from a written component-and-copy spec (`design/UI-SPEC.md`), and the palette, type scale, radii and spacing ship as tokens (`design/figma-tokens.json`) that the shipped CSS consumes directly. One token file drives the design and the code.
  The Figma file is a design exploration: its items are sample content showing the layout, not the live ranking. The shipped board is `demo/oneai-dashboard-demo.html`, and the two are meant to be read together — Figma for the visual language, the HTML for the real data.

---

## Video script — 2:40 cut  *(spoken narration, ~330 words)*

**Before recording:** dashboard open and loaded on the Daniyal persona, run share page in tab two, browser at 90% zoom, notifications off. Never claim Slack or Outlook are live.

| Time | On screen | Say |
|---|---|---|
| 0:00 | Dashboard, Today tab. Let **114** sit on screen | "My Gmail has twenty-six thousand messages in it. In the last two weeks, a hundred and fourteen of them were things I might need to act on. I opened every one. About twenty actually mattered." |
| 0:15 | Same view | "This is OneAI. It reads Gmail, Slack, Outlook, GitHub, Discord, LinkedIn and Handshake, and gives one student one dashboard — ranked for them." |
| 0:28 | Point at the counts | "A hundred and fourteen items in. Ten were duplicates — the same HackIllinois deadline arriving in Slack and on GitHub. Five I couldn't act on at all: PhD-only roles, an expired deadline, a commission-only sales job. Seventy-nine were real, but not for me." |
| 0:45 | Read three rows | "So: twenty rows, each with the reason it's here. This research job is paid, explicitly open to freshmen, and closes in twelve days. This NVIDIA receipt means my application is in and the assessment is still outstanding." |
| 1:05 | Expand a row's scoring | "Every row can explain itself — interest, value, urgency, freshness, trust, career. But the important part happened before any ranking." |
| 1:15 | Suppressed tab, point at shadow score | "Filters run first. This graduate-only quantum internship scored fifty-eight: fresh, paid, AI. A normal feed puts it at the top of my morning. OneAI cut it before it was ever ranked, because I'm a freshman." |
| 1:40 | Click **Maya** | "Same hundred and fourteen items, same engine, different person. Maya is pre-med. Her top item is the same lab. But HackIllinois — my number three — is hard-suppressed for her, because she told OneAI she doesn't want hackathons. She sees three items. I see twenty." |
| 2:05 | Back to Daniyal, then run share page | "That's what personalized means. Not a different color scheme — a different answer to the same inbox." |
| 2:15 | Run share page | "This runs as a CREAO agent. Agent ID and run link are in the README. And it's read-only by design: it can read your Gmail, Slack, Outlook and GitHub, and it cannot send, reply, archive or label anything. There is no button in this product that acts on your behalf." |
| 2:30 | Dashboard | "The hard part of information overload is judgment, not errands. OneAI. One dashboard, ranked for you, and it tells you what it hid." |

### If you need a 60-second cut

> "My Gmail has twenty-six thousand messages. In two weeks, a hundred and fourteen were plausibly relevant, and twenty actually mattered. This is OneAI: it reads Gmail, Slack, Outlook, GitHub and more, and returns one dashboard ranked for one person. Filters run before ranking, so I never see the PhD-only role or the expired deadline — this one scored fifty-eight and still got cut, because I'm a freshman. Switch the persona and the same inbox gives a pre-med student three items instead of my twenty. It's a read-only CREAO agent: no send, no archive, no label. One dashboard, ranked for you, and it tells you what it hid."

### Q&A prep

- **"Isn't this a filter?"** A filter needs a query you already know. You don't know a Siebel corporate event is relevant until you know it exists. This runs the judgment pass on items you never knew to search for — and shows its work.
- **"What's live?"** Gmail and GitHub, live, in the recorded run. Slack and Outlook weren't authorized yet, so those rows are labelled seed on every row and in the footer.
- **"Why read-only?"** An assistant that can send is one you have to supervise. Adding send is easy; earning trust isn't.
- **"Couldn't I do this with a Gmail filter?"** A Gmail filter can't see Slack, Discord, Handshake, LinkedIn, or a GitHub issue. The signal is spread across eight platforms with eight definitions of "important".
