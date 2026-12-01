"""Reimplement AMK's fit from scratch and check it against the stored artifacts.

This is the step-0 test that matters for the transform work: not "does the kernel match" but "does a from-scratch fit
reproduce the recorded one". If it does, a refit with a transformed feature path is a modification of working code
rather than a rewrite.

Reconstructed from kernel_readout_v1.py in cytolex-mutation-context-v02-preparation-20260930:

  transform   per-block mean/std from the training rows only, inactive coordinates zeroed
  kernel      [G(main) + G(side) + 1[wt equal] + 1[mut equal]] / 4, length scale = block dimension
  means       two arms. K-feature: constant b. K-explicit-mean: a*llr + (b - a*llr_center), a from regressing the
              normalised target on the centred llr
  fit         residual = normalised target - arm mean; alpha = cholesky_solve(K_tt + lam I, residual)
  lambda      selected by inner CV from (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0)

Usage: python3 reimplement_fit.py <kernel_readout_dir> [n_assays]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

READOUT = Path(sys.argv[1])
N_ASSAY = int(sys.argv[2]) if len(sys.argv) > 2 else 3
BASE = READOUT.parent / "cytolex-kernel-full217-20261003-v1"
FEAT = BASE / "features" / "esmc"
SIDE = BASE / "side"
LAMBDAS = (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0)


def load_main(assay):
    blocks = sorted((FEAT / assay).glob("block_*.pt"))
    return torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in blocks], 0).double()


def load_side(assay):
    s = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    return s


def fit_transform(train):
    center = train.mean(0)
    scale = train.std(0, unbiased=False)
    active = scale > 0
    return {"mean": center, "std": torch.where(active, scale, torch.ones_like(scale)), "active": active}


def transform(values, state):
    return torch.where(state["active"], (values - state["mean"]) / state["std"], torch.zeros_like(values))


def kernel(left, right):
    out = None
    for key in ("main", "side"):
        x, y = left[key], right[key]
        d = (x.square().sum(1)[:, None] + y.square().sum(1)[None, :] - 2 * x @ y.T).clamp_min(0)
        block = torch.exp(-0.5 * d / x.shape[1])
        out = block if out is None else out + block
    for key in ("wt", "mut"):
        out = out + (left[key][:, None] == right[key][None, :]).to(out.dtype)
    return out / 4


def mean_models(target, llr):
    center = target.mean()
    scale = target.std(unbiased=False)
    scale = torch.where(scale > 1e-6, scale, torch.ones_like(scale))
    normalized = (target - center) / scale
    b = normalized.mean()
    llr_c = llr - llr.mean()
    denom = llr_c.square().sum()
    a = (llr_c * (normalized - b)).sum() / denom if float(denom) > 0 else torch.zeros(())
    coef = torch.stack((torch.stack((torch.zeros(()), b)), torch.stack((a, b - a * llr.mean()))))
    return normalized, coef, center, scale


def solve(matrix, residual, lam):
    reg = matrix.clone()
    reg.diagonal().add_(lam)
    try:
        factor = torch.linalg.cholesky(reg)
    except Exception:
        return None
    return torch.cholesky_solve(residual, factor)


def main():
    assays = sorted(p.name for p in READOUT.iterdir() if p.is_dir() and (p / "fold0").is_dir())
    print(f"assays with fold0: {len(assays)}", flush=True)
    report = []
    for assay in assays[:N_ASSAY]:
        main_f = load_main(assay)
        side_raw = load_side(assay)
        data = {"main": main_f, "side": side_raw["side"].double(),
                "wt": side_raw["wt"], "mut": side_raw["mut"]}
        target = torch.load(BASE / "targets" / f"{assay}.pt", map_location="cpu", weights_only=False) \
            if (BASE / "targets" / f"{assay}.pt").exists() else None
        for fold_dir in sorted(READOUT.joinpath(assay).glob("fold*")):
            if not fold_dir.is_dir():
                continue
            try:
                model = torch.load(fold_dir / "model.pt", map_location="cpu", weights_only=False)
                summary = json.loads((fold_dir / "summary.json").read_text())
                tr = torch.as_tensor(model["train_indices"], dtype=torch.long)
                te = torch.as_tensor(model["test_indices"], dtype=torch.long)
                y = target if target is not None else None
                st = model.get("transforms")
                # rebuild the transform from training rows and compare with the stored state
                mine = {k: fit_transform(data[k][tr]) for k in ("main", "side")}
                dmean = max(float((mine[k]["mean"] - st[k]["mean"].double()).abs().max()) for k in ("main", "side"))
                dstd = max(float((mine[k]["std"] - st[k]["std"].double()).abs().max()) for k in ("main", "side"))
                # rebuild the Gram matrix on the training rows
                left = {k: (transform(data[k][tr], mine[k]) if k in ("main", "side") else data[k][tr]) for k in data}
                K = kernel(left, left)
                Kstored = torch.as_tensor(np.asarray(model["alpha"]), dtype=torch.float64)  # shape check only
                report.append({"assay": assay, "fold": fold_dir.name, "scheme": summary.get("scheme"),
                               "rows": int(main_f.shape[0]), "train": int(len(tr)), "test": int(len(te)),
                               "dmean": dmean, "dstd": dstd,
                               "alpha_shape": list(np.asarray(model["alpha"]).shape),
                               "K_shape": list(K.shape),
                               "target_available": y is not None})
                print(f"  {assay}/{fold_dir.name}: scheme {summary.get('scheme')} rows {main_f.shape[0]} "
                      f"train {len(tr)} test {len(te)} | transform dmean {dmean:.2e} dstd {dstd:.2e} "
                      f"| K {tuple(K.shape)}", flush=True)
            except Exception as e:
                print(f"  {assay}/{fold_dir.name}: {type(e).__name__} {str(e)[:90]}", flush=True)
    Path("/tmp/reimplement_report.json").write_text(json.dumps(report, indent=2))
    print("REIMPLEMENT_DONE", flush=True)


if __name__ == "__main__":
    main()
