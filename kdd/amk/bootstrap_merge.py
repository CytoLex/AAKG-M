"""Merge the shard CSVs and bootstrap the paired difference over assays.

Resamples assays with replacement, recomputes the official aggregation (UniProt then category) on each resample, and
reports the paired difference between configurations on the assays where both are available.

Usage: python3 bootstrap_merge.py <dir-with-struct_*.csv> [n_boot]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
REF = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/"
           "cytolex-aakg-ablation-1103-v1/ref_slim.csv")

parts = sorted(SRC.glob("struct_*.csv"))
print(f"shards: {[p.name for p in parts]}", flush=True)
df = pd.concat([pd.read_csv(p) for p in parts], ignore_index=True)
ref = pd.read_csv(REF).set_index("DMS_id")
print(f"rows {len(df)} | assays {df.assay.nunique()} | configs {sorted(df.cfg.unique())}", flush=True)

per = (df.groupby(["cfg", "assay"])["r"].mean().unstack(0)
       .join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"]))


def aggregate(values, groups_u, groups_c):
    """Official order: mean within (UniProt, category), then mean over categories."""
    s = pd.DataFrame({"v": values, "u": groups_u, "c": groups_c})
    return s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean()


configs = [c for c in ("base", "struct", "struct_nbhd") if c in per.columns]
for c in configs:
    sub = per.dropna(subset=[c])
    print(f"  {c:14s} {aggregate(sub[c].values, sub['UniProt_ID'].values, sub['coarse_selection_type'].values):.6f}"
          f"  ({len(sub)} assays)", flush=True)

rng = np.random.default_rng(20261202)
assays = per.index.to_numpy()
for c in configs[1:]:
    both = per.dropna(subset=["base", c])
    idx = np.arange(len(both))
    u, cat = both["UniProt_ID"].values, both["coarse_selection_type"].values
    a_base, a_c = both["base"].values, both[c].values
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(idx, size=len(idx), replace=True)
        d = aggregate(a_c[pick], u[pick], cat[pick]) - aggregate(a_base[pick], u[pick], cat[pick])
        if np.isfinite(d):
            diffs.append(d)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    point = aggregate(a_c, u, cat) - aggregate(a_base, u, cat)
    print(f"  {c} - base: {point:+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  "
          f"P(>0) {float((diffs > 0).mean()):.3f}  n={len(both)}", flush=True)
print("BOOTSTRAP_DONE", flush=True)
