# Per-block predictor choice inside LBRC

An independent study of "Residual Modeling for High-Fidelity Learned Compression of Scientific Data" by Zhu, Ranka and Rangarajan (arXiv 2606.05389v2). The paper proposes LBRC, a training-free residual coder that applies a Lorenzo stencil to the error left by a learned base. This package reimplements LBRC in NumPy and tests one extension on synthetic data.

## Question

Inside LBRC, does letting each 16 cubed block choose between the Lorenzo stencil and no prediction code fewer bytes than making that choice once per field?

## Finding

On the mixed family (a smooth field with white noise added to one half), per-block selection coded fewer bytes than the per-field control on 30 of 30 fields at block-level NRMSE 1e-5. The mean saving was 4.2% (95% interval 4.05% to 4.35%). The blocks that chose no prediction matched the noisy half with a mean agreement of 1.0 over 30 fields.

The control is the per-field choice: the better of "Lorenzo on every block" and "no prediction on every block", plus 1 flag byte, with the same coders and data. On the smooth family (no noise) the saving was -0.02%, inside the 0.5% tie margin, with 0 of 30 fields above zero: the flag bytes cost slightly more than they save.

Verdict under the sealed rules: "mechanism supported", on synthetic 64 by 64 by 64 fields only.

## What was reproduced, extended and measured

- Reproduced (partly): the ordering of LBRC over GAE. Our LBRC beat a field-level PCA stand-in for GAE by 3.0% to 7.0% on all 6 family and target cells; the paper reports 30% to 60% against the real GAE. The ordering matches and the size does not.
- Extended and measured: per-block predictor selection inside LBRC, on 30 mixed and 30 smooth fields at 3 NRMSE targets (180 rows), with a sealed protocol, an independent validator and a clean rerun.
- The website lets a reader pick a family, seed and target and inspect each block's choice and byte ledger, and export the selected case with its provenance.

## Install and run

Requires Python 3.11 or later and uv.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
cd ..
```

Evaluation run (about 2 minutes on a laptop; refuses to overwrite an existing run directory):

```
environment/.venv/bin/python scripts/run_extension.py <new run name>
environment/.venv/bin/python scripts/analyze.py results/runs/<new run name> <new analysis json>
```

Validator on the saved outputs (standard library only):

```
python3 validate/validate_eval.py results/runs/eval-1 results/analysis-eval-1.json <out json> --no-write
```

Rerun comparison: `python3 validate/compare_rerun.py results/runs/eval-1 results/runs/<rerun name> <out json>`.

## Website

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`SITE_BASE` sets the base path (default `./`). The build writes `website/dist/`. Export checker: `python3 website/tools/check_export.py <exported json>`.

## Evidence labels

Claims C1 to C8 in `CLAIMS.md` and `claims.json` carry labels such as "measured locally, validated, clean rerun matched". Nothing here is labelled as reproduced on the paper's datasets.

## Limits

- Synthetic Gaussian random fields only. The mixed family has a clean noisy half by construction, so the 4.2% saving is not an estimate for E3SM, JHTDB or ERA5.
- The base is a Fourier low-pass, not the CAESAR-V learned base.
- GAE is replaced by a PCA stand-in; the real GAE coefficient selection and coding are not reproduced.
- Block size (16 cubed) and the lossless coder (LZMA2) are our choices; the paper does not state them.
- Not run: SZ3 and NGLR baselines, the paper's datasets, a learned base, a novelty search for per-block predictor selection.

## Licenses and credits

Our code is MIT (see `LICENSE`). Data and dependency licenses are in `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`; sources in `SOURCES.md`.

Built by Harsh Kashyap.

An independent study of "Residual Modeling for High-Fidelity Learned Compression of Scientific Data"; not affiliated with or endorsed by its authors.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
