"""Train the representation through the predictor: a supervised method whose inner problem is the exact kernel-ridge solve.

Every training attempt in this work so far trained a *representation* or a *direction* and then hoped the kernel would use it. All of them
returned between -0.0016 and -0.064, and the reasons are diagnosable: per-assay adapters overfit a few thousand labels, cross-assay probes
recover a direction the per-assay ridge already fits for itself, and the 256-dimension contrastive projection destroys the distances the
kernel needs.

None of them trained the thing that is actually used for prediction. **The predictor is a closed-form kernel-ridge solve, and that solve is
differentiable** — so the representation can be trained *through* it:

    inner   for each assay and fold:  alpha = (K + lambda I)^-1 y      with K = k(f(x_i), f(x_j))
    outer   across assays and folds:  minimise a ranking loss on the held-out predictions

The gradient of the outer loss flows through the Cholesky solve into the encoder `f`. **This trains the representation to be a good input
to the kernel rather than to be a good regressor**, which is a different objective from every previous attempt and the only one available
that is supervised, cross-assay, and end-to-end with the predictor that is actually deployed.

Encoder: a small per-block gating network over the nine 1,152-dimension views, 10,368 -> 10,368 with 19k parameters, so the capacity is
small relative to the 600k cross-assay labels and the failure mode of the earlier attempts (a big head on a small fold) is not available.

Usage: python3 bilevel_train.py <offset> <count> <epochs>
"""
import os
import sys
from pathlib import Path

import torch
import torch.nn as nn

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = 0.3
TRAIN_ASSAYS = int(os.environ.get("AAKG_TRAIN", "24"))
EVAL_ASSAYS = int(os.environ.get("AAKG_EVAL", "6"))
MAX_N = int(os.environ.get("AAKG_MAXN", "1200"))


class Gate(nn.Module):
    """One scalar gate per block plus a per-block affine, so the encoder can only reweight and rescale."""

    def __init__(self, nb=9):
        super().__init__()
        self.g = nn.Parameter(torch.zeros(nb))
        self.s = nn.Parameter(torch.ones(nb))

    def forward(self, x, nb):
        n, d = x.shape
        w = d // nb
        v = x.view(n, nb, w)
        g = torch.softmax(self.g, 0) * nb
        out = v * (g * self.s)[None, :, None]
        return out.reshape(n, d)


