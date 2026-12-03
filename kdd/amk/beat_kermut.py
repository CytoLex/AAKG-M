"""Is the best enriched configuration actually ahead of Kermut, or only on the point estimate?

Paired bootstrap of every enrichment configuration against Kermut's per-assay correlation, which is recomputed from the
released out-of-fold bundle on the same variants and the same folds.

Usage: python3 beat_kermut.py <kdd_out dir> [n_boot]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
BUNDLE = R / "cytolex-aakg-ablation-1103-v1" / "data" / "oof_bundle.csv.gz"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"

b = pd.read_csv(BUNDLE).rename(columns={"target": "y"})
ref = pd.read_csv(REF).set_index("DMS_id")
rows = []
for (assay, scheme), g in b.groupby(["assay", "scheme"]):
    g = g.dropna(subset=["Kermut", "y"])
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        rows.append({"assay": assay, "scheme": scheme, "Kermut": r})
kerm = pd.DataFrame(rows).groupby("assay")["Kermut"].mean()

parts = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("enrich_*.csv"))], ignore_index=True)
per = parts.groupby(["cfg", "assay"])["r"].mean().unstack(0).join(kerm, how="inner")
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
print(f"assays {len(per)} | configs {sorted(c for c in per.columns if c not in ('UniProt_ID','coarse_selection_type'))}",
      flush=True)


def agg(v, u, c):
    s = pd.DataFrame({"v": np.asarray(v, float), "u": np.asarray(u).astype(str), "c": np.asarray(c).astype(str)})
    return float(s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean())


u = per["UniProt_ID"].astype(str).to_numpy()
cat = per["coarse_selection_type"].astype(str).to_numpy()
k = per["Kermut"].to_numpy(float)
print(f"  Kermut  {agg(k, u, cat):.6f}", flush=True)
rng = np.random.default_rng(20261203)
idx = np.arange(len(per))
for cfg in [c for c in per.columns if c not in ("UniProt_ID", "coarse_selection_type", "Kermut")]:
    m = per[cfg].to_numpy(float)
    ok = np.isfinite(m)
    if ok.sum() < 50:
        continue
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(np.where(ok)[0], size=int(ok.sum()), replace=True)
        d = agg(m[pick], u[pick], cat[pick]) - agg(k[pick], u[pick], cat[pick])
        if np.isfinite(d):
            diffs.append(d)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    print(f"  {cfg:12s} {agg(m[ok], u[ok], cat[ok]):.6f}  - Kermut {agg(m[ok],u[ok],cat[ok]) - agg(k[ok],u[ok],cat[ok]):+.6f}"
          f"  CI [{lo:+.6f}, {hi:+.6f}]  P(>0) {float((diffs > 0).mean()):.3f}  n={int(ok.sum())}", flush=True)
print("BEAT_DONE", flush=True)
