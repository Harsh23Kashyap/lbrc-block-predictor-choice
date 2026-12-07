"""Sealed evaluation runner: run_extension.py <run dir name>. Refuses to start if the seal
is broken and refuses to write into an existing run directory."""
import json
import os
import sys
import time

import _common
import codec
import families as F
from prt import integrity

PKG = _common.PKG
N_FIELDS = int(open(os.path.join(PKG, "scripts", "cohort_size.txt")).read().strip())
EVAL_SEEDS = range(N_FIELDS)
METHODS = ("lorenzo", "identity", "select", "pca")
FAMS = ("mixed", "smooth")


def main(run_name):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    run_dir = os.path.join(PKG, "results", "runs", run_name)
    os.makedirs(run_dir, exist_ok=False)
    progress = os.path.join(run_dir, "progress.jsonl")
    with integrity.open_new(os.path.join(run_dir, "fields.jsonl")) as out:
        for fam in FAMS:
            for seed in EVAL_SEEDS:
                x = F.FAMILIES[fam](seed)
                for tau in F.TAUS:
                    row = {"family": fam, "seed": seed, "tau": tau}
                    for m in METHODS:
                        r = codec.compress_field(x, tau, m)
                        row[m] = {"bytes": r["bytes"], "cr": r["cr"], "max_block_nrmse": r["max_block_nrmse"]}
                        if m == "select":
                            row["select_choices"] = [b["choice"] for b in r["blocks"]]
                    out.write(json.dumps(row) + "\n")
                    out.flush()
                integrity.append_progress(progress, {"t": time.time(), "family": fam, "seed": seed})


if __name__ == "__main__":
    main(sys.argv[1])
