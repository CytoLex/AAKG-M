"""How the learned component's value depends on labels and on how many positions those labels cover.

The two knobs are separate: a budget keeps fewer variants spread over the same positions, and a site cap keeps the positions few while
covering all their variants. Comparing a budget of 128 against a budget of 512 answers the first; comparing a cap of 8 positions against 20
answers the second at full label count.
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")


def official(g):
    return g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean().groupby(level=1).mean().mean()


print(f"{'setting':16s} {'base':>9s} {'factored':>9s} {'MLP':>9s} {'f-base':>9s} {'m-base':>9s} {'f-m':>9s} {'p(f-m)':>8s} {'n':>5s}")
for d in sorted(glob.glob(str(R / "budget" / "*"))):
    fs = sorted(glob.glob(f"{d}/envsub_*.csv"))
    if len(fs) < 4:
        continue
    t = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True).rename(columns={"sch": "scheme"})
    t = t[t.assay.isin(ref.index)].drop_duplicates(subset=["assay", "scheme", "rep", "sup"], keep="last")
    t = t[t.sup == "query"]
    per = t.groupby(["assay", "scheme", "rep"])["r"].mean().reset_index()
    per = per.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])
    piv = per.pivot_table(index="assay", columns="rep", values="r")
    if not {"none", "envsub", "mlp"} <= set(piv.columns):
        print(f"{Path(d).name:16s} missing arms: {sorted(piv.columns)}")
        continue
    agg = {r: official(per[per.rep == r]) for r in per.rep.unique()}
    f = (piv["envsub"] - piv["none"]).dropna()
    m = (piv["mlp"] - piv["none"]).dropna()
    fm = (piv["envsub"] - piv["mlp"]).dropna()
    try:
        p = stats.wilcoxon(fm).pvalue
    except Exception:
        p = float("nan")
    print(f"{Path(d).name:16s} {agg.get('none',float('nan')):9.6f} {agg.get('envsub',float('nan')):9.6f} "
          f"{agg.get('mlp',float('nan')):9.6f} {f.mean():+9.6f} {m.mean():+9.6f} {fm.mean():+9.6f} {p:8.4f} {len(fm):5d}",
          flush=True)
print("AGG_BUDGET_DONE", flush=True)
