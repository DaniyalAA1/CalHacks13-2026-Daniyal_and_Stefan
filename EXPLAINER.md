# OneAI — everything you need to be able to explain

Read this once before you record. If you can say sections 1, 3 and 5 out loud without notes, you're fine.

---

## 1. The 60-second version

> OneAI is one board that replaces eight inboxes.
>
> It reads Gmail, Slack, Outlook, GitHub, Discord, LinkedIn, Handshake and internship sites, throws away everything you can't act on, merges the same event arriving in several places, ranks what's left against who you actually are, and puts the next three things you should do at the top — with the link to do them.
>
> It ran on my real inbox: 114 items in fourteen days, 20 worth acting on.

The line to remember: **it's not a feed, it's a decision.** Every other tool shows you more. OneAI shows you less, and explains what it refused to show.

---

## 2. What you are submitting to

Cal Hacks 13.0, deadline **Sunday Oct 25, 9:00 AM PST**, on Devpost, with your teammate attached.

### CREAO track — three separate prizes, one agent

| Prize | Amount | What judges want |
|---|---|---|
| Best AI-First Disruptor | $2,500 | A product that could not exist without AI at its core |
| Best One-Person Company | $1,500 | One founder plus an agent stack running like a full team |
| Best Team Empowerment | $1,000 | AI that makes people work better together |

All three also get **CREAO Launchpad**: a year of Pro Max, mentorship, meet-and-greet, demo opportunities, and interview opportunities with CREAO.

**Hard requirements, from the CREAO announcement:**
1. At least one CREAO agent, built on agent.creao.ai, does the **core work** of the project.
2. The **agent ID** goes in your Devpost README. → `893e4d53-fcf1-4d65-a1b0-04322137aa35`
3. A **run share link** goes in your Devpost README. → https://agent.creao.ai/share/754261b437da072d9a5fd144ffd56912
4. **Select the CREAO track** when you submit. ← you must tick this, it is a checkbox

Requirement 1 is the one that gets argued about. Your answer: the agent is not a chat wrapper around a script. On every run it generates the person's profile from a plain-language description, classifies each gathered item, runs the filter→merge→rank pipeline, and produces the board as its output artifact. Delete the circuit breaker and there is no product.

### Figma track — two prizes

| Prize | Award |
|---|---|
| Best Figma Workflow Hack | Amazon gift cards + a session with Figma's Early Career Recruiting Team |
| Figma Most Creative | $1,000 cash |

The listed criterion is the title: they want a **workflow**, not a screenshot of a mockup. What you have:

1. **A Figma file:** https://www.figma.com/make/blXMgN7puiIppjvaYbwuKW/OneAI-Opportunity-Board
2. **A design spec** (`design/UI-SPEC.md`): five frames, component inventory in pixels, copy deck, and the exact prompt the design was generated from. That's the "workflow" artifact.
3. **Design tokens** (`design/figma-tokens.json`): colour, type, spacing, radii in W3C token format — the same values that are the CSS variables in `dashboard/styles.css`.

**Say this, not more:** "We designed it in Figma from a written component spec, and the palette ships as design tokens that the CSS consumes. One token file drives the design and the code, so they can't drift." Do **not** claim the app was exported from Figma — it wasn't, and a Figma engineer would catch it in ten seconds.

### Also worth ticking

- **Microsoft — Built for the Real World.** Surface laptop each, an FDE tech-talk slot, and 1:1 mentorship. Judged purely on whether a real person could use it. Yours ran on a real inbox.
- **Cal Hacks — Best People-First Social Impact.** Attention is the resource being spent.
- **Cal Hacks — Best Beginner Hack.** Only if both of you are first-time hackers. Check the rule before claiming it.
- **MLH — Commit Fellowship.** Free to enter, needs opting in plus a supplemental form, judged after the event.

---

## 3. What the product does, in use

You open one page. Top to bottom:

