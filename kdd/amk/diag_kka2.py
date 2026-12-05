"""Why is KKA2's wrapper residual -0.018 and invariant to three fixes?

The wrapper reproduces two assays to within seed noise and misses the largest one by 0.018 whatever is changed. This compares
the wrapper's per-fold scores against the experiment's, fold by fold, and reports what the experiment's selection chose, so the
divergence can be located rather than guessed at.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
NAME = "KKA2_KLEPN_Melnikov_2014"
WRAPPER = Path("/tmp/AAKG-M/submission/proteingym/baselines/aakg_single/compute_fitness.py")

pn = np.load(POOLED / f"{NAME}.npz", allow_pickle=True)
dms = pd.DataFrame({"mutant": np.asarray(pn["mutant"]).astype(str),
                    "DMS_score": np.asarray(pn["DMS_score"], float),
                    "fold_random_5": np.asarray(pn["fold_random_5"], np.int64)})
fp = torch.load(SITE / NAME / "features.pt", map_location="cpu", weights_only=False)
pos = np.asarray(fp["positions"], np.int64)
idx = {str(m): i for i, m in enumerate(fp["mutants"])}
mrow = np.array([idx.get(m, -1) for m in dms["mutant"]])
ok = np.where(mrow >= 0)[0]
print(f"assay {NAME}: {len(dms)} variants, {len(ok)} join the features", flush=True)
print(f"  distinct positions        {len(np.unique(pos[mrow[ok]]))}", flush=True)
print(f"  variants per position     {len(ok)/max(1,len(np.unique(pos[mrow[ok]]))):.1f}", flush=True)
print(f"  fold sizes                {np.bincount(dms['fold_random_5'].to_numpy())[:6].tolist()}", flush=True)

with tempfile.TemporaryDirectory() as td:
    d = Path(td) / f"{NAME}.csv"
    o = Path(td) / "pred.csv"
    dms.to_csv(d, index=False)
    r = subprocess.run([sys.executable, str(WRAPPER), "--dms_file", str(d), "--out", str(o),
                        "--assay", NAME, "--fold_column", "fold_random_5",
                        "--feature_dir", str(SITE), "--side_dir", str(SIDE), "--struct_dir", str(STRUCT)],
                       capture_output=True, text=True)
    print(f"  wrapper exit {r.returncode}", flush=True)
    if r.returncode != 0:
        print((r.stdout + r.stderr)[-1500:], flush=True)
        raise SystemExit
    pred = pd.read_csv(o)
j = dms.merge(pred, on="mutant", how="inner").dropna(subset=["predicted_fitness"])

print("\n  per fold: wrapper vs the experiment's own fold score", flush=True)
rel = pd.read_csv(R / "kdd_out" / "select_0_s0.csv")
for f in sorted(j["fold_random_5"].unique()):
    g = j[j.fold_random_5 == f]
    if len(g) < 8:
        continue
    w = spearmanr(g["predicted_fitness"], g["DMS_score"]).correlation
    print(f"    fold {f}: wrapper {w:.6f}  n={len(g)}", flush=True)

exp = rel[(rel.assay == NAME) & (rel.cfg == "top5_avg")]
print(f"\n  experiment top5_avg over all folds: {exp['r'].mean():.6f} ({len(exp)} rows)", flush=True)
print(f"  wrapper mean over folds:            {np.mean([spearmanr(g['predicted_fitness'], g['DMS_score']).correlation for _, g in j.groupby('fold_random_5') if len(g) >= 8]):.6f}", flush=True)
print("KKA2_DIAG_DONE", flush=True)
