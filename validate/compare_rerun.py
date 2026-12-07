"""Compare a clean rerun with the original run by the PROTOCOL.md rerun rule.

Byte counts and every other row field must be identical; the primary mean g may differ by
at most 1e-9. Progress timestamps are excluded. Standard library only.

Usage: compare_rerun.py <original run dir> <rerun dir> <out json>
"""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def rows(d):
    return [json.loads(l) for l in open(os.path.join(d, "fields.jsonl"))]


def primary(rs):
    g = [1 - r["select"]["bytes"] / (min(r["lorenzo"]["bytes"], r["identity"]["bytes"]) + 1)
         for r in rs if r["family"] == "mixed" and r["tau"] == 1e-5]
    return sum(g) / len(g)


def flat(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from flat(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flat(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def main(orig, new, out_path, commands):
    a, b = rows(orig), rows(new)
    diffs = []
    if len(a) != len(b):
        diffs.append(f"row count {len(a)} vs {len(b)}")
    paths = set()
    for i, (x, y) in enumerate(zip(a, b)):
        fx, fy = dict(flat(x)), dict(flat(y))
        paths |= set(fx)
        for k in sorted(set(fx) | set(fy)):
            if fx.get(k) != fy.get(k):
                diffs.append(f"row {i} {k}: {fx.get(k)!r} vs {fy.get(k)!r}")
    pa = [(p["family"], p["seed"]) for p in map(json.loads, open(os.path.join(orig, "progress.jsonl")))]
    pb = [(p["family"], p["seed"]) for p in map(json.loads, open(os.path.join(new, "progress.jsonl")))]
    if pa != pb:
        diffs.append("progress (family, seed) order differs")
    dg = abs(primary(a) - primary(b)) if len(a) == len(b) else None
    if dg is None or dg > 1e-9:
        diffs.append(f"primary mean g differs by {dg}")
    rel = lambda p: os.path.relpath(p, PKG)
    res = {"label": "clean rerun",
           "environment": "same locked venv (environment/uv.lock, no rebuild); python -B -s, PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1; new run directory",
           "commands": commands,
           "original": rel(orig), "rerun": rel(new),
           "compared": sorted({p.split("[")[0] if p.startswith("select_choices") else p for p in paths}) + ["progress (family, seed) order", "primary mean g"],
           "excluded_fields": ["progress.jsonl t (wall-clock timestamps)"],
           "tolerances": {"all fields.jsonl values": "exact", "primary mean g": 1e-9},
           "primary_mean_g": {"original": primary(a), "rerun": primary(b) if b else None, "abs_difference": dg},
           "rows": {"original": len(a), "rerun": len(b)},
           "matched": not diffs, "differences": diffs[:50]}
    with open(out_path, "x") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({"matched": res["matched"], "n_differences": len(diffs), "primary": res["primary_mean_g"]}))


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3]), sys.argv[4:])
