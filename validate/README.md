# validate

Written separately from the producer code; standard library only, no imports from `src/` or `scripts/`.

- `validate_eval.py <run dir> <analysis json> <out json> [--no-write]`: recomputes the primary endpoint, interval, counts, agreement, secondary summaries and verdict from raw rows, checks the seal hashes, and runs 6 planted-corruption tests.
- `compare_rerun.py <original run dir> <rerun dir> <out json>`: compares every row field and the progress order of two runs.
