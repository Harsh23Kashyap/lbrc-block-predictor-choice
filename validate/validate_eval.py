"""Independent validator for one evaluation run. Standard library only.

Recomputes the primary endpoint and every reported count from the raw rows,
using only PROTOCOL.md definitions:
  g = 1 - bytes(select) / (min(bytes(lorenzo), bytes(identity)) + 1), mixed family, NRMSE 1e-5;
  mean over fields with a normal 95% interval (1.96 sample standard errors).
Noisy-half block mask: 64 blocks of 16 cubed in i, j, k nested order; a block is in the
noisy half when its first index starts below 32 (block index // 16 < 2).

Usage: validate_eval.py <run dir> <analysis json> <out json> [--no-write]
"""
import copy
import hashlib
import json
import math
import os
import statistics as st
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FAMS = ("mixed", "smooth")
TAUS = (1e-4, 1e-5, 1e-6)
PRIMARY_TAU = 1e-5
SEEDS = list(range(30))
METHODS = ("lorenzo", "identity", "select", "pca")
RAW_BYTES = 64 ** 3 * 4
N_BLOCKS = 64
TIE = 0.005
MASK = [b // 16 < 2 for b in range(N_BLOCKS)]
TOL = 1e-12


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gain(r):
    return 1 - r["select"]["bytes"] / (min(r["lorenzo"]["bytes"], r["identity"]["bytes"]) + 1)


def summary(vals):
    m = sum(vals) / len(vals)
    s = math.sqrt(sum((v - m) ** 2 for v in vals) / (len(vals) - 1))
    half = 1.96 * s / math.sqrt(len(vals))
    return {"n": len(vals), "mean": m, "ci95": [m - half, m + half], "positive": sum(v > 0 for v in vals)}


def close(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    if isinstance(a, float) or isinstance(b, float):
        return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))
    return a == b


def check(rows, progress, reported):
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    add("row count is 2 families x 30 seeds x 3 targets = 180", len(rows) == 180, f"{len(rows)} rows")
    keys = [(r.get("family"), r.get("seed"), r.get("tau")) for r in rows]
    add("no duplicate (family, seed, target) rows", len(set(keys)) == len(keys), f"{len(set(keys))} unique of {len(keys)}")
    want = {(f, s, t) for f in FAMS for s in SEEDS for t in TAUS}
    add("membership: exactly seeds 0 to 29 per family and target, no development seeds",
        set(keys) == want, f"missing {len(want - set(keys))}, extra {len(set(keys) - want)}")
    order = [(p["family"], p["seed"]) for p in progress]
    expect_order = [(f, s, t) for f, s in order for t in TAUS]
    add("row order matches progress.jsonl (family, seed) order with targets 1e-4, 1e-5, 1e-6",
        keys == expect_order, f"{len(progress)} progress lines")
    bad_cr = [i for i, r in enumerate(rows) for m in METHODS
              if abs(r[m]["cr"] * r[m]["bytes"] - RAW_BYTES) > 1e-6 * RAW_BYTES]
    add("identity cr x bytes = 64^3 x 4 raw bytes for every method and row", not bad_cr, f"{len(bad_cr)} mismatches")
    viol = sum(r[m]["max_block_nrmse"] > r["tau"] for r in rows for m in METHODS)
    add("no block above the NRMSE target (recount)", viol == 0, f"{viol} violations")
    add("target_violations recount equals reported", viol == reported.get("target_violations"),
        f"recount {viol}, reported {reported.get('target_violations')}")
    bad_ch = [i for i, r in enumerate(rows) if len(r.get("select_choices", [])) != N_BLOCKS
              or any(c not in ("lorenzo", "identity") for c in r["select_choices"])]
    add("select_choices has 64 entries in {lorenzo, identity}", not bad_ch, f"{len(bad_ch)} bad rows")
    over = [i for i, r in enumerate(rows)
            if r["select"]["bytes"] > min(r["lorenzo"]["bytes"], r["identity"]["bytes"]) + N_BLOCKS]
    add("select bytes at most the better single coder plus 64 flag bytes", not over, f"{len(over)} rows over")
    if any(not c["ok"] for c in out[:3]):
        return out, {}

    def g_of(fam, tau):
        return [gain(r) for r in rows if r["family"] == fam and r["tau"] == tau]

    prim = {"mixed": summary(g_of("mixed", PRIMARY_TAU)), "smooth": summary(g_of("smooth", PRIMARY_TAU))}
    agree = [sum((c == "identity") == m for c, m in zip(r["select_choices"], MASK)) / N_BLOCKS
             for r in rows if r["family"] == "mixed" and r["tau"] == PRIMARY_TAU]
    prim["agreement_mean"] = sum(agree) / len(agree)
    sec = {f"{f}@{t}": summary(g_of(f, t)) for f in FAMS for t in TAUS}
    ratio = {f"{f}@{t}": st.fmean([r["lorenzo"]["cr"] / r["pca"]["cr"] for r in rows if r["family"] == f and r["tau"] == t])
             for f in FAMS for t in TAUS}
    mx, sm = prim["mixed"], prim["smooth"]
    floor = mx["positive"] >= 0.8 * mx["n"]
    if mx["ci95"][0] > TIE and floor and prim["agreement_mean"] >= 0.9 and abs(sm["mean"]) <= TIE:
        verdict = "mechanism supported"
    elif mx["ci95"][0] > TIE:
        verdict = "gain without mechanism"
    elif -TIE < mx["ci95"][0] and mx["ci95"][1] < TIE:
        verdict = "no effect (tie)"
    else:
        verdict = "inconclusive"
    rp = reported.get("primary", {})
    add("primary mixed mean, interval, n and positive count match reported", close(mx, rp.get("mixed")),
        f"mean {mx['mean']:.6f}, ci {mx['ci95'][0]:.6f} to {mx['ci95'][1]:.6f}, {mx['positive']} of {mx['n']} positive")
    add("primary smooth summary matches reported", close(sm, rp.get("smooth")), f"mean {sm['mean']:.6f}")
    add("choice agreement with noisy-half mask matches reported", close(prim["agreement_mean"], rp.get("agreement_mean")),
        f"{prim['agreement_mean']:.4f}")
    add("all 6 secondary summaries match reported", close(sec, reported.get("secondary")), "")
    add("all 6 LBRC CR over stand-in CR ratios match reported", close(ratio, reported.get("lbrc_over_pca")), "")
    add("verdict recomputed from sealed rules matches reported", verdict == reported.get("verdict"), verdict)
    rec = {"primary_endpoint": mx["mean"], "primary_ci95": mx["ci95"], "mixed_positive": mx["positive"],
           "smooth_mean": sm["mean"], "agreement_mean": prim["agreement_mean"], "target_violations": viol,
           "verdict": verdict}
    return out, rec


