"""The final predictor, in one file, with nothing hidden.

This is the method as the paper defines it: four information blocks enter a fixed kernel, a factored substitution term enters at a fixed weight,
and one ridge solve produces the prediction. It reads feature caches and labels; it does not train anything on the target assay except the
ridge coefficients.

    k(x,x') = ( K_main + K_side + K_site [+ K_struct] + eta * K_subst ) / (n_blocks + eta)
    alpha   = (K_SS + lambda I)^-1 (y_S - mean(y_S)) / std(y_S)
    f(x)    = k(x,S) alpha

Usage:
  python3 predict.py --assay <name> --feat <dir> [--no-struct] [--eta 0.2] [--lam 0.3] [--scheme fold_random_5]

Writes one csv row per (assay, scheme, fold) with the Spearman on the held-out fold, which is the unit `aggregate.py` consumes.
"""
import argparse
from pathlib import Path

import numpy as np
import torch
from scipy.stats import spearmanr


def sqdist(a, b):
    return (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)


def rbf(a, b, width):
    """Squared exponential with the length scale set to the block's own width, which is the convention the paper uses."""
    return torch.exp(-0.5 * sqdist(a, b) / max(width, 1))


def standardise(train, other):
    """Fit the standardiser on the training fold only. Using the whole assay is a leak and was a bug in an early version."""
    mu, sd = train.mean(0), train.std(0, unbiased=False)
    ok = sd > 1e-8
    s = torch.where(ok, sd, torch.ones_like(sd))
    return (torch.where(ok, (train - mu) / s, torch.zeros_like(train)),
            torch.where(ok, (other - mu) / s, torch.zeros_like(other)))


def solve(kernel, target, lam):
    """One closed-form solve. Jitter rather than raise on a numerically semidefinite gram, which is common early in a fold."""
    y = (target - target.mean()) / (target.std() + 1e-12)
    eye = torch.eye(kernel.shape[0], dtype=kernel.dtype, device=kernel.device)
    jitter = 0.0
    for _ in range(8):
        try:
            chol = torch.linalg.cholesky(kernel + (lam + jitter) * eye)
            return torch.cholesky_solve(y[:, None].double(), chol.double()).ravel()
        except Exception:
            jitter = 1e-6 if jitter == 0 else jitter * 10
    raise RuntimeError("the gram could not be factorised even with jitter to 1e-1")


def predict_block(blocks, y, train_idx, test_idx, eta, lam, subst=None):
    """Assemble the kernel from the blocks, add the factored term at `eta`, solve, and return the held-out predictions."""
    parts = []
    for feats in blocks:
        tr, te = standardise(feats[train_idx], feats[test_idx])
        parts.append((rbf(tr, tr, feats.shape[1]), rbf(te, tr, feats.shape[1])))
    n = len(parts)
    if subst is not None:
        tr, te = standardise(subst[train_idx], subst[test_idx])
        parts.append((eta * rbf(tr, tr, subst.shape[1]), eta * rbf(te, tr, subst.shape[1])))
        n = n + eta
    kernel = sum(p[0] for p in parts) / n
    crossed = sum(p[1] for p in parts) / n
    return crossed @ solve(kernel, y[train_idx], lam)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assay", required=True)
    ap.add_argument("--feat", required=True, help="directory holding the per-assay caches")
    ap.add_argument("--no-struct", action="store_true")
    ap.add_argument("--eta", type=float, default=0.2)
    ap.add_argument("--lam", type=float, default=0.3)
    ap.add_argument("--scheme", default="fold_random_5")
    ap.add_argument("--out", default="per_assay_scheme.csv")
    args = ap.parse_args()

    d = torch.load(Path(args.feat) / f"{args.assay}.pt", map_location="cpu", weights_only=False)
    blocks = [d["main"].float(), d["side"].float(), d["site"].float()]
    if not args.no_struct and "struct" in d:
        blocks.append(d["struct"].float())
    subst = d.get("subst")            # the frozen factored term; absent for the base-only arm
    fold = np.asarray(d[args.scheme])
    y = d["y"].float()
    rows = []
    for f in range(5):
        tr = torch.as_tensor(np.where(fold != f)[0])
        te = torch.as_tensor(np.where(fold == f)[0])
        if len(tr) < 60 or len(te) < 20:
            continue
        pred = predict_block(blocks, y, tr, te, args.eta, args.lam, subst)
        r = spearmanr(pred.numpy(), y[te].numpy()).correlation
        if np.isfinite(r):
            rows.append((args.assay, args.scheme, f, float(r)))
    out = Path(args.out)
    head = not out.exists()
    with out.open("a") as fh:
        if head:
            fh.write("assay,scheme,fold,spearman\n")
        for a, s, f, r in rows:
            fh.write(f"{a},{s},{f},{r:.6f}\n")
    print(f"{args.assay} {args.scheme}: {len(rows)} folds, mean {np.mean([r for *_, r in rows]):.6f}" if rows else "no fold scored")


if __name__ == "__main__":
    main()
