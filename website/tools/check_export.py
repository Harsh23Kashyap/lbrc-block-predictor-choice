"""Check an exported field record against the site's data.json: hash, claim ids, byte counts and the recomputed saving."""
import hashlib
import json
import os
import sys

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "public", "data.json")


def main(path):
    exp = json.load(open(path))
    data = json.load(open(DATA))
    problems = []
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own hash")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("export data_sha256 differs from data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    c = exp.get("case", {})
    match = [d for d in data["cases"] if (d["family"], d["seed"], d["tau"]) == (c.get("family"), c.get("seed"), c.get("tau"))]
    if len(match) != 1 or match[0] != c:
        problems.append("case not found in data.json or its values differ")
    else:
        b = c["bytes"]
        ctrl = min(b["lorenzo"], b["identity"]) + 1
        g = 1 - b["select"] / ctrl
        if exp.get("control_bytes") != ctrl:
            problems.append("control_bytes does not recompute")
        if abs(exp.get("saving_g", 1e9) - g) > 1e-12:
            problems.append("saving_g does not recompute")
        agree = sum((ch == "0") == (i // 16 < 2) for i, ch in enumerate(c["choices"])) / 64
        if abs(exp.get("agreement", 1e9) - agree) > 1e-12:
            problems.append("agreement does not recompute")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
