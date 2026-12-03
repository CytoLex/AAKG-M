"""Where does the structural block help, and where does the method lose to Kermut?

The per-assay decomposition showed the entire deficit against Kermut sits in the Activity category. This asks the
complementary question of the ablation: does the structural block help Activity as much as it helps the others, or is the
method's problem and its gain concentrated in different places?

Usage: python3 category_decomp.py <kdd_out dir>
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
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        rows.append({"assay": assay, "scheme": scheme, "Kermut": r})
kerm = pd.DataFrame(rows).groupby("assay")["Kermut"].mean()

parts = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("struct_*.csv"))], ignore_index=True)
per = parts.groupby(["cfg", "assay"])["r"].mean().unstack(0).join(kerm, how="inner")
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
print(f"assays {len(per)}", flush=True)

print("\n=== structural gain by category (struct_nbhd - base) ===", flush=True)
for c, g in per.dropna(subset=["base", "struct_nbhd"]).groupby("coarse_selection_type"):
    d = g["struct_nbhd"] - g["base"]
    print(f"  {str(c):22s} n={len(g):3d}  gain {d.mean():+.4f}  median {d.median():+.4f}  "
          f"wins {int((d>0).sum())}/{len(g)}", flush=True)

print("\n=== method vs Kermut by category ===", flush=True)
for c, g in per.dropna(subset=["Kermut", "struct_nbhd"]).groupby("coarse_selection_type"):
    d = g["struct_nbhd"] - g["Kermut"]
    print(f"  {str(c):22s} n={len(g):3d}  diff {d.mean():+.4f}  wins {int((d>0).sum())}/{len(g)}", flush=True)

print("\n=== structural gain by scheme ===", flush=True)
m = parts[parts.cfg.isin(["base", "struct_nbhd"])].groupby(["cfg", "scheme", "assay"])["r"].mean().unstack(0)
m = m.dropna()
for s, g in m.groupby("scheme"):
    d = g["struct_nbhd"] - g["base"]
    print(f"  {s:20s} n={len(g):4d}  gain {d.mean():+.4f}  wins {int((d>0).sum())}", flush=True)
print("CATEGORY_DONE", flush=True)
