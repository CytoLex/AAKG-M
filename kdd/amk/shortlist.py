"""At a fixed experimental budget, what does the shortlist actually recover?

The paper reports a lift over a random ranking, which says the ordering carries information. It does not say whether a laboratory
buying twenty candidates gets better ones than a laboratory buying twenty from the baseline's ordering. This measures the thing a
purchase decision depends on: the quality of the selected set at a fixed size.
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
files = sorted((R / "kdd_out").glob("pred_*.csv"))
if not files:
    print("no prediction files", flush=True); raise SystemExit(1)
t = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
print(f"rows {len(t)} | assays {t.assay.nunique()} | files {len(files)}", flush=True)

BUDGETS = (10, 20, 50)
rows = []
for (assay, scheme, fold), g in t.groupby(["assay", "scheme", "fold"]):
    if len(g) < 40:
        continue
    g = g.dropna(subset=["pred", "true"])
    n = len(g)
    # normalise each fold's truth so folds are comparable before pooling
    y = (g["true"] - g["true"].mean()) / (g["true"].std() + 1e-12)
    order = np.argsort(-g["pred"].to_numpy())
    rng = np.random.default_rng(7)
    for b in BUDGETS:
        if b >= n:
            continue
        top = y.to_numpy()[order[:b]]
        rand = y.to_numpy()[rng.choice(n, size=b, replace=False)]
        rows.append({"assay": assay, "scheme": scheme, "fold": fold, "budget": b,
                     "top_mean": float(top.mean()), "rand_mean": float(rand.mean()),
                     "hit": float((top > 1.0).mean()), "rand_hit": float((rand > 1.0).mean())})
df = pd.DataFrame(rows)
print(f"cells {len(df)}", flush=True)
for b, g in df.groupby("budget"):
    per = g.groupby("assay")[["top_mean", "rand_mean", "hit", "rand_hit"]].mean()
    d = per["top_mean"] - per["rand_mean"]
    print(f"  budget {b:3d}: selected quality {per['top_mean'].mean():+.4f} vs random {per['rand_mean'].mean():+.4f} "
          f"| gain {d.mean():+.4f} | better than random in {int((d>0).sum())}/{len(d)} assays", flush=True)
    dh = per["hit"] - per["rand_hit"]
    print(f"            high-effect fraction {per['hit'].mean():.4f} vs {per['rand_hit'].mean():.4f} "
          f"| gain {dh.mean():+.4f}", flush=True)
print("SHORTLIST_DONE", flush=True)
