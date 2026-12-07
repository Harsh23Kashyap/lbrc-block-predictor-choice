# Environment

Fresh machine setup (macOS or Linux, uv installed):

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv sync --frozen` installs exactly the versions in uv.lock (numpy 2.3.5, pytest 8.4.2) on Python 3.11 or later. No network access is needed after the install, no credentials are read, and no data is downloaded: every field is generated from a NumPy seed.

Runs go through the shared heavy-job queue from the toolkit directory, for example:

```
python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_extension.py eval-1
```
