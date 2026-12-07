"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, "results", "runs", "eval-1", "fields.jsonl"))]
    if len(rows) != len(data["cases"]):
        problems.append(f"{len(data['cases'])} cases, {len(rows)} rows")
    for r, c in zip(rows, data["cases"]):
        want = {"family": r["family"], "seed": r["seed"], "tau": r["tau"],
                "bytes": {k: r[k]["bytes"] for k in ("lorenzo", "identity", "select", "pca")},
                "choices": "".join("L" if x == "lorenzo" else "0" for x in r["select_choices"])}
        if want != c:
            problems.append(f"case {r['family']} seed {r['seed']} tau {r['tau']} differs from fields.jsonl")
    analysis = json.load(open(os.path.join(PKG, "results", "analysis-eval-1.json")))
    for key in ("secondary", "lbrc_over_pca", "verdict"):
        if data["summary"][key] != analysis[key]:
            problems.append(f"summary {key} differs from analysis-eval-1.json")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
