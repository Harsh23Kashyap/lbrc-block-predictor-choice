# Substance

## What an expert learns

Inside LBRC, letting each block skip the Lorenzo stencil saves 4.2% of bytes over the best per-field choice when part of the residual is near white (30 of 30 synthetic fields), and costs about 0.02% when the whole residual is smooth.

## Strongest objection

The mixed family puts white noise in exactly one half of the volume, so the block choice has an easy answer; a learned CAESAR-V residual on E3SM, JHTDB or ERA5 may rarely contain whole 16 cubed blocks that are white enough to switch, and the saving there could be near the 0.02% flag cost.

## Auditor verdict

Accept. All 8 claims trace to the validated analysis (results/analysis-eval-1.json, results/eval-1-validation.json 16 of 16 checks) and the clean rerun matched on 180 of 180 rows. The result is narrow: synthetic fields with a planted noisy half, so it supports the mechanism, not a saving on E3SM, JHTDB or ERA5. Not parked as thin, because the control (per-field choice), the smooth family null (0 of 30 positive) and the paper ordering check (6 of 6 cells) are all measured.
