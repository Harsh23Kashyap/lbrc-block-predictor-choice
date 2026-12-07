# UI spec: per-block predictor choice inside a residual coder

## Audience and job
A reader who knows lossy compression for scientific data, often the paper's own authors, has five minutes. Job: see what the paper set out to do, how close our reimplementation came, what the per-block extension saved and on which fields, then open one real field, look at which blocks switched, compare the byte counts and export the record.

## Direction
- Product: a study page about coding the residual of a learned base reconstruction, block by block.
- Character: exact, quiet, a little technical.
- World: a coder's bench sheet. Grid paper, a block lattice, byte counts in a ledger.
- Moment: the block lattice of the selected field, drawn as four 4 by 4 slices of the 64 blocks of 16 cubed.
- Signature: the lattice cell. Each block is a small square marked with its chosen predictor (L for Lorenzo, a hollow square for no prediction); the noisy half of the volume carries a diagonal hatch. The same cell glyph is used as the bullet in the legend and the chart key.

## Type
Futura headings (fallback Avenir Next, then system sans), Charter text (fallback Georgia, serif), Menlo figures and labels (fallback ui-monospace). Weights 400 and 500 only. Sizes 0.875, 1, 1.25, 1.75 and 2.25 rem. Tabular figures for every byte count.

## Palette
Light: paper #f6f5f1, raised #ffffff, ink #1c2326, muted #4d575b, hairline #d6d3ca, accent #1f7a8c (Lorenzo blocks, selected dot, links), hatch and no-prediction blocks #8a4b14. Dark: paper #121719, raised #1a2124, ink #e6e9e8, muted #a9b3b5, hairline #333c3f, accent #6fc3d3, hatch #e0a06a. Every pair and its contrast is listed in palette.json; text pairs reach 4.5:1, line and UI pairs 3:1.

## Spacing
4px grid. Page edge 24 on phone, 32 on desktop; sections 48 apart; inside a group 8 to 12. Content width 72rem; the inspector uses a split of controls and ledger beside the lattice, stacking below 56rem.

## Layout archetype
Bench sheet split: question and paper result on the first screen as two short columns (the paper's claim, our measured result with its denominator), one saved example field and one action below. Then the paper half, our half with the one measured chart, the inspector, and disclosures for methods, limits, evidence and sources.

## Signature visualisation
The block lattice of one real field from the validated run rows: 4 slices (first index 0 to 3), each 4 by 4 blocks. Cells in the noisy half (first index 0 and 1) are hatched. Agreement between the hatched cells and the no-prediction cells is printed under it.

## Chart
One measured chart: per-field saving g for the 30 mixed and 30 smooth fields at the selected NRMSE target, as two dot rows on one shared axis with a zero line and the 0.5% tie margin band. The selected field is ringed in the accent. Labels in Menlo, muted grid, no legend box.

## Control states
Selects and buttons 44px tall, 1px hairline border, accent focus ring of 3px. Hover: surface step only. Disabled: not used. Loading: status line with aria-busy. Error: plain sentence and Retry.

## Motion
None beyond a 120 ms colour change on hover. No playback; nothing moves on its own.

## Copy tone
Plain sentences, numbers with denominators, setting named in every heading (mixed family, smooth family, paper's datasets). No exclamation marks, no hype.

## References used
1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): quiet chrome and one rich moment, so the lattice carries the only colour.
2. The paper's Fig. 3 rate-distortion layout: byte and ratio comparisons shown as a ledger, not as bars.
3. Engineering grid paper: background tint and hairline weight.
4. Bit-plane diagrams in coding textbooks: monospaced cell glyphs for the lattice.
