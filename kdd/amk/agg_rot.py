"""Does a per-position rotation harm the factored term more than the matched control?

The paper attributes the rotation loss to destroying a shared cross-position response frame. That claim needs the same intervention applied to
the control: if the MLP loses as much, the effect belongs to perturbing any representation rather than to the factorisation. The rotation is a
post-hoc transform of the frozen representation, so it is the same operation on both.
"""
import glob
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")

_frames = []
for _f in sorted(glob.glob(str(R / "rotain" / "envsub_*.csv"))):
    try:
        _d = pd.read_csv(_f)
    except Exception:
        print(f"skipped {Path(_f).name}: unreadable or empty", flush=True)
        continue
    if len(_d):
        _frames.append(_d)
    else:
        print(f"skipped {Path(_f).name}: zero rows", flush=True)
if not _frames:
    raise SystemExit("no usable rotation frames")
t = pd.concat(_frames, ignore_index=True)
t = t.rename(columns={"sch": "scheme"})
t = t[t.assay.isin(ref.index)].drop_duplicates(subset=["assay", "scheme", "rep", "sup"], keep="last")
print(f"rows {len(t)} | assays {t.assay.nunique()} | reps {sorted(t.rep.unique())}", flush=True)

per = t.groupby(["assay", "scheme", "rep", "sup"])["r"].mean().reset_index()
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])


def official(g):
    return g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean().groupby(level=1).mean().mean()


print("\n=== official aggregate, query loss ===")
for (rep, sup), g in per.groupby(["rep", "sup"]):
    if sup != "query":
        continue
    print(f"  {rep:14s} {official(g):.6f}  ({g.assay.nunique()} assays)", flush=True)

piv = per[per.sup == "query"].pivot_table(index="assay", columns="rep", values="r")
print("\n=== effect of the rotation, each rep against its own unrotated version ===")
for plain, rot in (("envsub", "envsub_rot"), ("mlp", "mlp_rot"), ("ordinary", "ordinary_rot")):
    if plain not in piv or rot not in piv:
        print(f"  {plain}: arm missing (has {sorted(piv.columns)})")
        continue
    d = (piv[rot] - piv[plain]).dropna()
    if len(d) < 5:
        continue
    try:
        p = stats.wilcoxon(d).pvalue
    except Exception:
        p = float("nan")
    print(f"  {plain:10s} rotated - plain {d.mean():+.6f}, better in {int((d>0).sum())}/{len(d)}, p={p:.4f}", flush=True)

print("\n=== the comparison that decides the attribution ===")
if {"envsub", "envsub_rot", "mlp", "mlp_rot"} <= set(piv.columns):
    loss_f = (piv["envsub_rot"] - piv["envsub"]).dropna()
    loss_m = (piv["mlp_rot"] - piv["mlp"]).dropna()
    d = (loss_f - loss_m).dropna()
    try:
        p = stats.wilcoxon(d).pvalue
    except Exception:
        p = float("nan")
    print(f"  rotation loss, factored {loss_f.mean():+.6f} | MLP {loss_m.mean():+.6f}", flush=True)
    print(f"  difference of the losses {d.mean():+.6f}, factored loses more in {int((d<0).sum())}/{len(d)}, p={p:.4f}", flush=True)
else:
    print("  one of the four arms is missing", flush=True)
print("AGG_ROT_DONE", flush=True)
