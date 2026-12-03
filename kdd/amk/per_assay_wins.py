"""Is the parity against Kermut uniform, or wins and losses cancelling?

The aggregate says the method and Kermut are indistinguishable. That can mean two very different things: close on every
assay, or far apart in both directions with the average cancelling. This decomposes the comparison.

Usage: python3 per_assay_wins.py <kdd_out dir>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SRC = Path(sys.argv[1])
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
        rows.append({"assay": assay, "scheme": scheme, "Kermut": r})
kerm = pd.DataFrame(rows)

parts = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("struct_*.csv"))], ignore_index=True)
mine = parts[parts.cfg == "struct_nbhd"][["assay", "scheme", "r"]].rename(columns={"r": "method"})
m = kerm.merge(mine, on=["assay", "scheme"], how="inner")
m["diff"] = m["method"] - m["Kermut"]
print(f"assay-scheme units {len(m)} | assays {m.assay.nunique()}", flush=True)

per = m.groupby("assay")[["method", "Kermut"]].mean()
per["diff"] = per["method"] - per["Kermut"]
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]])
wins = int((per["diff"] > 0).sum())
loss = int((per["diff"] < 0).sum())
print(f"\n=== per assay ({len(per)}) ===", flush=True)
print(f"  wins {wins} | losses {loss} | ties {len(per)-wins-loss}", flush=True)
print(f"  mean diff {per['diff'].mean():+.6f} | median {per['diff'].median():+.6f}", flush=True)
print(f"  sd {per['diff'].std():.6f} | IQR [{per['diff'].quantile(.25):+.4f}, {per['diff'].quantile(.75):+.4f}]",
      flush=True)
print(f"  |diff| > 0.05: {int((per['diff'].abs() > 0.05).sum())} assays | "
      f"> 0.10: {int((per['diff'].abs() > 0.10).sum())}", flush=True)

print("\n=== by category ===", flush=True)
for c, g in per.groupby("coarse_selection_type"):
    print(f"  {str(c):22s} n={len(g):3d}  method {g['method'].mean():.4f}  Kermut {g['Kermut'].mean():.4f}  "
          f"diff {g['diff'].mean():+.4f}  wins {int((g['diff']>0).sum())}/{len(g)}", flush=True)

print("\n=== by scheme ===", flush=True)
for s, g in m.groupby("scheme"):
    d = (g["method"] - g["Kermut"])
    print(f"  {s:20s} n={len(g):4d}  diff {d.mean():+.4f}  wins {int((d>0).sum())}", flush=True)

print("\n=== ten largest wins ===", flush=True)
for a, r in per["diff"].nlargest(10).items():
    print(f"  {a:38s} {r:+.4f}", flush=True)
print("\n=== ten largest losses ===", flush=True)
for a, r in per["diff"].nsmallest(10).items():
    print(f"  {a:38s} {r:+.4f}", flush=True)
print("WINS_DONE", flush=True)
