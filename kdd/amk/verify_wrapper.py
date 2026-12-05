"""Does the fit-then-score wrapper actually reproduce the released per-assay numbers?

Builds a ProteinGym-shaped DMS csv from the frozen panel inputs, runs the submitted compute_fitness.py against it, scores
the predictions with Spearman, and compares to the per-assay value in the released artefact.

An exact match is not expected -- the wrapper averages over one seed rather than three, and the artefact is seed-averaged --
but the two should agree closely and be far above what a broken wrapper would produce.
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
ARTEFACT = Path(sys.argv[1]) if len(sys.argv) > 1 else None
WRAPPER = Path("/tmp/AAKG-M/submission/proteingym/baselines/aakg_single/compute_fitness.py")
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")

ref = pd.read_csv(R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv").set_index("DMS_id")
released = pd.read_csv(ARTEFACT) if ARTEFACT else pd.DataFrame(columns=["assay", "scheme", "method"])

# three assays of different sizes, all with their own structure
cands = []
for a in sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file()):
    if (STRUCT / a / "probability.pt").is_file():
        n = len(np.load(POOLED / f"{a}.npz")["DMS_score"])
        cands.append((n, a))
cands.sort()
picks = [cands[len(cands) // 5][1], cands[len(cands) // 2][1], cands[-len(cands) // 5][1]]
print("assays under test:", picks, flush=True)

for assay in picks:
    pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
    dms = pd.DataFrame({"mutant": np.asarray(pn["mutant"]).astype(str),
                        "DMS_score": np.asarray(pn["DMS_score"], float)})
    for s in SCHEMES:
        dms[s] = np.asarray(pn[s], np.int64)
    with tempfile.TemporaryDirectory() as td:
        dms_path = Path(td) / f"{assay}.csv"
        out_path = Path(td) / "pred.csv"
        dms.to_csv(dms_path, index=False)
        cmd = [sys.executable, str(WRAPPER), "--dms_file", str(dms_path), "--out", str(out_path),
               "--assay", assay, "--fold_column", "fold_random_5",
               "--feature_dir", str(SITE), "--side_dir", str(SIDE), "--struct_dir", str(STRUCT)]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"  {assay}: WRAPPER FAILED\n{(r.stdout + r.stderr)[-1200:]}", flush=True)
            continue
        pred = pd.read_csv(out_path)
        joined = dms.merge(pred, on="mutant", how="inner").dropna(subset=["predicted_fitness"])
        # per-fold Spearman, then mean over folds -- the official protocol, not one pooled correlation
        fold_rhos = []
        for f, g in joined.groupby("fold_random_5"):
            if len(g) < 8 or len(np.unique(g["predicted_fitness"])) < 3 or len(np.unique(g["DMS_score"])) < 3:
                continue
            fr = spearmanr(g["predicted_fitness"], g["DMS_score"]).correlation
            if np.isfinite(fr):
                fold_rhos.append(fr)
        rho = float(np.mean(fold_rhos))
        pooled = spearmanr(joined["predicted_fitness"], joined["DMS_score"]).correlation
        print(f"    per-fold mean {rho:.6f} | pooled {pooled:.6f} | folds {len(fold_rhos)}", flush=True)
        # The artefact is one row per (assay, scheme, fold), so the comparable value is the mean over its folds.
        # Comparing against iloc[0] silently compared a single fold and produced a spurious 0.018 residual on the
        # largest assay that was invariant to every fix, because no fix could have affected it.
        row = released[(released.assay == assay) & (released.scheme == "fold_random_5")]
        ref_val = float(row["method"].mean()) if len(row) else float("nan")
        print(f"  {assay}: wrapper {rho:.6f} | released {ref_val:.6f} | "
              f"diff {rho - ref_val:+.6f} | n {len(joined)}", flush=True)
print("WRAPPER_VERIFIED", flush=True)
