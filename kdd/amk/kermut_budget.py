"""At a fixed experimental budget, does our ranking buy a better candidate set than Kermut's?

The paper reports a lift over a random ordering. The decision a laboratory makes is whether to switch predictors, and that is a paired
comparison at the same budget on the same folds against the baseline's own ranking.

Our per-variant predictions are in `pred_*.csv` from the joint runs; Kermut's are in the panel's released out-of-fold file. Both are keyed by
assay, scheme, variant and fold, and both are scored against the same targets.
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
BASE = R / "cytolex-structure-D-full217-20261006-v1" / "RESULTS" / "oof_predictions.csv"
BUDGETS = (10, 20, 50)

ours = pd.concat([pd.read_csv(f, usecols=["assay", "scheme", "fold", "mutant", "pred", "true"])
                  for f in sorted((R / "kdd_out").glob("pred_*.csv"))], ignore_index=True)
ours = ours.rename(columns={"mutant": "variant", "pred": "ours"})
print(f"ours  {len(ours)} rows | {ours.assay.nunique()} assays", flush=True)

base = pd.read_csv(BASE, usecols=["assay", "scheme", "variant", "fold", "Kermut_raw", "D_raw"])
print(f"base  {len(base)} rows | {base.assay.nunique()} assays", flush=True)

m = ours.merge(base, on=["assay", "scheme", "variant", "fold"], how="inner")
print(f"joined {len(m)} rows | {m.assay.nunique()} assays", flush=True)
if m.empty:
    raise SystemExit("join produced nothing")

rows = []
for (assay, scheme, fold), g in m.groupby(["assay", "scheme", "fold"]):
    if len(g) < 40:
        continue
    y = (g["true"] - g["true"].mean()) / (g["true"].std() + 1e-12)
    for b in BUDGETS:
        if b >= len(g):
            continue
        o = y.to_numpy()[np.argsort(-g["ours"].to_numpy())[:b]]
        k = y.to_numpy()[np.argsort(-g["Kermut_raw"].to_numpy())[:b]]
        d = y.to_numpy()[np.argsort(-g["D_raw"].to_numpy())[:b]]
        rows.append({"assay": assay, "scheme": scheme, "fold": fold, "budget": b,
                     "ours": float(o.mean()), "kermut": float(k.mean()), "D": float(d.mean()),
                     "ours_hit": float((o > 1).mean()), "kermut_hit": float((k > 1).mean())})
df = pd.DataFrame(rows)
print(f"cells {len(df)} | assays {df.assay.nunique()}", flush=True)
for b, g in df.groupby("budget"):
    per = g.groupby("assay")[["ours", "kermut", "D", "ours_hit", "kermut_hit"]].mean()
    dk = per["ours"] - per["kermut"]
    dd = per["ours"] - per["D"]
    print(f"\n  budget {b}:", flush=True)
    print(f"    ours {per['ours'].mean():+.4f} | Kermut {per['kermut'].mean():+.4f} | D {per['D'].mean():+.4f}", flush=True)
    print(f"    ours − Kermut  {dk.mean():+.4f}, better in {int((dk>0).sum())}/{len(dk)} assays, "
          f"p={stats.wilcoxon(dk).pvalue:.4f}", flush=True)
    print(f"    ours − D       {dd.mean():+.4f}, better in {int((dd>0).sum())}/{len(dd)} assays, "
          f"p={stats.wilcoxon(dd).pvalue:.4f}", flush=True)
    print(f"    high-effect: ours {per['ours_hit'].mean():.4f} | Kermut {per['kermut_hit'].mean():.4f}", flush=True)
print("KERMUT_BUDGET_DONE", flush=True)