def passed(checks):
    return all(c["ok"] for c in checks)


def corruptions(rows):
    def reorder(r):
        r[0], r[1] = r[1], r[0]
        return r

    def score(r):
        i = next(i for i, x in enumerate(r) if x["family"] == "mixed" and x["tau"] == PRIMARY_TAU)
        r[i]["select"]["bytes"] -= 5000
        return r

    def membership(r):
        r[0]["seed"] = 1000
        return r

    def drop(r):
        return r[:-3]

    def family_flip(r):
        r[1]["family"] = "smooth"
        return r

    def choice_flip(r):
        i = next(i for i, x in enumerate(r) if x["family"] == "mixed" and x["tau"] == PRIMARY_TAU)
        r[i]["select_choices"][0] = "lorenzo"
        return r

    return [("swap two rows (reorder)", reorder), ("lower one select byte count (score change)", score),
            ("replace seed 0 with development seed 1000 (membership change)", membership),
            ("drop the last field (membership change)", drop),
            ("flip one row's family label mixed to smooth (label flip)", family_flip),
            ("flip one block choice identity to lorenzo (label flip)", choice_flip)]


def main(run_dir, analysis_path, out_path, write=True):
    fields = os.path.join(run_dir, "fields.jsonl")
    prog = os.path.join(run_dir, "progress.jsonl")
    rows = [json.loads(l) for l in open(fields)]
    progress = [json.loads(l) for l in open(prog)]
    reported = json.load(open(analysis_path))
    checks, rec = check(rows, progress, reported)
    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))["files"]
    drift = [p for p, h in freeze.items() if sha256(os.path.join(PKG, p)) != h]
    checks.append({"name": "sealed files still match freeze.json hashes", "ok": not drift,
                   "detail": f"{len(freeze) - len(drift)} of {len(freeze)} match"})
    tests = []
    for name, fn in corruptions(rows):
        bad, _ = check(fn(copy.deepcopy(rows)), progress, reported)
        tests.append({"name": name, "rejected": not passed(bad)})
    rel = lambda p: os.path.relpath(p, PKG)
    res = {"validator": rel(os.path.abspath(__file__)),
           "inputs": {rel(fields): sha256(fields), rel(prog): sha256(prog), rel(analysis_path): sha256(analysis_path)},
           "passed": passed(checks) and all(t["rejected"] for t in tests),
           "checks": checks, "corruption_tests": tests, "recomputed": rec}
    if write:
        with open(out_path, "x") as f:
            json.dump(res, f, indent=1)
    print(json.dumps({"passed": res["passed"], "recomputed": rec,
                      "failed": [c["name"] for c in checks if not c["ok"]],
                      "not_rejected": [t["name"] for t in tests if not t["rejected"]]}, indent=1))
    return res


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if x != "--no-write"]
    main(os.path.abspath(a[0]), os.path.abspath(a[1]), os.path.abspath(a[2]), "--no-write" not in sys.argv)
