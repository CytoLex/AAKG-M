"""Score files for the official ProteinGym script, built from the length-scale sweep.

The sweep records per-fold Spearman for every (configuration, ridge) cell, which is exactly what the official script's
input needs once averaged over a scheme's folds. This emits one score file per configuration of interest.

Usage: python3 official_from_sweep.py <dir holding ls_*.csv> <out dir>
"""
import glob
import sys
from pathlib import Path

import pandas as pd

# name -> (cfg, ridge)
WANT = {
    "AMK-best":        ("ls0.5", 0.30),   # best static: length scale 0.5, no pooled block, finer ridge
    "AMK-ls1-l03":     ("ls1",   0.30),   # the release configuration, only the ridge changed
    "AMK-release":     ("ls1",   0.10),   # what the release numbers currently use
    "AMK-pooled-l03":  ("ls1+pooled", 0.30),
    "AMK-pooled":      ("ls1+pooled", 0.10),
}


def main():
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(str(src / "ls_*.csv")))
    if not files:
        raise SystemExit(f"no ls_*.csv under {src}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    print(f"rows {len(df)} | assays {df.assay.nunique()} | files {len(files)}", flush=True)
    for name, (cfg, lam) in WANT.items():
        sel = df[(df.cfg == cfg) & (df.ridge == lam)]
        if sel.empty:
            print(f"  {name}: missing {cfg} at lambda {lam}", flush=True)
            continue
        g = sel.groupby(["assay", "scheme"])["r"].mean().reset_index()
        g.insert(0, "model_name", name)
        g = g.rename(columns={"assay": "DMS_id", "scheme": "fold_variable_name", "r": "Spearman"})
        g["MSE"] = 0.0
        g[["model_name", "DMS_id", "fold_variable_name", "Spearman", "MSE"]].to_csv(
            out / f"score_{name}.csv", index=False)
        print(f"  {name:16s} {len(g):4d} rows  mean {g.Spearman.mean():.6f}", flush=True)
    print("SCOREFILES_DONE", flush=True)


if __name__ == "__main__":
    main()