**Three things for today.** Not a list — instructions. `Apply now · Databricks SWE Intern 2027 · discord · 14d to apply · [Open posting →]`. Each card is one verb, one item, one link.

**The platform row.** Eight sources with live counts and a dot: green means the connector is live, amber means the connector isn't authorized yet and the rows are labelled seed fixtures.

**Six tabs.** Today, Opportunities, Events, Handled, Not for me, Filtered out.

**The ranked rows.** Each with its title as a link, org, source, a countdown ("12d to apply", "tomorrow"), a two-line summary, and a disclosure: *why this ranks here · 88*.

**Per-row actions.** Done sends it to Handled (with Undo). Save pins it to the top. Not for me hides it and remembers. All three persist in the browser, so the board gets shorter as you work it.

**Filtered out.** Every item the engine refused to rank, with its reason (`audience_mismatch`, `expired`, `negative_interest`, `blocked_keyword`) and its *shadow score* — what it would have ranked if you were eligible.

**Personas.** Daniyal (CS + Philosophy freshman), Maya (pre-med sophomore), Stefan (founder). Same 114 items, three different answers.

---

## 4. How it works, level by level

### Level 1 — Connectors (read-only)

The CREAO agent calls Gmail, Slack, Outlook and GitHub through connectors using only read/list/search functions. It cannot send, reply, archive, delete or label. That is enforced in the agent's own procedure, not just by convention.

Gmail is live. GitHub is live. Slack and Outlook were not authorized in the recorded run, so those rows come from bundled fixtures and are labelled `seed` on the row and in the footer.

### Level 2 — Normalization

Every raw thing becomes the same shape:

```
id, source, title, org, summary, url, category, audience[],
deadline, event_date, posted_at, tags[], trust
```

- `category` is one of 18 controlled values (internship, research, tech_talk, application_update, job_alert, …).
- `audience` is who it's for (freshman … phd, or any). This is what makes eligibility filtering possible at all.
- `trust` is 0–10, set per sender: a recruiter's direct mail scores 9, a LinkedIn job-alert blast scores 3.
- Every Gmail row carries a deep link to the actual message, which is what makes "Apply" clickable.

### Level 3 — Hard filters (before anything is scored)

Four rules, applied in order. An item that trips one is gone:

| Rule | What it catches |
|---|---|
| `audience_mismatch` | open only to masters/PhD students — you're a freshman |
| `expired` | deadline or event already passed |
| `blocked_keyword` | topics you've hard-blocked (crypto, gambling) |
| `negative_interest` | you told it you don't want this (commission-only sales, unpaid roles) |

**This ordering is the whole design argument.** In the recorded run, a graduate-only quantum internship scored **58 in shadow** — fresh, paid, AI-related, exactly what a keyword feed promotes to the top of your morning. OneAI cut it before it was ever ranked. A tool that scores first and apologizes later has already wasted your attention.

### Level 4 — Cross-source merge

The same event arriving in Discord and Slack becomes one row. Titles are compared by token similarity (≥0.74, or ≥0.55 when the org matches), the richest version of each field is kept, and the merged row gets a trust bonus for being confirmed in two places.

### Level 5 — Scoring, out of 100

| Signal | Max | Measures |
|---|---|---|
| Interest | 30 | whole-phrase match against your stated interests, minus your dislikes |
| Value | 20 | how directly it advances a career — internship 20, research 17, a mass job alert capped at 8 |
| Urgency | 20 | distance to the nearest deadline or event |
| Freshness | 10 | how recently it arrived |
| Trust | 10 | platform + sender reliability, +1.5 when a second platform confirms it |
| Career | 10 | hiring, referral, mentorship, freshman-eligible, paid |

Anything under **45** doesn't surface. That's why 79 of 114 items land "below the bar" rather than in your face.

**Why a job alert is capped at 8:** our first version let LinkedIn job alerts outrank a direct recruiter email, because "intern" matched and both were fresh. A job alert is a lead, not an invitation, and the score now says so.

