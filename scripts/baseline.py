"""Baseline on the development slice only: LBRC versus the PCA stand-in for GAE."""
import json
import os
import sys

import _common
import codec
import families as F
from prt import integrity

out_dir = sys.argv[1]
os.makedirs(out_dir, exist_ok=False)
rows = []
with integrity.open_new(os.path.join(out_dir, "baseline.jsonl")) as f:
    for fam in ("smooth", "white"):
        for seed in F.DEV_SEEDS:
            x = F.FAMILIES[fam](seed)
            for tau in F.TAUS:
                for method in ("lorenzo", "pca"):
                    r = codec.compress_field(x, tau, method)
                    row = {"family": fam, "seed": seed, "tau": tau, "method": method, "bytes": r["bytes"],
                           "cr": r["cr"], "max_block_nrmse": r["max_block_nrmse"]}
                    f.write(json.dumps(row) + "\n")
                    rows.append(row)
print(json.dumps(rows))
