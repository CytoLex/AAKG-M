"""Is there a between-assay component worth shrinking toward?

The proposed fix for "selection fails when n is small" is empirical-Bayes shrinkage of the selection statistic toward the
candidate's average over other assays: theta_tilde = kappa * theta_hat + (1-kappa) * theta_bar, with kappa = tau^2/(tau^2+sigma^2).
If tau^2 is near zero for the candidates, kappa collapses to zero, the estimate becomes the global average, and that has already
been measured at -0.0014. So this is a cheap go/no-go.

Decompose the observed per-assay score of each candidate into a between-assay component and sampling noise:

  Var(r_ac) over assays  =  tau^2_c  +  sigma^2_c
  sigma^2_c estimated from the within-(assay, scheme) variance across folds, which is pure sampling noise

and report kappa_c. Also report the honest ceiling: the fraction of the observed variance that is between-assay signal.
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
if not frames:
    print("no selection rows", flush=True)
    raise SystemExit(1)
t = pd.concat(frames, ignore_index=True)
t = t[t.assay.isin(ref.index)]
print(f"rows {len(t)} | assays {t.assay.nunique()} | configs {t.cfg.nunique()}", flush=True)

rows = []
for cfg, g in t.groupby("cfg"):
    # between-assay variance of the candidate's observed score
    per = g.groupby("assay")["r"].mean()
    if len(per) < 30:
        continue
    var_obs = float(per.var(ddof=1))
    # sampling noise: variance across folds within (assay, scheme), averaged
    within = g.groupby(["assay", "scheme"])["r"].var(ddof=1)
    sigma2 = float(within.mean()) if within.notna().any() else np.nan
    tau2 = max(0.0, var_obs - sigma2 / 1.0)
    kappa = tau2 / (tau2 + sigma2) if (tau2 + sigma2) > 0 else np.nan
    rows.append({"cfg": cfg, "n_assay": len(per), "var_obs": var_obs, "sigma2": sigma2,
                 "tau2": tau2, "kappa": kappa, "mean_r": float(per.mean())})
df = pd.DataFrame(rows).sort_values("kappa", ascending=False)
df.to_csv(SRC / "tau2.csv", index=False)

print("\n=== the ceiling on shrinkage ===", flush=True)
print(f"  median sigma^2 (fold noise)  {df.sigma2.median():.6f}", flush=True)
print(f"  median tau^2  (between assay) {df.tau2.median():.6f}", flush=True)
print(f"  median kappa                 {df.kappa.median():.4f}", flush=True)
print(f"  kappa > 0.3                   {int((df.kappa > 0.3).sum())}/{len(df)}", flush=True)

print("\n=== the configs with the most between-assay signal ===", flush=True)
print(df.head(10)[["cfg", "n_assay", "var_obs", "sigma2", "tau2", "kappa", "mean_r"]].to_string(index=False), flush=True)
print("\n=== the configs a shrinkage would abandon (kappa near 0) ===", flush=True)
print(df.tail(5)[["cfg", "n_assay", "var_obs", "sigma2", "tau2", "kappa", "mean_r"]].to_string(index=False), flush=True)

# The decisive framing: is kappa large enough that shrinkage is not the global average in disguise?
print("\n=== verdict ===", flush=True)
med = float(df.kappa.median())
if med < 0.15:
    print(f"  kappa median {med:.4f} is too small: shrinkage reduces to the global average, already measured at -0.0014."
          " STOP.", flush=True)
elif med < 0.40:
    print(f"  kappa median {med:.4f} is marginal: shrinkage would move the estimate a little. Worth one bounded test, no more.",
          flush=True)
else:
    print(f"  kappa median {med:.4f} is substantial: cross-assay evidence is worth shrinking toward. PROCEED.", flush=True)
print("TAU2_DONE", flush=True)
