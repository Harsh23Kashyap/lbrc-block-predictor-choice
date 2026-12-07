# Protocol: per-block predictor selection inside the LBRC residual coder

## Status at registration

UNRUN; locally frozen. Sealed 2026-12-02 with scripts/run_extension.py, scripts/analyze.py, scripts/_common.py, scripts/cohort_size.txt, src/codec.py, src/families.py, tests/test_codec.py, tests/test_runners.py and environment/uv.lock. Only the development slice (seeds 1000 and 1001) has been looked at; see results/exposure-ledger.md.

## Question

Inside the training-free LBRC residual coder of arXiv 2606.05389v2, does choosing per block between the 3D Lorenzo stencil and no prediction reduce coded bytes on fields whose residual is correlated in one region and close to white in another, and is the saving caused by the white blocks switching?

## Hypothesis

On the mixed family, per-block selection codes fewer bytes than the better of "Lorenzo on every block" and "no prediction on every block" chosen per field, because Lorenzo multiplies the variance of a decorrelated integer residual by about 8. The blocks that choose no prediction are the blocks in the noisy half. On the purely smooth family the saving is within the tie margin.

## Data

Synthetic 64 by 64 by 64 float32 fields from src/families.py. "smooth": unit-variance Gaussian random field with power spectrum slope -6. "mixed": the smooth field plus white Gaussian noise of standard deviation 0.3 on the half of the volume with first index below 32. Base reconstruction: Fourier low-pass keeping 3 modes per axis (cost 108 bytes per field). Blocks of 16 cubed, 64 per field. These choices were fixed on development seed 1000 (exposure ledger).

## Evaluation cohort

Seeds 0 to 29 of each family, 30 fields per family, fixed in scripts/cohort_size.txt. Development seeds 1000 and 1001 are excluded. Size rule: the 2 development fields gave a gain standard deviation of 0.0046; with that standard deviation tripled to allow for an estimate from 2 points (0.0137), a 95% interval half-width of 0.005 needs (1.96 x 0.0137 / 0.005) squared = 29 fields, rounded to 30. This is the smallest cohort that clears the precision floor of plus or minus 0.5 percentage points.

## Methods

Four residual coders, all with the same quantizer (Eq. 5, largest step by bisection with every block at or below the NRMSE target), zigzag map (Eq. 7), bit-plane concatenation and LZMA2 raw:
- lorenzo: LBRC as in the paper (Eq. 6 stencil).
- identity: no prediction, the zigzag integers are coded directly.
- select: per block, the smaller of lorenzo and identity, plus 1 flag byte per block.
- pca: the GAE stand-in (field-level PCA basis of 4 cubed patches, basis bytes counted).
Targets: block-level NRMSE 1e-4, 1e-5 and 1e-6.

## Control

The strongest equally informed control is the per-field choice: the better of lorenzo and identity for that field, plus 1 flag byte. It uses the same coders and sees the same data; only the granularity of the choice differs.

## Primary endpoint

Per-field byte saving g = 1 - bytes(select) / (min(bytes(lorenzo), bytes(identity)) + 1) on the mixed family at NRMSE 1e-5. Numerical target: mean g with 95% interval lower bound above 0.005.

## Analysis plan

- Independent unit: one field (seed). Blocks within a field are not treated as independent; no clustering beyond the field.
- Method: mean of g over 30 fields with a normal 95% interval (1.96 standard errors), in scripts/analyze.py.
- Minimum detectable effect: 0.005 (the tie margin) at the half-width above. Development gains were 0.038 and 0.045.
- Discordant-pair floor: at least 24 of 30 mixed fields (80%) must have g above 0.
- Mechanism check: mean fraction of blocks where the select choice matches the noisy-half mask, at 1e-5, must be at least 0.9.
- Equivalence margin for a tie: plus or minus 0.005 in g.
- Verdict rules: "mechanism supported" if the mixed lower bound is above 0.005, the floor holds, agreement is at least 0.9 and the smooth mean is within the margin; "gain without mechanism" if the mixed lower bound is above 0.005 otherwise; "no effect (tie)" if the mixed interval lies inside plus or minus 0.005; anything else "inconclusive".
- Seeds: field seeds 0 to 29; noise seeds are field seed plus 500000. The coders are deterministic.

## Secondary measures

- g on both families at all 3 targets.
- LBRC CR over stand-in CR on both families at all 3 targets (the baseline ordering on the evaluation cohort).
- Count of blocks over target, which must be 0.

## Costs

Estimated under 10 minutes of CPU for 30 fields x 2 families x 3 targets x 4 coders, through the shared heavy-job queue. No GPU, no network, no downloads.

## Rerun tolerance

The coders are deterministic for a fixed numpy and lzma build, so a clean rerun must give identical byte counts. Any difference in the primary mean g above 1e-9 is a rerun failure to be explained.

## Failure handling

A crash, a target violation or a seal failure stops the run; the partial run directory and its log are kept. Corrections go in AMENDMENT-1.md with a new run directory name. No result is overwritten.

## Validation scope

What this can show: whether per-block predictor choice helps the training-free LBRC coder on synthetic residuals with a known noisy region. What it cannot show: behavior on a learned CAESAR-V residual, on the paper's E3SM, JHTDB or ERA5 data, against the real GAE coder, against SZ3, or with NGLR. The mixed family is built so that the mechanism has a known answer; real residuals mix correlation levels less cleanly.

## Unrun

- The evaluation itself (scripts/run_extension.py) is not run in this stage.
- SZ3 and NGLR baselines, the paper's datasets and a learned base.
- Novelty search (quick depth).
