"""Paired bootstrap for the sequence-enrichment configurations against base."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
REF = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/"
           "cytolex-aakg-ablation-1103-v1/ref_slim.csv")

df = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("enrich_*.csv"))], ignore_index=True)
ref = pd.read_csv(REF).set_index("DMS_id")
per = (df.groupby(["cfg", "assay"])["r"].mean().unstack(0)
       .join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"]))
print(f"assays {len(per)} | configs {sorted(per.columns)}", flush=True)


def agg(v, u, c):
    s = pd.DataFrame({"v": v, "u": u, "c": c})
    return s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean()


u, cat = per["UniProt_ID"].values, per["coarse_selection_type"].values
print(f"  base on all {len(per)}: {agg(per['base'].values, u, cat):.6f}", flush=True)
rng = np.random.default_rng(20261203)
for cfg in [c for c in per.columns if c not in ("base", "site_only")]:
    both = per.dropna(subset=["base", cfg])
    b, m = both["base"].values, both[cfg].values
    ub, cb = both["UniProt_ID"].values, both["coarse_selection_type"].values
    idx = np.arange(len(both))
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(idx, size=len(idx), replace=True)
        d = agg(m[pick], ub[pick], cb[pick]) - agg(b[pick], ub[pick], cb[pick])
        if np.isfinite(d):
            diffs.append(d)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    point = agg(m, ub, cb) - agg(b, ub, cb)
    print(f"  {cfg:12s} - base: {point:+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  "
          f"P(>0) {float((diffs > 0).mean()):.3f}  n={len(both)}", flush=True)
print("ENRICH_BOOT_DONE", flush=True)
