"""The statistic that actually decides the shrinkage question.

The first version decomposed the variance of a candidate's absolute score across assays. That measures how much assays differ
in difficulty, which is precisely why a global average of candidates failed at -0.0014 -- it is evidence against global
shrinkage, not for it.

What shrinkage needs is stability of the candidate's *relative* advantage. So define

  d_ac = r_ac - mean over candidates of r_ac      (the candidate's advantage over the average candidate on assay a)

and decompose that instead. If d_ac is mostly between-assay signal, a candidate's advantage is a property of the assay and
borrowing across assays is wrong; if it is mostly signal with an assay-independent part, shrinkage can work.

  kappa_d = tau^2_d / (tau^2_d + sigma^2_d)   with sigma^2_d from the fold-to-fold variance of d

kappa_d near one means the relative advantage is reproducible and worth shrinking toward; near zero means the ranking is
assay-idiosyncratic and no cross-assay borrowing can help.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SRC = R / "kdd_out"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")

frames = []
for f in sorted(SRC.glob("select_*_s0.csv")):
    d = pd.read_csv(f)
    if "cfg" in d.columns:
        frames.append(d[d.cfg != "topk"])
t = pd.concat(frames, ignore_index=True)
t = t[t.assay.isin(ref.index)]
t = t.join(ref[["coarse_selection_type"]], on="assay")
print(f"rows {len(t)} | assays {t.assay.nunique()} | configs {t.cfg.nunique()}", flush=True)

# the relative statistic: each candidate's advantage over the average candidate on the same assay/scheme/fold
key = ["assay", "scheme", "fold"]
t["d"] = t["r"] - t.groupby(key)["r"].transform("mean")

def decompose(frame, label):
    var_obs = float(frame.groupby("assay")["d"].mean().var(ddof=1))
    within = frame.groupby(["assay", "scheme"])["d"].var(ddof=1)
    sigma2 = float(within.mean()) if within.notna().any() else 0.0
    tau2 = max(0.0, var_obs - sigma2)
    kappa = tau2 / (tau2 + sigma2) if (tau2 + sigma2) > 0 else float("nan")
    print(f"  {label:28s} var {var_obs:.6f} | sigma^2 {sigma2:.6f} | tau^2 {tau2:.6f} | kappa {kappa:.4f}",
          flush=True)
    return kappa

print("\n=== stability of the RELATIVE advantage, pooled over all candidates ===", flush=True)
k_all = decompose(t, "all candidates")

print("\n=== and per functional category ===", flush=True)
for c, g in t.groupby("coarse_selection_type"):
    if g.assay.nunique() < 8:
        continue
    decompose(g, str(c))

# The decisive comparison: is the relative advantage more stable than the absolute score? If not, the idea is dead.
print("\n=== absolute vs relative ===", flush=True)
t2 = t.copy()
t2["d"] = t2["r"]
var_abs = float(t2.groupby("assay")["r"].mean().var(ddof=1))
print(f"  absolute across-assay variance of the per-assay mean: {var_abs:.6f}", flush=True)
print(f"  relative across-assay variance (same scale):         {float(t.groupby('assay')['d'].mean().var(ddof=1)):.6f}",
      flush=True)

print("\n=== verdict ===", flush=True)
if k_all < 0.15:
    print(f"  kappa_d {k_all:.4f}: the relative advantage is almost entirely assay-idiosyncratic. Cross-assay shrinkage"
          " cannot work and the idea stops here.", flush=True)
elif k_all < 0.40:
    print(f"  kappa_d {k_all:.4f}: marginal. A grouped shrinkage (within category) is the only version worth one test.",
          flush=True)
else:
    print(f"  kappa_d {k_all:.4f}: the relative advantage is reproducible enough that shrinkage should help. PROCEED.",
          flush=True)
print("TAU2R_DONE", flush=True)
