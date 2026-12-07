# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: qa/screenshots/desktop-home.png and qa/screenshots/phone-text-250.png from the second QA run, plus tablet-text-200.png from the final run.

## Signs found and fixed
- Grid-paper background behind the whole page (signs list: grids behind the hero). Removed; the page is one plain paper tone.
- Byte ledger: counts wrapped one digit per line in the narrow column (spacing and alignment). The ledger is now a stacked list with each count on one line under its label.
- Smooth fields showed the noisy-half hatch and a "64 of 64 match the mask" style line, which claimed a mask that does not exist for that family. Hatch and mask line now appear only for mixed fields; smooth fields say there is no mask.
- A hidden heading used only for structure caused a heading-order fault and a squeezed-text hit at 250%. Replaced by an aria-label on the section.

## Signs checked and not present
- No gradients, glows, gradient text, emoji, sparkle badges, pill badges or pulsing elements.
- No uppercase tracked labels; headings at weight 500.
- One accent (#1f7a8c) used for Lorenzo blocks, the selected field ring, links and the action; everything else uses the neutral ramp.
- One chart with two series, muted grid and mono tick labels.
- No motion beyond a 120 ms colour change on hover.
- Copy: no exclamation marks or hype words; every heading names its setting (paper's datasets, mixed family, smooth family, one field).

## Left as is
- The 250% phone page is long (every section stacks into one column). QA reports no overflow and no squeezed text there.
