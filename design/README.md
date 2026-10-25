# Design

The OneAI board, in Figma, plus the tokens that keep it and the code honest.

## Files

| File | What it is |
|---|---|
| `figma-tokens.json` | W3C design tokens (colour, type, spacing, radii). Import into Tokens Studio, or map to Figma Variables. The same values are the CSS custom properties at the top of `../dashboard/styles.css`. |
| `UI-SPEC.md` | Five frames with sizes, component inventory in pixels, copy deck, and the Figma Make prompt the design was generated from. |
| `oneai-board.png` | Screenshot of the board (add after exporting from Figma). |

## Figma

https://www.figma.com/make/blXMgN7puiIppjvaYbwuKW/OneAI-Opportunity-Board

## Direction

Warm paper, not dark neon. Ink text on `#faf8f4`, one terracotta accent `#b4552f` used only for actions,
sentence case everywhere, hairlines instead of shadows, one column of 840px. If a screen needs a second
column to work, the design is wrong.

## Workflow

1. Tokens change in `figma-tokens.json` → apply in Figma.
2. Same values pasted into `:root` in `dashboard/styles.css`.
3. Component specs in `UI-SPEC.md` are the contract both sides implement.

This is deliberate: a mockup that drifts from the shipped UI is worse than no mockup.
