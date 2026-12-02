"""Build the score files the official ProteinGym script consumes, for the two configurations.

The official script takes (model_name, DMS_id, fold_variable_name, Spearman, MSE) -- one row per assay and split scheme --
and does the aggregation itself. This turns the per-fold sweep output into that shape: mean Spearman over the five folds
of a scheme, per assay.

Usage: python3 release_official.py <dir holding ksweep_*.csv> <out dir>
"""
import glob
import sys
from pathlib import Path

import pandas as pd

CONFIGS = {
    "AMK-release": dict(block="per_site", mean="llr", ind="none", norm="active"),
    "AMK-shipped": dict(block="per_site", mean="constant", ind="both", norm="fixed"),
    "AMK-pooled": dict(block="pooled", mean="llr", ind="none", norm="active"),
}
LAMBDA = 0.1


def main():
    src = Path(sys.argv[1])
    out = Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    files = sorted(glob.glob(str(src / "ksweep_*.csv")))
    if not files:
        raise SystemExit(f"no ksweep_*.csv under {src}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    print(f"rows {len(df)} | assays {df.assay.nunique()} | shards {len(files)}", flush=True)
    for name, cfg in CONFIGS.items():
        sel = df
        for col, val in cfg.items():
            sel = sel[sel[col] == val]
        sel = sel[sel.ridge == LAMBDA]
        if sel.empty:
            print(f"  {name}: nothing to write", flush=True)
            continue
        # the official script wants one row per assay and scheme: average over that scheme's folds
        g = sel.groupby(["assay", "scheme"])["r"].mean().reset_index()
        g.insert(0, "model_name", name)
        g = g.rename(columns={"assay": "DMS_id", "scheme": "fold_variable_name", "r": "Spearman"})
        g["MSE"] = 0.0
        path = out / f"score_{name}.csv"
        g[["model_name", "DMS_id", "fold_variable_name", "Spearman", "MSE"]].to_csv(path, index=False)
        print(f"  {name:14s} {len(g):4d} rows -> {path.name}  mean Spearman {g.Spearman.mean():.6f}", flush=True)
    print("SCOREFILES_DONE", flush=True)


if __name__ == "__main__":
    main()
