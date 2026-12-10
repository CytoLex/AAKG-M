"""Split the ranking into the part that orders SITES and the part that orders SUBSTITUTIONS within a site.

A model can be good at saying which positions are sensitive and bad at saying which substitution at a sensitive position is best, and
the aggregate Spearman averages the two into one number. Hou et al. established the distinction; this measures where our predictor
sits on it, from the predictions already saved.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
files = sorted((R / "kdd_out").glob("pred_*.csv"))
if not files:
    print("no prediction files", flush=True)
    raise SystemExit(1)
t = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
print(f"rows {len(t)} | assays {t.assay.nunique()} | schemes {sorted(t.scheme.unique())}", flush=True)

rows = []
for (assay, scheme, fold), g in t.groupby(["assay", "scheme", "fold"]):
    if len(g) < 30:
        continue
    # between-site: mean prediction and mean truth per position, then correlate across positions
    per_site = g.groupby("pos")[["pred", "true"]].mean()
    if len(per_site) >= 5 and len(np.unique(per_site["pred"])) >= 3:
        r_site = spearmanr(per_site["pred"], per_site["true"]).correlation
        if np.isfinite(r_site):
            rows.append({"assay": assay, "scheme": scheme, "fold": fold, "part": "between-site", "r": r_site})
    # within-site: centre both by position, then correlate the residuals
    cent = g.copy()
    cent["pred"] = cent["pred"] - cent.groupby("pos")["pred"].transform("mean")
    cent["true"] = cent["true"] - cent.groupby("pos")["true"].transform("mean")
    for pos, gg in cent.groupby("pos"):
        if len(gg) < 4 or len(np.unique(gg["pred"])) < 3:
            continue
        r = spearmanr(gg["pred"], gg["true"]).correlation
        if np.isfinite(r):
            rows.append({"assay": assay, "scheme": scheme, "fold": fold, "pos": pos,
                         "part": "within-site", "r": r})
df = pd.DataFrame(rows)
print(f"cells {len(df)}", flush=True)
for part, g in df.groupby("part"):
    # within-site rows are one per position, so average positions within an assay-fold before averaging assays
    per = g.groupby(["assay", "scheme", "fold"])["r"].mean().groupby("assay").mean()
    print(f"  {part:14s} mean {per.mean():.4f} over {len(per)} assays | median {per.median():.4f}", flush=True)
# how many assays are better at one than the other
piv = df.groupby(["part", "assay"])["r"].mean().unstack(0)
if {"between-site", "within-site"} <= set(piv.columns):
    d = piv["between-site"] - piv["within-site"]
    print(f"\n  between minus within: mean {d.mean():+.4f}, assays where between is better {int((d>0).sum())}/{d.notna().sum()}",
          flush=True)
print("SITE_DECOM_DONE", flush=True)
