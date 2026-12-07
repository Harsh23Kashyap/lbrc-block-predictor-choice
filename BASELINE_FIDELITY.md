# Baseline fidelity

## Reported

arXiv 2606.05389v2, abstract, Section IV-D to IV-F and Fig. 3 (page 7): LBRC gives a higher compression ratio (CR) than the GAE residual correction at every block-level NRMSE target from 1e-6 to 1e-4 on all 3 datasets (E3SM, JHTDB, ERA5), with an improvement of 30 to 60%. Example points at NRMSE 1e-4: E3SM LBRC 11.9 versus GAE 8.8; ERA5 LBRC 9.23 versus GAE 7.05. The paper also states that gains narrow when the residual is close to white noise (ERA5 at 1e-6). No code, outputs or logs are released, so this is a from-text reimplementation, not a released-output replay.

## Ours

- Data: synthetic unit-variance Gaussian random fields, 64 by 64 by 64 float32, NumPy seeds. Two families: "smooth" (power spectrum slope -6) and "white" (slope 0). Development slice: seeds 1000 and 1001 of each family, 4 fields in total.
- Base reconstruction: training-free Fourier low-pass keeping 3 modes per axis (27 complex modes, counted as 108 bytes), in place of the CAESAR-V learned base. This changes the residual statistics: our residual is the full field minus a very coarse trend.
- Blocks: 16 by 16 by 16 (64 per field); the paper does not state its block size. NRMSE target checked on every block.
- LBRC: Eqs. 5 to 7 as written, step found by bisection, bit planes concatenated most significant first, LZMA2 raw (preset 6) as the lossless coder, which the paper does not name. Per-block header 5 bytes.
- GAE stand-in: orthonormal PCA basis of 4 by 4 by 4 residual patches over the whole field (64 by 64 float32, 16384 bytes, counted once per field), uniform quantization of all coefficients with a step found by bisection, the same bit-plane and LZMA2 backend. GAE's descending-magnitude coefficient selection and its own coefficient coding are not reproduced.
- SZ3 and NGLR are not run.
- Exposure before this file was written: seed 1000 of the smooth and white families was used to choose the base cutoff and the smooth slope (see results/exposure-ledger.md). Seed 1001 was not looked at.

## Tolerance

Stated before the baseline run:

1. Ordering: LBRC CR above the PCA stand-in CR on both smooth development fields at all 3 targets (6 of 6 pairs). This is the claim under test.
2. Magnitude: the paper's 30 to 60% gain is not expected to transfer, because the data, base and GAE coder all differ. A smooth-family gain between 1% and 60% counts as "ordering reproduced, magnitude not". Above 60% would point to a weak stand-in.
3. White family: the paper's limitation says the gain narrows on decorrelated residuals. Expected: LBRC CR at or below the stand-in on white fields. This is a secondary check, not a pass condition.
4. Every block of every run must meet its NRMSE target; any violation fails the baseline.

## Verdict

Run: scripts/baseline.py on the development slice, 3.3 s, receipt results/receipts/baseline-dev.json.gz, rows in results/baseline-dev/baseline.jsonl (actual local execution, 2026-12-02).

| Family | Target | LBRC CR (seed 1000, 1001) | PCA stand-in CR | LBRC over stand-in |
|---|---|---|---|---|
| smooth | 1e-4 | 4.786, 4.989 | 4.482, 4.663 | 6.8%, 7.0% |
| smooth | 1e-5 | 3.184, 3.274 | 3.046, 3.129 | 4.5%, 4.6% |
| smooth | 1e-6 | 2.385, 2.435 | 2.307, 2.354 | 3.4%, 3.4% |
| white | 1e-4 | 2.550, 2.545 | 2.740, 2.733 | minus 6.9%, minus 6.9% |
| white | 1e-5 | 2.010, 2.007 | 2.128, 2.124 | minus 5.5%, minus 5.5% |
| white | 1e-6 | 1.660, 1.657 | 1.737, 1.734 | minus 4.4%, minus 4.4% |

- Tolerance 1 (ordering): met, 6 of 6 smooth pairs have LBRC above the stand-in.
- Tolerance 2 (magnitude): ordering reproduced, magnitude not. Our gain is 3.4% to 7.0%, against the paper's 30% to 60%. Our gain also shrinks as the target tightens (7.0% at 1e-4 to 3.4% at 1e-6), while the paper's Fig. 3 gap does not shrink this way; with a crude base and a PCA stand-in this difference is not explained here.
- Tolerance 3 (white family): consistent with the paper's stated limit, LBRC is below the stand-in on 6 of 6 white pairs.
- Tolerance 4: every block of all 24 runs met its target.

Decision: proceed. The stand-in quantizes and entropy codes every coefficient, which is likely stronger than GAE as the paper describes it, so the baseline supports only the direction of the LBRC claim on correlated residuals, not its size.
