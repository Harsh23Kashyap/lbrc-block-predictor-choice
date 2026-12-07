"""Discriminating-power check on the development slice: spread of the paired endpoint."""
import json
import os
import statistics as st
import sys

import _common
import codec
import families as F
from prt import integrity

out = sys.argv[1]
gains, agree = [], []
for seed in F.DEV_SEEDS:
    x = F.mixed(seed)
    r = {m: codec.compress_field(x, 1e-5, m) for m in ("lorenzo", "identity", "select")}
    best = min(r["lorenzo"]["bytes"], r["identity"]["bytes"]) + 1
    gains.append(1 - r["select"]["bytes"] / best)
    ch = [b["choice"] == "identity" for b in r["select"]["blocks"]]
    agree.append(sum(c == m for c, m in zip(ch, F.noisy_block_mask())) / len(ch))
sd = st.stdev(gains)
res = {"dev_seeds": list(F.DEV_SEEDS), "gains": gains, "agreement": agree, "sd": sd,
       "n_for_halfwidth_0.005": max(10, int((1.96 * sd / 0.005) ** 2) + 1)}
with integrity.open_new(out) as f:
    json.dump(res, f, indent=1)
print(json.dumps(res))
