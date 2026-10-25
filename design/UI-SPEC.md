# OneAI — UI spec for Figma

Direction: **warm paper, not dark neon.** Ink text on `#faf8f4`, one terracotta accent, sentence case
everywhere, no monospace except tiny counts, no gradients, hairline borders, shadows at 5% at most.
The whole interface is one column, 840px wide. If a screen needs a second column to work, it is wrong.

Import `figma-tokens.json` with Tokens Studio (or map to Figma Variables) before drawing anything.

## Frames to build

| Frame | Size | What it shows |
|---|---|---|
| `01 · Board` | 1440 × 1800 | header, person switch, platform chips, *Three things for today*, tabs, ranked rows |
| `02 · Handled` | 1440 × 1200 | Handled tab with two items struck back, Undo visible |
| `03 · Filtered out` | 1440 × 1200 | suppressed items with the reason pill and shadow score |
| `04 · Persona change` | 1440 × 1800 | Maya (pre-med): 3 items instead of 20, HackIllinois greyed as suppressed |
| `05 · Mobile` | 390 × 1100 | move cards stacked, actions wrap under the title |

## Type

| Use | Size / weight / colour |
|---|---|
| Item title | 15.5px · 550 · `ink` |
| Summary | 13.5px · 400 · `ink2`, max 2 lines |
| Meta line | 12.5px · 400 · `ink3` |
| Section head ("Three things for today") | 13px · 550 · `ink3` |
| Move card title | 15.5px · 550 · `ink`, underline on hover only |

## Components

**Header** — 60px tall, mark 26×26 with 8px radius in `accent` on white text `1`, wordmark 15px/600,
divider, note "your inbox stays read-only · this board is yours" in `ink3`. Right side: pill search
input (999px radius, 180px wide) and a `Reset board` ghost pill.

**Person switch** — sunken pill container (999px), three items: `Daniyal · Maya · Stefan`. Active item
is white card with a 17px circular avatar in `accent`, 8% shadow. Inactive avatar is `#e8e3d9`.

**Platform chips** — white pill, 1px `line`, 4px 11px padding, 12.5px `ink2`, 5px dot before the name:
`sage` for a live connector, `amber` at 75% for seed. Active chip gets `accent-soft` fill and `accent` border.

**Move card (the hero)** — white card, `card` radius 16, 1px `line`, 16px 18px padding, three columns:
verb pill (auto) · title + meta (`1fr`) · primary button (auto). Verb pill: 12.5px/600, `accent` text on
`accent-soft`, 5px 12px padding, and variants `rsvp` (amber) / `track` (sage) / `open` (sunken).
Primary button: 999px, `accent` fill, white 13px/550 text, `Apply now →`. Digital-action only one per card.
Hover: border `#ddd7cb`, shadow `hover`.

**Ranked row** — two columns, `1fr` + 104px actions. 18px vertical padding, 1px `line-soft` bottom.
Title / meta / summary / disclosure (`+ why this ranks here`) stacked; actions right-aligned: primary
pill, then `Done`, `Save`, `Not for me` ghost pills stacked.

**Tabs** — 13px, `ink3`, active gets `ink` text and a 2px `accent` underline; count in a 999px sunken pill.

**Empty state** — dashed 1px `line` on `card`, 44px padding, centred 13.5px `ink3`.
Copy: "That's the list. Nothing else needs you today."

## Copy deck

- `Three things for today`
- `Apply now` · `RSVP` · `Track` · `Open`
- `Open posting →` · `Open event →` · `Open email →` · `no link in source`
- `14d to apply` · `closes today` · `tomorrow`
- `Done` · `Save` · `Not for me` · `Undo`
- `Handled` · `Not for me` · `Filtered out` · `Today` · `Opportunities` · `Events`
- `That's the list. Nothing else needs you today.`

## Figma Make prompt (paste as-is)

> Build a single-column web dashboard called OneAI on a warm paper background (#faf8f4), max width 840px, centred.
> Typography is system sans; ink text #22201c, secondary #5c574e, meta #8d867a. One accent: terracotta #b4552f.
> No gradients, no neon, no monospace except tiny counts. Radii 16px for cards, 999px for chips and buttons.
>
> Top bar 60px: a 26px rounded square in terracotta with a white "1", the wordmark "OneAI", a grey note
> "your inbox stays read-only · this board is yours", a pill search field and a "Reset board" ghost pill.
> Below: a segmented pill switch labelled "Board for" with Daniyal (active), Maya, Stefan.
> Then a row of platform pills with a small coloured dot each — Gmail, Outlook, Slack, Discord, GitHub,
> LinkedIn, Handshake, Internship sites — sage dot for live data, amber for placeholder.
>
> Then a section titled "Three things for today" holding three cards. Each card is three columns:
> a terracotta pill reading "Apply now", a title plus a meta line (source, org, "14d to apply"),
> and a solid terracotta pill button "Open posting →". First card: "Databricks SWE Intern 2027 —
> applications just opened", meta "discord · Databricks · 14d to apply".
>
> Then underline tabs: Today 20, Opportunities 12, Events 6, Handled 0, Not for me 0, Filtered out 5.
> Then ranked rows: title 15.5px medium, a meta line, a two-line summary in grey, a small "+ why this
> ranks here" disclosure, and on the right a primary pill plus "Done", "Save", "Not for me" ghost pills.
> First row: "UROP: paid undergraduate research assistant — Human-Interaction lab — 12d to apply".
>
> Feel: calm, editorial, generous whitespace, like a well-set letter — not a startup dashboard.
