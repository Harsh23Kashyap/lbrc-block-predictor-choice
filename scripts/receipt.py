"""Run one command and keep a gzip receipt: receipt.py <receipt path> -- <cmd...>."""
import sys

import _common
from prt import integrity

path = sys.argv[1]
cmd = sys.argv[sys.argv.index("--") + 1:]
r = integrity.run_with_receipt(cmd, path, timeout=1800)
sys.stdout.write(r["stdout"][-2000:])
sys.stderr.write(r["stderr"][-2000:])
sys.exit(0 if r["returncode"] == 0 else 1)
