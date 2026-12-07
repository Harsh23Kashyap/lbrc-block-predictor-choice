# Findings

Study of arXiv 2606.05389v2 (LBRC, a training-free residual coder for scientific data). One extension tested: inside LBRC, choose per block between the Lorenzo stencil and no prediction. All data are synthetic; nothing here was run on the paper's datasets.

## Primary result

On the mixed family (a smooth field with white noise added to one half), per-block selection coded fewer bytes than the per-field control on 30 of 30 fields at block-level NRMSE 1e-5. The mean saving g was 0.0420, with a 95% interval of 0.0405 to 0.0435. The sealed target was a lower bound above 0.005.

The control is the per-field choice: the better of "Lorenzo on every block" and "no prediction on every block" for that field, plus 1 flag byte. It uses the same coders and the same data. Only the granularity of the choice differs. g is 1 minus select bytes over control bytes.

Mechanism check: the blocks that chose no prediction matched the noisy half of the volume with a mean agreement of 1.0 over 30 fields (floor 0.9).

Smooth family (no noise): mean g was -0.0002, inside the 0.005 tie margin, and 0 of 30 fields were above 0. Here the per-block flag bytes cost slightly more than they save.

Verdict under the sealed rules: "mechanism supported".

## Secondary results

- Mixed family g at the other targets: 0.0575 at NRMSE 1e-4 and 0.0331 at 1e-6, 30 of 30 fields above 0 at each.
- Smooth family g: between -0.0003 and -0.0001 at all 3 targets.
- Baseline ordering on the 60 evaluation fields: LBRC compression ratio over the PCA stand-in for GAE was 1.030 to 1.070 across all 6 family and target cells. The paper reports a 30% to 60% gain over GAE. Our ordering matches the paper; the size of the gain does not.
- Blocks over their NRMSE target: 0 in all 180 rows.

## Checks

- Independent validator (standard library only): 16 of 16 checks passed; 6 of 6 planted corruptions were rejected.
- Clean rerun: all 180 rows identical in every field, primary mean g difference 0.0 (tolerance 1e-9).

## What failed

- The first clean rerun attempt used python -I and failed at an import before writing any output. The second attempt, with -B -s and user site packages off, completed and matched.
- In development, a base that kept 15 modes per axis left a near-white residual for both families, so the base was cut to 3 modes per axis before the seal.

## Limits

- Synthetic 64 by 64 by 64 Gaussian random fields only. The mixed family has a clean noisy half by construction; real residuals mix correlation levels less cleanly, so the 4.2% saving is not an estimate for E3SM, JHTDB or ERA5.
- The base is a Fourier low-pass, not the CAESAR-V learned base used in the paper.
- GAE is replaced by a field-level PCA stand-in; the real GAE coefficient selection and coding are not reproduced. The difference between our 3.0% to 7.0% and the paper's 30% to 60% may come from these differences in setup; that was not tested here.
- Block size (16 cubed) and the lossless coder (LZMA2) are our choices; the paper does not state them.
- Existing __pycache__ files may have been read during the clean rerun.

## Unrun

- SZ3 and NGLR baselines, the paper's datasets and a learned base.
- A clean rerun with __pycache__ removed first.
- A novelty search for per-block predictor selection (quick depth).
