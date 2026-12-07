# Ideas

## Candidates

1. Per-block predictor selection in LBRC: code each block with the Lorenzo stencil or with no prediction and keep the smaller stream, one flag byte per block. Mechanism: Lorenzo widens decorrelated residuals by a factor of 8 in variance.
2. Bit-plane ablation: entropy code the zigzag integers directly instead of split bit planes, to measure how much of LBRC's gain comes from plane splitting rather than from prediction.
3. Lower-order predictors (1D previous value, 2D Lorenzo) as additional per-block options, for residuals correlated along one axis only.
4. Per-block step allocation: give blocks unequal steps under a field-level NRMSE target instead of one target per block.

## Novelty check

Not searched (quick depth). Closest paper already met in the reading: the paper itself (arXiv 2606.05389v2), whose discussion names the decorrelated-residual limit but does not test a predictor switch. Per-block predictor selection on raw data exists in SZ-family compressors, which the paper cites in Section II; candidate 1 is a test of that known idea in a new place, not a new method.

## Chosen hypothesis

Candidate 1. On fields whose residual is correlated in one region and close to white in another, per-block selection between the Lorenzo stencil and no prediction reduces the coded residual bytes compared with the better of the two applied to the whole field, and the blocks that select "no prediction" are the blocks in the white region.

Outcomes that can be told apart:
- Mechanism supported: savings above the tie margin on the mixed family, choice agreement with the noisy region at or above 90% of blocks, and savings within the tie margin on the purely smooth family.
- Gain without mechanism: savings above the margin but agreement below 90%, or comparable savings on the purely smooth family (some other effect, such as header or plane-count noise, would then be at work).
- No effect: savings within the tie margin on the mixed family.
