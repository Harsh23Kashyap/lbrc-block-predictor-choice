# Exposure ledger

Every look at data before the seal, newest last.

| When (2026-12-02) | Seeds | Families | What was looked at | Decision it informed |
|---|---|---|---|---|
| design probe 1 | 1000 | slope -11/3, slope 0 | CR of LBRC, PCA stand-in, per-block select at 3 targets, base keeping 15 modes per axis | Residual near white for both families; base too fine |
| design probe 2 | 1000 | slopes -11/3, -5, -6 | CR with bases keeping 3 and 7 modes per axis | Chose base of 3 modes per axis and smooth slope -6 |
| design probe 3 | 1000 | mixed, noise 0.05, 0.3, 1.0, 2.0 | bytes of lorenzo, identity, select at 1e-5; choice agreement with the noisy half | Chose noise amplitude 0.3 |
| baseline | 1000, 1001 | smooth, white | scripts/baseline.py output | Baseline verdict |
| power check | 1000, 1001 | mixed | scripts/power_check.py output | Evaluation cohort size |

Evaluation seeds 0 to 99 have not been generated or looked at.
