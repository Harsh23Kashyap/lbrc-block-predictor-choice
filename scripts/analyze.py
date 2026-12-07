"""Primary and secondary analysis of one run, as fixed in PROTOCOL.md."""
import json
import os
import statistics as st
import sys

import _common
import families as F
from prt import integrity

PRIMARY_TAU = 1e-5
TIE = 0.005


def gain(row):
    best = min(row["lorenzo"]["bytes"], row["identity"]["bytes"]) + 1
    return 1 - row["select"]["bytes"] / best


def summarize(rows, fam, tau):
    g = [gain(r) for r in rows if r["family"] == fam and r["tau"] == tau]
    m, s = st.mean(g), st.stdev(g)
    half = 1.96 * s / len(g) ** 0.5
    return {"n": len(g), "mean": m, "ci95": [m - half, m + half], "positive": sum(x > 0 for x in g)}


def verdict(mixed, smooth, agreement):
    floor = mixed["positive"] >= 0.8 * mixed["n"]
    if mixed["ci95"][0] > TIE and floor and agreement >= 0.9 and abs(smooth["mean"]) <= TIE:
        return "mechanism supported"
    if mixed["ci95"][0] > TIE:
        return "gain without mechanism"
    if mixed["ci95"][1] < TIE and mixed["ci95"][0] > -TIE:
        return "no effect (tie)"
    return "inconclusive"


def main(run_dir, out_path):
    rows = [json.loads(l) for l in open(os.path.join(run_dir, "fields.jsonl"))]
    mask = F.noisy_block_mask()
    agree = [sum((c == "identity") == m for c, m in zip(r["select_choices"], mask)) / len(mask)
             for r in rows if r["family"] == "mixed" and r["tau"] == PRIMARY_TAU]
    res = {"primary": {"mixed": summarize(rows, "mixed", PRIMARY_TAU), "smooth": summarize(rows, "smooth", PRIMARY_TAU),
                       "agreement_mean": st.mean(agree)},
           "secondary": {f"{fam}@{tau}": summarize(rows, fam, tau) for fam in ("mixed", "smooth") for tau in F.TAUS},
           "lbrc_over_pca": {f"{fam}@{tau}": st.mean(r["lorenzo"]["cr"] / r["pca"]["cr"] for r in rows
                                                    if r["family"] == fam and r["tau"] == tau)
                             for fam in ("mixed", "smooth") for tau in F.TAUS},
           "target_violations": sum(r[m]["max_block_nrmse"] > r["tau"] for r in rows
                                    for m in ("lorenzo", "identity", "select", "pca"))}
    p = res["primary"]
    res["verdict"] = verdict(p["mixed"], p["smooth"], p["agreement_mean"])
    with integrity.open_new(out_path) as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res["primary"]), res["verdict"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