### Level 6 — The board

One self-contained HTML file. No framework, no server, no database. The browser holds your Done/Save/Not-for-me marks in `localStorage`. It renders in about 200 lines of vanilla JavaScript.

### Level 7 — Design

Warm paper `#faf8f4`, ink text `#22201c`, one terracotta accent `#b4552f` used only for actions, sentence case, hairlines instead of shadows, one 840px column. Every colour and size is a token in `design/figma-tokens.json`, and the same values are the CSS variables at the top of `dashboard/styles.css`.

---

## 5. The demo, concretely

**What to open:** `demo/oneai-dashboard-demo.html` in the repo — or the live one at `files/oneai-dashboard.html` on your machine. Single file, double-click, no setup.

**The 30-second path through it:**

1. Land on it. Read the three cards out loud — the first is Databricks, `Apply now`, `14d to apply`.
2. Click the disclosure on a row: *why this ranks here* → six numbers that add to the score.
3. Switch persona to **Maya**. Her list drops from 20 to 4, and HackIllinois — your #3 — is gone. Open **Filtered out** and it's sitting there with `negative_interest` and a shadow score.
4. Hit **Done** on a row. It moves to Handled, the counter updates, the queue shortens.
5. Open **Filtered out** and point at the graduate-only quantum internship: shadow score 58, cut for `audience_mismatch`.

That's the whole pitch: same data, different person, different answer — and it shows you what it hid.

**What the demo is not:** it is not a live scrape during the video. The agent takes about two minutes to run 114 items. Show the recorded run page and the board, and say so if asked.

---

## 6. Vocabulary you'll be asked about

- **Connector** — CREAO's read/write integration to a platform (Gmail, Slack, GitHub). Ours only reads.
- **Agent** — the CREAO program that runs the pipeline and produces the board.
- **Run** — one execution of the agent with your inputs; the share link points at one.
- **Taste profile** — the JSON of your interests, dislikes and hard blocks that every score is measured against.
- **Hard filter** — a rule that removes an item before any scoring happens.
- **Shadow score** — the score a suppressed item would have earned. The receipt for the decision.
- **Surfacing bar** — the 45-point threshold below which an item stays out of your way.
- **Design tokens** — named values (colour, spacing, radius) shared between Figma and code.
- **Seed data** — bundled fixtures standing in for a platform whose connector isn't authorized, always labelled.

---

## 7. The questions you will actually get

**"Isn't this just a filter?"**
A filter needs a query you already know. You don't know a Siebel corporate event is relevant to you until you know it exists. This runs the judgment pass on items you never knew to search for, and shows its reasoning.

**"What's actually live?"**
Gmail and GitHub, live, in the recorded run — 100 items and 1. Slack and Outlook weren't authorized in that workspace, so those rows are labelled seed. Say it before they ask; it's the difference between a demo and a lie.

**"Why is it read-only?"**
The inbox connection is read-only, so nothing you do on the board can touch a real message and the agent can't act inside someone else's system. The board itself is fully interactive. Automation handles reading; acting stays with you.

**"How do you know the ranking is right?"**
We don't yet, and that's the honest answer. What we can defend is the ordering of operations: it never ranks something you're ineligible for, which is the failure mode of every keyword feed. Next step is learning from Done/Save/Not-for-me instead of static weights.

**"Why did you build this?"**
Because I opened 114 emails in two weeks to find 20 that mattered, and I could not tell you which 94 were the waste until I'd read them.

---

## 8. What's left, and who does it

| Task | Who |
|---|---|
| Record the 2:40 video from the demo board | you |
| Paste description, upload image + video on Devpost | you |
| Tick the tracks, attach your teammate, submit before 9:00 AM PST | you |
| Re-run the CREAO agent so the share link shows the action board (current run predates it) | you, ~2 min |
| Everything else — code, repo, agent, README, docs, logo, images | done |
