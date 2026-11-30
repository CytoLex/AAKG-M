"""Optimal-transport fusion against the two rules the paper already compares.

In one dimension the Wasserstein-2 barycenter of a set of distributions has, as its quantile function, the weighted
average of the experts' quantile functions (Agueh & Carlier, 2011). That gives a third way to combine experts that is
neither the z-scored linear blend the paper ships nor the per-variant rank average it compares against:

  linear fusion      weighted sum of z-scored predictions
  rank averaging     mean over experts of each variant's within-assay rank
  OT barycenter      sort each expert within assay, average the sorted vectors to get the barycenter's order
                     statistics, then carry that ordering back to variants through the expert-rank consensus

The three are related but not identical, and the difference is measurable on the predictions we already have.

Run with AAKG_DATA pointing at the directory described in submission/oof/README.md.
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr

R = os.environ.get("AAKG_DATA", ".")
A = f"{R}/cytolex-aakg-ablation-1103-v1"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")

b = pd.read_csv(f"{A}/data/oof_bundle.csv.gz").rename(columns={"target": "y"})
ref = pd.read_csv(f"{A}/ref_slim.csv").set_index("DMS_id")
EXPERTS = ["D", "Kermut", "Kseq", "AMK"]
b = b.dropna(subset=EXPERTS + ["y"])


def official(rows):
    u = pd.DataFrame(rows, columns=["assay", "scheme", "r"]).join(
        ref[["UniProt_ID", "coarse_selection_type"]], on="assay")
    per = []
    for _, g in u.groupby("scheme"):
        a = g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean()
        per.append(a.groupby(level=1).mean().mean())
    return float(np.mean(per))


def zs(x):
    x = np.asarray(x, float)
    return (x - x.mean()) / (x.std() + 1e-12)


rows = {"linear": [], "rank": [], "barycenter": []}
for (aid, sch), g in b.groupby(["assay", "scheme"]):
    if len(g) < 20:
        continue
    y = g["y"].to_numpy(float)
    cols = [g[c].to_numpy(float) for c in EXPERTS]
    # 1. z-scored linear blend, equal weights
    lin = sum(zs(c) for c in cols) / len(cols)
    # 2. rank averaging: mean within-assay rank per variant
    rk = sum(rankdata(c) for c in cols) / len(cols)
    # 3. OT barycenter: average the sorted vectors, then order variants by the average of their normalized ranks.
    order = np.argsort(np.argsort(sum(rankdata(c) / len(c) for c in cols)))
    sorted_mean = np.mean([np.sort(c) for c in cols], axis=0)
    bar = sorted_mean[order]
    for name, s in (("linear", lin), ("rank", rk), ("barycenter", bar)):
        rows[name].append((aid, sch, spearmanr(s, y).correlation))
    if abs(spearmanr(bar, y).correlation - spearmanr(rk, y).correlation) > 1e-9:
        print("NOTE: barycenter and rank averaging differ in ranking for", aid, sch, flush=True)

for name in rows:
    print(f"{name:12s} {official(rows[name]):.6f}", flush=True)
print("OT BARYCENTER DONE", flush=True)
