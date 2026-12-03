"""Where the final method's lead over Kermut comes from, per category and per split scheme."""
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
kr = []
for (assay, scheme), g in b.groupby(["assay", "scheme"]):
    g = g.dropna(subset=["Kermut", "y"])
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        kr.append({"assay": assay, "scheme": scheme, "Kermut": r})
kerm_unit = pd.DataFrame(kr)

frames = []
for sd in sorted({int(f.stem.rsplit("_s", 1)[1]) for f in SRC.glob("select_*_s*.csv")}):
    d = pd.concat([pd.read_csv(f) for f in sorted(SRC.glob(f"select_*_s{sd}.csv"))], ignore_index=True)
    d = d[d.cfg == "top5_avg"][["assay", "scheme", "r"]].rename(columns={"r": f"m{sd}"})
    frames.append(d.set_index(["assay", "scheme"]))
m = pd.concat(frames, axis=1).mean(axis=1).rename("method").reset_index()
tab = m.merge(kerm_unit, on=["assay", "scheme"], how="inner")
tab["diff"] = tab["method"] - tab["Kermut"]
tab = tab.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])
print(f"units {len(tab)} | assays {tab.assay.nunique()}", flush=True)

print("\n=== final method vs Kermut, by split scheme ===", flush=True)
for s, g in tab.groupby("scheme"):
    print(f"  {s:20s} n={len(g):4d}  method {g.method.mean():.4f}  Kermut {g.Kermut.mean():.4f}  "
          f"diff {g['diff'].mean():+.4f}  wins {int((g['diff']>0).sum())}/{len(g)}", flush=True)

per = tab.groupby("assay")[["method", "Kermut"]].mean()
per["diff"] = per["method"] - per["Kermut"]
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]])
print("\n=== by category (per assay) ===", flush=True)
for c, g in per.groupby("coarse_selection_type"):
    print(f"  {str(c):22s} n={len(g):3d}  method {g.method.mean():.4f}  Kermut {g.Kermut.mean():.4f}  "
          f"diff {g['diff'].mean():+.4f}  wins {int((g['diff']>0).sum())}/{len(g)}", flush=True)
wins = int((per["diff"] > 0).sum())
print(f"\nper assay: wins {wins} | losses {len(per)-wins} | mean diff {per['diff'].mean():+.6f} | "
      f"sd {per['diff'].std():.6f}", flush=True)
print("FINAL_DECOMP_DONE", flush=True)
