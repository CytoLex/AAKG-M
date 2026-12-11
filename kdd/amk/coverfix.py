"""Why do 16 of 217 assays have no predictions, and can the join be relaxed?

The prediction files come from a three-way variant-string join: the compact embedding npz, the per-site feature file and the side tensor.
An assay is dropped when any of those disagrees. This reports which filter removes which assay so the decision is made rather than assumed.
"""
import glob
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE2 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
ADAPT = R / "kdd_out" / "adaptmeta12feats0"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
ref = pd.read_csv(REF).set_index("DMS_id")

have = set()
for f in sorted((R / "kdd_out").glob("pred_*.csv")):
    have |= set(pd.read_csv(f, usecols=["assay"])["assay"].unique())
missing = sorted(set(ref.index) - have)
print(f"predictions cover {len(have)} | missing {len(missing)}", flush=True)

for a in missing:
    reasons, n = [], 0
    try:
        fp = torch.load(SITE / a / "features.pt", map_location="cpu", weights_only=False)
        e = np.load(POOLED / f"{a}.npz", allow_pickle=True)
        mut = np.asarray(e["mutant"]).astype(str)
        n = len(mut)
        idx = {str(m): i for i, m in enumerate(fp["mutants"])}
        row = np.array([idx.get(m, -1) for m in mut])
        ok = np.where(row >= 0)[0]
        if len(ok) < n:
            reasons.append(f"feature-join {len(ok)}/{n}")
        if len(ok) < 100:
            reasons.append("below the 100-row floor")
        sraw = torch.load(SIDE / f"{a}.pt", map_location="cpu", weights_only=False)
        si = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([si.get(m, -1) for m in mut[ok]])
        if (srow < 0).any():
            reasons.append(f"side-join {int((srow>=0).sum())}/{len(ok)}")
        if not (ADAPT / f"{a}.npz").is_file():
            reasons.append("no projection features")
        s2 = np.load(SITE2 / f"{a}.npz", allow_pickle=True)
        if len(np.asarray(s2["mutant"])) != len(mut):
            reasons.append(f"site2 rows {len(np.asarray(s2['mutant']))} vs {n}")
    except Exception as exc:
        reasons.append(f"{type(exc).__name__}")
    cat = ref.loc[a, "coarse_selection_type"] if a in ref.index else "?"
    print(f"  {a[:42]:44s} {str(cat)[:14]:15s} n={n:5d}  {'; '.join(reasons) if reasons else 'no reason found'}",
          flush=True)
print("COVERFIX_DONE", flush=True)