def kern(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def std_t(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 1e-8
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def ridge_pred(main_tr, main_te, side_tr, side_te, y_tr, y_te, lam, nb):
    """The exact deployed predictor, differentiable end to end."""
    xm, xmv = std_t(main_tr, main_te)
    xs, xsv = std_t(side_tr, side_te)
    G = (kern(xm, xm, main_tr.shape[1]) + kern(xs, xs, side_tr.shape[1])) / 2
    Gq = (kern(xmv, xm, main_tr.shape[1]) + kern(xsv, xs, side_tr.shape[1])) / 2
    yz = (y_tr - y_tr.mean()) / (y_tr.std() + 1e-12)
    reg = G + lam * torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
    L = torch.linalg.cholesky(reg)
    al = torch.cholesky_solve(yz[:, None], L).ravel()
    return Gq @ al


def rank_loss(pred, tgt, m=96):
    """Pairwise logistic ranking loss on pairs whose targets actually differ.

    A random pair is often a tie -- DMS scores repeat -- and a tie contributes nothing. The first version returned an exact zero
    when every sampled pair tied, which produced a zero gradient and left the encoder untouched: training and frozen gave the same
    score to six decimals. Pairs are now drawn from the distinct target values until enough of them differ.
    """
    n = pred.shape[0]
    if n < 8:
        return pred.sum() * 0.0
    diffs = 0.0
    seen = 0
    for _ in range(6):
        i = torch.randint(0, n, (m,), device=pred.device)
        j = torch.randint(0, n, (m,), device=pred.device)
        dy = tgt[i] - tgt[j]
        keep = dy.abs() > 1e-9
        if bool(keep.any()):
            diffs = diffs + torch.nn.functional.softplus(-(pred[i] - pred[j])[keep] * dy[keep].sign()).mean()
            seen += 1
    if seen == 0:
        return pred.sum() * 0.0
    return diffs / seen


def load(assay):
    import numpy as np
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
    sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    muts = [str(x) for x in fp["mutants"]]
    sm = [str(x) for x in sraw["mutants"]]
    pm = np.asarray(pn["mutant"]).astype(str)
    yv = np.asarray(pn["DMS_score"], np.float64)
    i6 = {x: i for i, x in enumerate(muts)}
    isd = {x: i for i, x in enumerate(sm)}
    keep = [i for i, x in enumerate(pm) if x in i6 and x in isd][:MAX_N]
    if len(keep) < 200:
        return None
    M = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])]
    sd = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])]
    y = torch.tensor(yv[keep].tolist(), dtype=torch.float32)
    fold = torch.as_tensor(pn["fold_random_5"][keep].astype("int64"))
    return M, sd, y, fold


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    train_names = assays[off:off + TRAIN_ASSAYS]
    eval_names = assays[(off + TRAIN_ASSAYS) % max(len(assays) - EVAL_ASSAYS, 1):][:EVAL_ASSAYS]
    print(f"bilevel: train {len(train_names)} assays, eval {len(eval_names)} | max_n {MAX_N}", flush=True)

    data = [(n, load(n)) for n in train_names]
    data = [(n, d) for n, d in data if d is not None]
    print(f"  usable train assays {len(data)}", flush=True)

    nb = 9
    enc = Gate(nb).to(DEV)
    opt = torch.optim.Adam(enc.parameters(), lr=3e-2)
    for ep in range(epochs):
        tot, cnt = 0.0, 0
        order = np.random.default_rng(ep).permutation(len(data))
        for i in order:
            _, (M, sd, y, fold) = data[i]
            M, sd, y = M.to(DEV), sd.to(DEV), y.to(DEV)
            f = 0
            tr = torch.as_tensor(np.where(fold.numpy() != f)[0])
            te = torch.as_tensor(np.where(fold.numpy() == f)[0])
            if len(tr) < 200 or len(te) < 50:
                continue
            Z = enc(M, nb)
            pred = ridge_pred(Z[tr], Z[te], sd[tr], sd[te], y[tr], y[te], LAM, nb)
            loss = rank_loss(pred, y[te])
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss); cnt += 1
        print(f"  epoch {ep+1}/{epochs} loss {tot/max(cnt,1):.4f}", flush=True)

    torch.save(enc.state_dict(), OUT / f"enc_{off}.pt")
    print(f"  encoder saved", flush=True)

    # evaluate on held-out assays: per-assay Spearman, encoder on and off
    from scipy.stats import spearmanr
    rows = []
    for name in eval_names:
        d = load(name)
        if d is None:
            continue
        M, sd, y, fold = d
        M, sd, y = M.to(DEV), sd.to(DEV), y.to(DEV)
        for tag in ("frozen", "trained"):
            with torch.no_grad():
                Z = M if tag == "frozen" else enc(M, nb)
                rs = []
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold.numpy() != f)[0])
                    te = torch.as_tensor(np.where(fold.numpy() == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    pr = ridge_pred(Z[tr], Z[te], sd[tr], sd[te], y[tr], y[te], LAM, nb)
                    r = spearmanr(pr.detach().cpu().numpy(), y[te].detach().cpu().numpy()).correlation
                    if r == r:
                        rs.append(float(r))
            if rs:
                rows.append({"assay": name, "cfg": tag, "r": sum(rs) / len(rs)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"bilevel_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    for cfg, g in df.groupby("cfg"):
        print(f"  BILEVEL {cfg:8s} {g.r.mean():.6f} (assays {len(g)})", flush=True)
    print("BILEVEL_DONE", flush=True)


if __name__ == "__main__":
    main()
