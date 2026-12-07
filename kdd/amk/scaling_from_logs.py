"""The scaling relation from data already collected, with no kernel solves.

The truncation experiment needs thirty kernel solves per assay and has not finished in an acceptable time. But the same relation
can be read off the per-candidate results that already exist: for each assay, how much the best-supported candidate beats the
two-block base, against how many labelled variants that assay has.

If the law holds, the gain grows with the assay's label count. This costs a CSV read and a regression.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SRC = R / "kdd_out"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")

frames = []
for f in sorted(SRC.glob("select_*_s0.csv")):
    d = pd.read_csv(f)
    if "cfg" in d.columns:
        frames.append(d[d.cfg != "topk"])
t = pd.concat(frames, ignore_index=True)
t = t[t.assay.isin(ref.index)]
print(f"rows {len(t)} | assays {t.assay.nunique()} | configs {t.cfg.nunique()}", flush=True)

# per assay: the two-block base and the best-supported candidate
per = t.groupby(["assay", "cfg"])["r"].mean().unstack()
if "two" not in per.columns:
    print("no 'two' (two-block base) column; configs are", list(per.columns)[:10], flush=True)
    raise SystemExit(1)
base = per["two"]
best = per.max(axis=1)
gain = (best - base).dropna()

# how many labelled variants each assay has
sizes = {}
for a in gain.index:
    p = POOLED / f"{a}.npz"
    if p.is_file():
        sizes[a] = int(len(np.load(p, allow_pickle=True)["DMS_score"]))
n = pd.Series(sizes)
d = pd.DataFrame({"gain": gain, "n": n}).dropna().join(ref[["coarse_selection_type", "UniProt_ID"]], how="inner")
print(f"\nassays with both a score and a size: {len(d)}", flush=True)

print("\n=== gain of the best candidate over the two-block base, by assay size ===", flush=True)
d["quartile"] = pd.qcut(d.n, 4, labels=["Q1 smallest", "Q2", "Q3", "Q4 largest"])
for q, g in d.groupby("quartile", observed=True):
    print(f"  {str(q):12s} median n {int(g.n.median()):6d} | mean gain {g.gain.mean():+.4f} | "
          f"positive {int((g.gain>0).sum())}/{len(g)}", flush=True)

rho = spearmanr(d.n, d.gain).correlation
print(f"\n  rho(n, gain) over all {len(d)} assays = {rho:+.3f}", flush=True)
uni = d.groupby("UniProt_ID")[["n", "gain"]].mean()
print(f"  rho after collapsing to one row per UniProt = {spearmanr(uni.n, uni.gain).correlation:+.3f} "
      f"over {len(uni)} units", flush=True)

print("\n=== and by functional category ===", flush=True)
for c, g in d.groupby("coarse_selection_type"):
    if len(g) < 8:
        continue
    print(f"  {str(c):20s} n={len(g):3d} | median n {int(g.n.median()):5d} | "
          f"mean gain {g.gain.mean():+.4f} | rho {spearmanr(g.n, g.gain).correlation:+.3f}", flush=True)

print("\n=== verdict ===", flush=True)
if rho > 0.15 and len(d) > 50:
    print(f"  rho {rho:+.3f} on {len(d)} assays supports the law: more labels, more gain from extra blocks.", flush=True)
elif rho < -0.15:
    print(f"  rho {rho:+.3f} is against the law: more labels, less gain.", flush=True)
else:
    print(f"  rho {rho:+.3f} is too close to zero to claim the law on this evidence.", flush=True)
print("SCALING_LOGS_DONE", flush=True)
