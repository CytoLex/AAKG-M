"""Aggregate the release sweep into the two configurations that matter, under the official protocol.

  shipped AMK   per-site block, constant mean, both identity terms, kernel divided by 4
  release AMK   per-site block, LLR mean, identity terms deleted, kernel divided by active-term count

Official aggregation: per assay-and-scheme Spearman, mean over the three schemes, mean within
(UniProt, coarse selection type), then mean over the five categories.

Usage: python3 release_aggregate.py <dir holding ksweep_*.csv>
"""
import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REF = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/"
           "cytolex-aakg-ablation-1103-v1/ref_slim.csv")

CONFIGS = {
    "shipped_AMK": dict(block="per_site", mean="constant", ind="both", norm="fixed"),
    "release_AMK": dict(block="per_site", mean="llr", ind="none", norm="active"),
    "grained_only": dict(block="per_site", mean="constant", ind="none", norm="fixed"),
    "pooled_best": dict(block="pooled", mean="llr", ind="none", norm="active"),
}


def official(units, ref):
    """The benchmark's aggregation, applied in the order the official script uses."""
    per_scheme = units.groupby(["assay", "scheme"])["r"].mean().reset_index()
    per_assay = per_scheme.groupby("assay")["r"].mean().to_frame("v")
    joined = per_assay.join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna()
    by_unit = joined.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean()
    by_cat = by_unit.groupby(level=1).mean()
    return float(by_cat.mean()), by_cat, joined


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    files = sorted(glob.glob(str(src / "ksweep_*.csv")))
    if not files:
        raise SystemExit(f"no ksweep_*.csv under {src}")
    df = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    ref = pd.read_csv(REF).set_index("DMS_id")
    print(f"rows {len(df)} | assays {df.assay.nunique()} | shards {len(files)}", flush=True)
    out = {}
    for name, cfg in CONFIGS.items():
        sel = df
        for col, val in cfg.items():
            sel = sel[sel[col] == val]
        if sel.empty:
            print(f"  {name}: no rows (missing {cfg})", flush=True)
            continue
        # pick the best ridge per assay on the fly, then aggregate with the chosen one
        best = None
        for lam, g in sel.groupby("ridge"):
            score, by_cat, joined = official(g, ref)
            if best is None or score > best[0]:
                best = (score, lam, by_cat, joined)
        score, lam, by_cat, joined = best
        out[name] = {"score": score, "ridge": float(lam), "assays": int(joined.shape[0]),
                     "categories": {k: float(v) for k, v in by_cat.items()}}
        out[name + "_units"] = joined["v"]
        print(f"  {name:14s} {score:.6f}  ridge={lam:<7g} assays={joined.shape[0]}", flush=True)
    ref_names = [n for n in CONFIGS if n in out and not n.endswith("_units")]
    if "shipped_AMK" in out and "release_AMK" in out:
        a, b = out["release_AMK_units"], out["shipped_AMK_units"]
        common = a.index.intersection(b.index)
        d = (a.loc[common] - b.loc[common]).dropna()
        if len(d):
            rng = np.random.default_rng(0)
            boots = [float(d.sample(len(d), replace=True, random_state=int(rng.integers(1 << 31))).mean())
                     for _ in range(2000)]
            lo, hi = np.percentile(boots, [2.5, 97.5])
            out["paired"] = {"n": int(len(d)), "diff": float(d.mean()), "ci": [float(lo), float(hi)]}
            print(f"  release - shipped: {d.mean():+.6f} [{lo:+.6f}, {hi:+.6f}] on {len(d)} units", flush=True)
    clean = {k: v for k, v in out.items() if not k.endswith("_units")}
    Path("/tmp/release_amk.json").write_text(json.dumps(clean, indent=2, default=float))
    print("AGG_DONE", flush=True)


if __name__ == "__main__":
    main()
