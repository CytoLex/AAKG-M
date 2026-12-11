"""Official aggregation for every arm of the 2x2, and the paired comparison against the base.

The control that decides whether the factorisation matters is the matched MLP: same three inputs, same width, same training, differing only
in that they enter through a learned non-linearity rather than as q(t) * (v_b - v_a).
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
dirs = sys.argv[1:] or ["full", "matchedmlp2"]
ref = pd.read_csv(REF).set_index("DMS_id")

frames = []
for d in dirs:
    fs = sorted(glob.glob(str(R / d / "envsub_*.csv")))
    if fs:
        frames.append(pd.concat([pd.read_csv(f) for f in fs], ignore_index=True))
        print(f"{d}: {len(fs)} files", flush=True)
if not frames:
    raise SystemExit("no result files")
t = pd.concat(frames, ignore_index=True)
t = t.rename(columns={"sch": "scheme"})
t = t[t.assay.isin(ref.index)]
# later runs win where the same (assay, scheme, rep, sup) appears twice
t = t.drop_duplicates(subset=["assay", "scheme", "rep", "sup"], keep="last")
print(f"rows {len(t)} | assays {t.assay.nunique()} | reps {sorted(t.rep.unique())}", flush=True)
print(f"schemes {sorted(t.scheme.unique())}", flush=True)

per = t.groupby(["assay", "scheme", "rep", "sup"])["r"].mean().reset_index()
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])


def official(g):
    return g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean().groupby(level=1).mean().mean()


print("\n=== official aggregate ===")
rows = []
for (rep, sup), g in per.groupby(["rep", "sup"]):
    rows.append((rep, sup, official(g), len(g)))
for rep, sup, sc, n in sorted(rows, key=lambda x: -x[2]):
    print(f"  {rep:12s} {sup:16s} {sc:.6f}  ({n} assays)", flush=True)

print("\n=== paired against none/query on the same assays ===")
base = per[(per.rep == "none") & (per.sup == "query")].set_index("assay")["r"]
for (rep, sup), g in per.groupby(["rep", "sup"]):
    if rep == "none":
        continue
    d = (g.set_index("assay")["r"] - base).dropna()
    if len(d) < 5:
        continue
    try:
        p = stats.wilcoxon(d).pvalue
    except Exception:
        p = float("nan")
    print(f"  {rep:12s} {sup:16s} {d.mean():+.6f}  wins {int((d>0).sum())}/{len(d)}  p={p:.4f}", flush=True)

print("\n=== the comparison that decides it: envsub against the matched MLP ===")
for sup in sorted(per.sup.unique()):
    a = per[(per.rep == "envsub") & (per.sup == sup)].set_index("assay")["r"]
    b = per[(per.rep == "mlp") & (per.sup == sup)].set_index("assay")["r"]
    d = (a - b).dropna()
    if len(d) < 5:
        print(f"  sup {sup}: too few pairs ({len(d)})")
        continue
    try:
        p = stats.wilcoxon(d).pvalue
    except Exception:
        p = float("nan")
    print(f"  sup {sup}: envsub - mlp {d.mean():+.6f}, better in {int((d>0).sum())}/{len(d)}, p={p:.4f}", flush=True)
print("AGG_2X2_DONE", flush=True)
