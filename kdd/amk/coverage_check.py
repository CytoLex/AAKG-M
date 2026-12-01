"""Why do some assays produce no rows in the kernel sweep?

Checks every assay in the panel for the three joins the sweep depends on -- pooled embeddings, features.pt, side tensor --
and reports the surviving row count at each step plus the smallest fold, so the failing step is named rather than guessed.

Usage: python3 coverage_check.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")

ref = pd.read_csv(REF)
panel = list(ref["DMS_id"])
report = []
for assay in panel:
    rec = {"assay": assay}
    pn = POOLED / f"{assay}.npz"
    fp = SITE / assay / "features.pt"
    sp = SIDE / f"{assay}.pt"
    rec["pooled"] = pn.is_file()
    rec["features"] = fp.is_file()
    rec["side"] = sp.is_file()
    if not all((rec["pooled"], rec["features"], rec["side"])):
        report.append(rec)
        continue
    try:
        d = np.load(pn, allow_pickle=True)
        mutant = np.asarray(d["mutant"]).astype(str)
        y = np.asarray(d["DMS_score"], np.float64)
        rec["n_pooled"] = int(len(mutant))
        rec["n_finite"] = int(np.isfinite(y).sum())
        f = torch.load(fp, map_location="cpu", weights_only=False)
        smut = [str(m) for m in f["mutants"]]
        rec["n_site"] = len(smut)
        sraw = torch.load(sp, map_location="cpu", weights_only=False)
        smut_side = np.asarray(sraw["mutants"]).astype(str)
        rec["n_side"] = int(len(smut_side))
        i_site = {m: i for i, m in enumerate(smut)}
        i_side = {m: i for i, m in enumerate(smut_side)}
        keep = np.array([i_site.get(m, -1) >= 0 for m in mutant])
        rec["after_site_join"] = int(keep.sum())
        keep2 = np.array([(i_site.get(m, -1) >= 0) and (i_side.get(m, -1) >= 0) for m in mutant])
        rec["after_side_join"] = int(keep2.sum())
        sizes = []
        for sch in SCHEMES:
            fold = np.asarray(d[sch], np.int64)[keep2]
            for k in range(5):
                sizes.append(int((fold == k).sum()))
        rec["min_fold"] = min(sizes) if sizes else 0
        rec["ok"] = rec["after_side_join"] >= 100 and rec["min_fold"] >= 50
    except Exception as e:
        rec["error"] = f"{type(e).__name__} {str(e)[:60]}"
        rec["ok"] = False
    report.append(rec)

df = pd.DataFrame(report)
df.to_csv("/tmp/coverage_report.csv", index=False)
bad = df[df.get("ok", False) != True] if "ok" in df else df
print(f"panel {len(df)} | ok {(df.get('ok') == True).sum() if 'ok' in df else 0} | failing {len(bad)}", flush=True)
cols = [c for c in ("assay", "pooled", "features", "side", "n_pooled", "n_site", "n_side",
                    "after_site_join", "after_side_join", "min_fold", "error") if c in df]
print(bad[cols].to_string(index=False), flush=True)
print("COVERAGE_DONE", flush=True)
