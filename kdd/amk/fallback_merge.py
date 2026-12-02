"""The 217-assay method number, with an explicit fallback for assays that have no structure.

35 of the 217 panel assays have no structural distribution. The method uses the three-block kernel where structure
exists and the two-block kernel where it does not, and this script states that fallback and computes the resulting panel
number, together with a paired bootstrap over all 217 assays.

The fallback is not a cosmetic choice: it means the reported panel figure is a mixture of two configurations, and the
proportion of assays on the fallback belongs next to the number.

Usage: python3 fallback_merge.py <dir-with-struct_*.csv> [n_boot]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
REF = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/"
           "cytolex-aakg-ablation-1103-v1/ref_slim.csv")

df = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("struct_*.csv"))], ignore_index=True)
ref = pd.read_csv(REF).set_index("DMS_id")
per = (df.groupby(["cfg", "assay"])["r"].mean().unstack(0)
       .join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"]))


def aggregate(values, u, c):
    s = pd.DataFrame({"v": values, "u": u, "c": c})
    return s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean()


base = per["base"]
full = per["struct_nbhd"]
fallback = full.isna()
method = full.fillna(base)
print(f"assays {len(per)} | with structure {int((~fallback).sum())} | fallback {int(fallback.sum())}", flush=True)
u, cat = per["UniProt_ID"].values, per["coarse_selection_type"].values
print(f"  base, all 217                     {aggregate(base.values, u, cat):.6f}", flush=True)
print(f"  method (structure, else base)     {aggregate(method.values, u, cat):.6f}", flush=True)
print(f"  method on the 182 that have it    "
      f"{aggregate(full.dropna().values, per['UniProt_ID'][~fallback].values, per['coarse_selection_type'][~fallback].values):.6f}",
      flush=True)

rng = np.random.default_rng(20261203)
idx = np.arange(len(per))
a_b, a_m = base.values, method.values
diffs = []
for _ in range(N_BOOT):
    pick = rng.choice(idx, size=len(idx), replace=True)
    d = aggregate(a_m[pick], u[pick], cat[pick]) - aggregate(a_b[pick], u[pick], cat[pick])
    if np.isfinite(d):
        diffs.append(d)
diffs = np.array(diffs)
lo, hi = np.percentile(diffs, [2.5, 97.5])
point = aggregate(a_m, u, cat) - aggregate(a_b, u, cat)
print(f"  method - base, all 217: {point:+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  "
      f"P(>0) {float((diffs > 0).mean()):.3f}", flush=True)
print("FALLBACK_DONE", flush=True)
