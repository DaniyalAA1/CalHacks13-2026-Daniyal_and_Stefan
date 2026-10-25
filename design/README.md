# Design

The OneAI board and mark, plus the tokens that keep design and code honest.

## Files

| File | What it is |
|---|---|
| `logo.svg` | Primary lockup: eight platform glyphs connected into a single monitor containing "OneAI". Use at 200px and up — README, Devpost, video intro, slides. |
| `mark.svg` | The monitor alone, `currentColor`, no wordmark. Use at 16–32px — app header, favicon, app icon. |
| `figma-tokens.json` | W3C design tokens (colour, type, spacing, radii). Import into Tokens Studio or map to Figma Variables. The same values are the CSS custom properties in `../dashboard/styles.css`. |
| `UI-SPEC.md` | Five frames with sizes, component inventory, copy deck, and the Figma Make prompt. |
| `oneai-board.png` | Render of the board at 1440px. |

## The mark

Eight sources on two sides — mail, chat, calendar, web on the left; code, terminal, work, people on the right — joined by hairlines into one monitor. The connectors sit at 32% opacity and the satellites at 50%, while the monitor and wordmark are full strength, so the eye reads the destination first. That is the product in one image: many scattered inputs, one screen, and the screen wins the hierarchy.

Two assets, on purpose:

- **Below 40px, satellites are noise.** The header uses `mark.svg` with the wordmark set as live text next to it, so it stays legible at 24px and reflows with the type.
- **Above 200px, the story matters.** Use `logo.svg` where there is room to explain what OneAI is.

## Direction

Warm paper, not dark neon. Ink text on `#faf8f4`, one terracotta accent `#b4552f` used only for actions,
sentence case everywhere, hairlines instead of shadows, one column of 840px.

## Workflow

1. Tokens change in `figma-tokens.json` → apply in Figma.
2. Same values pasted into `:root` in `dashboard/styles.css`.
3. Component specs in `UI-SPEC.md` are the contract both sides implement.

A mockup that drifts from the shipped UI is worse than no mockup.
