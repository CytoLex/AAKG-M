"""Top-of-list recall for the single model, aggregated the way the paper reports it.

The rows with cfg="topk" carry the fraction of the true top 1/5/10 percent that falls inside the predicted top of the same
size, per (assay, scheme, fold). This averages the folds, then reports the mean over assays alongside the lift over a random
ranking, and the per-category split, which is where the deployment claim lives.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

SRC = Path(sys.argv[1])
R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"

ref = pd.read_csv(REF).set_index("DMS_id")
frames = []
for f in sorted(SRC.glob("select_*_s0.csv")):
    d = pd.read_csv(f)
    if "cfg" in d and (d.cfg == "topk").any():
        frames.append(d[d.cfg == "topk"])
if not frames:
    print("no top-k rows found", flush=True)
    raise SystemExit
t = pd.concat(frames, ignore_index=True)
print(f"rows {len(t)} | assays {t.assay.nunique()} | fractions {sorted(t.frac.unique())}", flush=True)
per = t.groupby(["assay", "scheme", "frac"])["tk"].mean().groupby(["assay", "frac"]).mean().reset_index()
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])

print("\n=== recall of the true top of the list ===", flush=True)
for f, g in per.groupby("frac"):
    m = g["tk"].mean()
    n_assay = g.assay.nunique()
    print(f"  top {int(f*100):2d}%: {m:.4f}  ({n_assay} assays)  "
          f"lift {m/f:.2f}x over a random ranking  (random would be {f:.2f})", flush=True)

print("\n=== by functional category ===", flush=True)
for (c, f), g in per.groupby(["coarse_selection_type", "frac"]):
    if f not in (0.05,):
        continue
    print(f"  {str(c):22s} top 5%: {g['tk'].mean():.4f}  lift {g['tk'].mean()/f:.2f}x  n={g.assay.nunique()}",
          flush=True)

print("\n=== by split scheme ===", flush=True)
raw = t[t.frac == 0.05].groupby(["scheme", "assay"])["tk"].mean().groupby("scheme").mean()
for s, v in raw.items():
    print(f"  {s:20s} top 5%: {v:.4f}  lift {v/0.05:.2f}x", flush=True)
print("TOPK_DONE", flush=True)
