"""All three top-k fractions by functional category for the single model, as figure data."""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")

frames = []
for f in sorted((R / "kdd_out").glob("select_*_s0.csv")):
    d = pd.read_csv(f)
    if "cfg" in d and (d.cfg == "topk").any():
        frames.append(d[d.cfg == "topk"])
t = pd.concat(frames, ignore_index=True)
t = t[t.assay.isin(ref.index)]
per = t.groupby(["assay", "scheme", "frac"])["tk"].mean().groupby(["assay", "frac"]).mean().reset_index()
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])
# per-assay: the convention the rest of the paper and the model card use
out = per.groupby(["coarse_selection_type", "frac"])["tk"].mean().unstack()
print("=== PER ASSAY ===", flush=True)
tmp = out.copy(); tmp.columns = [f"top{int(c*100)}" for c in tmp.columns]
print(tmp.round(4).to_string(), flush=True)
for cat in tmp.index:
    r = tmp.loc[cat]
    print(f'    "{cat}": ({r.get("top1", float("nan")):.4f}, {r.get("top5", float("nan")):.4f}, '
          f'{r.get("top10", float("nan")):.4f}),', flush=True)
# and per UniProt, for reference
unit = per.groupby(["UniProt_ID", "coarse_selection_type", "frac"])["tk"].mean().reset_index()
out = unit.groupby(["coarse_selection_type", "frac"])["tk"].mean().unstack()
print("\n=== PER UNIPROT (for reference) ===", flush=True)
out.columns = [f"top{int(c*100)}" for c in out.columns]
counts = unit.groupby("coarse_selection_type")["UniProt_ID"].nunique()
out["n_units"] = counts
print(out.round(4).to_string(), flush=True)
print("\n=== python literals for the figure ===", flush=True)
for cat in out.index:
    r = out.loc[cat]
    print(f'    "{cat}": ({r.get("top1", float("nan")):.4f}, {r.get("top5", float("nan")):.4f}, '
          f'{r.get("top10", float("nan")):.4f}),', flush=True)
print("TOPKCAT_DONE", flush=True)
