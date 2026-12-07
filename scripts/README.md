# scripts

- `run_extension.py <run name>`: sealed evaluation runner. Checks the seal, refuses to write into an existing run directory, writes `results/runs/<run name>/`.
- `analyze.py <run dir> <out json>`: primary and secondary summaries and the verdict under the sealed rules.
- `_common.py`, `cohort_size.txt`: shared helpers and the cohort size (sealed).
- `baseline.py`, `power_check.py`: development-slice baseline and power check (seeds 1000 and 1001 only).
- `receipt.py`: wraps a run and writes a gzip receipt. Not sealed.
