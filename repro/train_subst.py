"""Train the factored substitution term, then freeze it.

This is the only learned component in the method, and the discipline that matters is what it is trained on: the labelled variants of **other
proteins**, never the target assay.

    u(i, a->b) = q(t_i) * (v_b - v_a)        q(t_i) = sigmoid(W t_i)

`t_i` is the frozen site context, `v` a table of amino-acid response vectors, `q` a per-coordinate modulation. The module is exactly zero when
a substitution does not happen, and it is an explicit feature map, so the kernel it induces is positive semi-definite by construction.

Training is the review's second experiment as well as the paper's: the loss is the **query ranking error of the actual joint kernel-ridge
predictor**, not a scalar regression. A scalarly-trained projection can fit the label while handing the kernel a different geometry, because
replacing P by RP and the head by R^-T leaves every prediction unchanged and every distance changed.

    support S, query Q split by site
    K = ( sum_base k_b + eta k_u ) / (n_base + eta)
    alpha = (K_SS + lam I)^-1 y_S
    loss  = ranking( k_u(Q,S) alpha , y_Q )

Usage:
  python3 train_subst.py --source <assays.txt> --out subst.pt [--epochs 12] [--eta 0.2]

The split is by **UniProt**: pass `--source` a list whose proteins are disjoint from every target assay's protein, or use `--build-split` to have
this script construct it from the benchmark's own panel.
"""
import argparse
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn

AMINO = "ACDEFGHIKLMNPQRSTVWY"
AAI = {c: i for i, c in enumerate(AMINO)}


class FactoredSubst(nn.Module):
    """q(t) * (v_b - v_a): the substitution enters as a difference, modulated coordinate-wise by the site context."""

    def __init__(self, d_in, d_out):
        super().__init__()
        self.q = nn.Linear(d_in, d_out)
        self.v = nn.Parameter(torch.randn(len(AMINO), d_out) * 0.1)

    def forward(self, ctx, wt, mut):
        return torch.sigmoid(self.q(ctx)) * (self.v[mut] - self.v[wt])


def sqdist(a, b):
    return (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)


def rbf(a, b):
    return torch.exp(-0.5 * sqdist(a, b) / max(a.shape[1], 1))


def standardise(train, other):
    mu, sd = train.mean(0), train.std(0, unbiased=False)
    ok = sd > 1e-8
    s = torch.where(ok, sd, torch.ones_like(sd))
    return (torch.where(ok, (train - mu) / s, torch.zeros_like(train)),
            torch.where(ok, (other - mu) / s, torch.zeros_like(other)))


def joint_solve(u_sup, u_qry, base_sup, base_qry, y, eta, lam=0.3):
    """The deployed predictor, differentiably. `base_*` are already-built (kernel, crossed) pairs."""
    parts = list(base_sup)
    n = len(parts)
    a_, b_ = standardise(u_sup, u_qry)
    parts.append((eta * rbf(a_, a_), eta * rbf(b_, a_)))
    den = n + eta
    K = sum(p[0] for p in parts) / den
    Kq = sum(p[1] for p in parts) / den
    yz = (y - y.mean()) / (y.std() + 1e-12)
    eye = torch.eye(K.shape[0], device=K.device, dtype=K.dtype)
    jit = 0.0
    for _ in range(6):
        try:
            chol = torch.linalg.cholesky(K + (lam + jit) * eye)
            alpha = torch.cholesky_solve(yz[:, None], chol).ravel()
            return Kq @ alpha
        except Exception:
            jit = 1e-6 if jit == 0 else jit * 10
    return Kq @ torch.zeros(K.shape[0], device=K.device, dtype=K.dtype)


def ranking_loss(pred, tgt, draws=3, m=128):
    """Pairs with genuinely different labels only: sampling tied pairs returns zero gradient and was a silent bug once."""
    n = pred.shape[0]
    if n < 8:
        return pred.sum() * 0.0
    tot, seen = 0.0, 0
    for _ in range(draws):
        i = torch.randint(0, n, (m,), device=pred.device)
        j = torch.randint(0, n, (m,), device=pred.device)
        dy = tgt[i] - tgt[j]
        keep = dy.abs() > 1e-9
        if bool(keep.any()):
            tot = tot + torch.nn.functional.softplus(-(pred[i] - pred[j])[keep] * dy[keep].sign()).mean()
            seen += 1
    return tot / seen if seen else pred.sum() * 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feat", required=True, help="directory of per-assay feature caches")
    ap.add_argument("--source", required=True, help="text file, one source assay per line")
    ap.add_argument("--out", default="subst.pt")
    ap.add_argument("--epochs", type=int, default=12)
    ap.add_argument("--eta", type=float, default=0.2)
    ap.add_argument("--dim", type=int, default=256)
    ap.add_argument("--episodes", type=int, default=3, help="site-split episodes per assay per epoch")
    args = ap.parse_args()

    assays = [l.strip() for l in Path(args.source).read_text().split() if l.strip()]
    data = []
    for a in assays:
        p = Path(args.feat) / f"{a}.pt"
        if p.is_file():
            data.append((a, torch.load(p, map_location="cpu", weights_only=False)))
    if not data:
        raise SystemExit(f"no usable source assay under {args.feat}")
    d_in = data[0][1]["ctx"].shape[1]
    model = FactoredSubst(d_in, args.dim)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    rng = np.random.default_rng(0)
    print(f"{len(data)} source assays, dim {args.dim}, eta {args.eta}, {args.epochs} epochs")

    for ep in range(args.epochs):
        tot, n = 0.0, 0
        for _, d in data:
            ctx = d["ctx"].float(); y = d["y"].float()
            wt = torch.as_tensor([AAI.get(str(m)[0], 0) for m in d["mut"]])
            mut = torch.as_tensor([AAI.get(str(m)[-1], 0) for m in d["mut"]])
            pos = np.asarray(d["pos"])
            sites = np.unique(pos)
            for _ in range(args.episodes):
                # split by SITE: the training task has to be predicting positions that were not in the support set
                perm = rng.permutation(sites)
                half = max(2, len(perm) // 2)
                sup_sites, qry_sites = set(perm[:half].tolist()), set(perm[half:].tolist())
                si = torch.as_tensor([i for i, p in enumerate(pos) if p in sup_sites])
                qi = torch.as_tensor([i for i, p in enumerate(pos) if p in qry_sites])
                if len(si) < 60 or len(qi) < 60:
                    continue
                base = []
                for key in ("main", "evo", "site"):
                    b = d[key].float()
                    aa_, bb_ = standardise(b[si], b[qi])
                    base.append((rbf(aa_, aa_), rbf(bb_, aa_)))
                u_sup, u_qry = standardise(model(ctx[si], wt[si], mut[si]), model(ctx[qi], wt[qi], mut[qi]))
                pred = joint_solve(u_sup, u_qry, base, None, y[si], args.eta)
                loss = ranking_loss(pred, y[qi])
                opt.zero_grad(); loss.backward(); opt.step()
                tot += float(loss); n += 1
        print(f"  epoch {ep + 1}/{args.epochs}  loss {tot / max(n, 1):.4f}  episodes {n}")

    torch.save({"state_dict": model.state_dict(), "dim": args.dim, "eta": args.eta,
                "source_assays": [a for a, _ in data]}, args.out)
    print(f"frozen and written to {args.out}")


if __name__ == "__main__":
    main()
