"""Paired comparison against Kermut on the same folds.

Kermut's per-assay rank correlation is recomputed from the released out-of-fold bundle, so the comparison uses the same
variants, the same folds and the same official aggregation as this method's numbers. Anything else would be comparing a
number from one pipeline against a number from another.

Usage: python3 vs_kermut.py <kdd_out dir> [n_boot]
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
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3 or len(np.unique(g["y"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        rows.append({"assay": assay, "scheme": scheme, "r": r})
kerm = pd.DataFrame(rows).groupby("assay")["r"].mean().rename("Kermut")
print(f"Kermut computed on {len(kerm)} assays from the released bundle", flush=True)

parts = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("struct_*.csv"))], ignore_index=True)
per = parts.groupby(["cfg", "assay"])["r"].mean().unstack(0)
tab = per.join(kerm, how="inner").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
print(f"paired assays {len(tab)} | columns {sorted(tab.columns)}", flush=True)


def agg(v, u, c):
    s = pd.DataFrame({"v": np.asarray(v, float), "u": np.asarray(u).astype(str), "c": np.asarray(c).astype(str)})
    return float(s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean())


u = tab["UniProt_ID"].astype(str).to_numpy()
cat = tab["coarse_selection_type"].astype(str).to_numpy()
for col in [c for c in ("Kermut", "base", "struct_nbhd") if c in tab]:
    print(f"  {col:12s} {agg(tab[col].to_numpy(float), u, cat):.6f}", flush=True)

rng = np.random.default_rng(20261203)
idx = np.arange(len(tab))
for col in ("base", "struct_nbhd"):
    if col not in tab:
        continue
    m = tab[col].to_numpy(float)
    k = tab["Kermut"].to_numpy(float)
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(idx, size=len(idx), replace=True)
        d = agg(m[pick], u[pick], cat[pick]) - agg(k[pick], u[pick], cat[pick])
        if np.isfinite(d):
            diffs.append(d)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    print(f"  {col} - Kermut: {agg(m, u, cat) - agg(k, u, cat):+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  "
          f"P(>0) {float((diffs > 0).mean()):.3f}", flush=True)
print("VS_KERMUT_DONE", flush=True)
