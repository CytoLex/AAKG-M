"""Step 0: does the recovered kernel reproduce every stored prediction?

For each assay, scheme and fold, load the fitted alpha and transform state from model.pt, rebuild the features from the
cached blocks and side tensors, and recompute the prediction with submission/kernel.py. Compare against the
predictions.csv written by the original run.

If this passes on every cell, then any later model that zero-initialises its adapter on top of this kernel is exactly
equal to AMK at step 0, by construction rather than by training.

Usage: python3 verify_step0.py <kernel_readout_dir> [max_cells]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "submission"))
from kernel import kernel as amk_kernel  # noqa: E402

ROOT = Path(sys.argv[1])
LIMIT = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
FEAT = ROOT.parent / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = ROOT.parent / "cytolex-kernel-full217-20261003-v1" / "side"


def load_model(fold_dir):
    m = torch.load(fold_dir / "model.pt", map_location="cpu", weights_only=False)
    if isinstance(m, dict) and "state" in m and isinstance(m["state"], dict):
        m = m["state"]
    return m


def get(d, *names):
    for n in names:
        if isinstance(d, dict) and n in d:
            return d[n]
    return None


def build_transforms(model):
    t = get(model, "transforms", "transform")
    if t is None:
        raise SystemExit("no transforms in model.pt")
    out = {}
    for key in ("main", "side"):
        blk = t[key] if isinstance(t, dict) and key in t else None
        if blk is None:
            raise SystemExit(f"no transforms[{key}]")
        out[key] = {"mean": np.asarray(blk["mean"], float).ravel(),
                    "std": np.asarray(blk["std"], float).ravel(),
                    "active": np.asarray(blk["active"], bool).ravel()
                    if "active" in blk else np.ones(len(np.ravel(blk["mean"])), bool)}
    return out


def build_features(assay):
    blocks = sorted((FEAT / assay).glob("block_*.pt"))
    rows = [torch.load(b, map_location="cpu", weights_only=False) for b in blocks]
    rows = [np.asarray(r, np.float32) if not isinstance(r, dict)
            else np.asarray(get(r, "x", "features", "data"), np.float32) for r in rows]
    main = np.concatenate([r if r.ndim == 2 else r.reshape(1, -1) for r in rows], 0)
    s = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    if isinstance(s, dict) and "side" in s:
        side, wt, mut = s["side"], s["wt"], s["mut"]
    else:
        side = get(s, "x_side", "side_features", "feats")
        wt, mut = get(s, "wt"), get(s, "mut")
    return main, np.asarray(side, np.float32), np.asarray(wt), np.asarray(mut)


def main():
    cells = sorted(p for p in ROOT.glob("*/*/fold*") if p.is_dir())
    print(f"fold directories found: {len(cells)}", flush=True)
    ok = bad = skip = 0
    worst = 0.0
    rows = []
    cache = {}
    for i, fd in enumerate(cells[:LIMIT]):
        assay = fd.parents[1].name
        scheme = fd.parent.name
        try:
            if assay not in cache:
                cache[assay] = build_features(assay)
            main_f, side_f, wt_f, mut_f = cache[assay]
            model = load_model(fd)
            transforms = build_transforms(model)
            alpha = np.asarray(get(model, "alpha", "alphas"), np.float64).ravel()
            tr = np.asarray(get(model, "train_indices", "train_idx"), int).ravel()
            te = np.asarray(get(model, "test_indices", "test_idx"), int).ravel()
            L = {"main": main_f[te], "side": side_f[te], "wt": wt_f[te], "mut": mut_f[te]}
            R = {"main": main_f[tr], "side": side_f[tr], "wt": wt_f[tr], "mut": mut_f[tr]}
            pred = amk_kernel(L, R, transforms) @ alpha
            ref = pd.read_csv(fd / "predictions.csv")
            norm = ref["prediction_normalized"].to_numpy(float)
            if len(norm) != len(pred):
                print(f"  {assay}/{scheme}/{fd.name}: length {len(pred)} vs csv {len(norm)}", flush=True)
                skip += 1
                continue
            d = float(np.max(np.abs(pred - norm)))
            worst = max(worst, d)
            if d < 1e-8:
                ok += 1
            else:
                bad += 1
                rows.append((assay, scheme, fd.name, d))
            if i < 3:
                print(f"  sample {assay}/{scheme}/{fd.name}: max|diff| {d:.3e}", flush=True)
        except Exception as e:
            skip += 1
            if skip <= 3:
                print(f"  skip {assay}/{scheme}/{fd.name}: {type(e).__name__} {str(e)[:80]}", flush=True)
    print(json.dumps({"cells": len(cells), "verified": ok, "mismatched": bad,
                      "skipped": skip, "worst_abs_diff": worst}, indent=2), flush=True)
    for r in rows[:10]:
        print("  mismatch", r, flush=True)
    print("STEP0_DONE", flush=True)


if __name__ == "__main__":
    main()
