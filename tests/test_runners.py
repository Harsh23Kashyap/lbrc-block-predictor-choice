import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import analyze  # noqa: E402


def test_verdict_rules():
    sup = {"mean": 0.03, "ci95": [0.02, 0.04], "positive": 30, "n": 30}
    tie = {"mean": 0.0, "ci95": [-0.002, 0.002], "positive": 15, "n": 30}
    assert analyze.verdict(sup, tie, 0.95) == "mechanism supported"
    assert analyze.verdict(sup, tie, 0.5) == "gain without mechanism"
    assert analyze.verdict(sup, sup, 0.95) == "gain without mechanism"
    assert analyze.verdict(tie, tie, 0.95) == "no effect (tie)"
    assert analyze.verdict({"mean": 0.004, "ci95": [-0.001, 0.009], "positive": 20, "n": 30}, tie, 0.95) == "inconclusive"
    assert analyze.verdict(dict(sup, positive=20), tie, 0.95) == "gain without mechanism"


def test_gain_uses_better_field_level_choice():
    row = {"lorenzo": {"bytes": 1000}, "identity": {"bytes": 1200}, "select": {"bytes": 901}}
    assert analyze.gain(row) == pytest.approx(1 - 901 / 1001)


def test_runner_refuses_existing_run_dir(tmp_path):
    runs = os.path.join(HERE, "..", "results", "runs")
    if not os.path.exists(os.path.join(HERE, "..", "results", "freeze.json")):
        pytest.skip("not sealed yet")
    os.makedirs(os.path.join(runs, "_exists_check"), exist_ok=True)
    try:
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "run_extension.py"), "_exists_check"],
                           capture_output=True, text=True)
        assert r.returncode != 0
    finally:
        os.rmdir(os.path.join(runs, "_exists_check"))
