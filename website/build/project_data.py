"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_cases():
    """One record per evaluation row: byte counts of each coder and the 64 per-block choices as L (Lorenzo) or 0 (none)."""
    cases = []
    for line in open(os.path.join(PKG, "results", "runs", "eval-1", "fields.jsonl")):
        r = json.loads(line)
        cases.append({"family": r["family"], "seed": r["seed"], "tau": r["tau"],
                      "bytes": {k: r[k]["bytes"] for k in ("lorenzo", "identity", "select", "pca")},
                      "choices": "".join("L" if c == "lorenzo" else "0" for c in r["select_choices"])})
    return cases


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["cases"] = load_cases()
    analysis = json.load(open(os.path.join(PKG, "results", "analysis-eval-1.json")))
    data["summary"] = {"secondary": analysis["secondary"], "lbrc_over_pca": analysis["lbrc_over_pca"], "verdict": analysis["verdict"]}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
