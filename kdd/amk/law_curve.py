"""The threshold, read off a curve instead of a median split.

The median split at 1,215 labels is a description of this panel, not a measured threshold, and the paper cannot state a number
from it. This measures the curve directly: **subsample the training fold to a fixed grid of label counts, and measure how much
estimating sixteen weights costs at each.**

If the harm falls with the label count on a controlled grid, the threshold is where it crosses whatever the practitioner cares
about, and the paper can say that instead of quoting a median.

Restricted to assays with enough variants to survive subsampling, so the only thing changing along the curve is the number of
labels used.

Usage: python3 law_curve.py <offset> <count>
"""
import os
import sys
from pathlib import Path

import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAM = 0.3
K_FIXED = 16
GRID = (100, 200, 400, 800, 1600, 3200)
NCAND = 20


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def rho(pred, tgt):
    def rank(v):
        return torch.argsort(torch.argsort(v)).double()
    a, b = rank(pred), rank(tgt)
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (a.norm() * b.norm()).clamp_min(1e-12))


def fit(groups, side, y, tr, te, lam, w):
    G = Gq = None
    for i, blk in enumerate(groups):
        xm, xmv = std(blk[tr], blk[te])
        ls = max(blk.shape[1], 1)
        g = gauss(xm, xm, ls) * w[i]
        gq = gauss(xmv, xm, ls) * w[i]
        G = g if G is None else G + g
        Gq = gq if Gq is None else Gq + gq
    xs, xsv = std(side[tr], side[te])
    G = (G + gauss(xs, xs, side.shape[1]) * w[-1]) / (len(groups) + 1)
    Gq = (Gq + gauss(xsv, xs, side.shape[1]) * w[-1]) / (len(groups) + 1)
    yy = y[tr]
    yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
    reg = G.clone().double(); reg.diagonal().add_(lam)
    try:
        al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    return rho((Gq.double() @ al), y[te].double())


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"label curve, {len(assays)} assays | grid {GRID}", flush=True)
    rows = []
    for k_asm, assay in enumerate(assays):
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in fp["mutants"]]
            sm = [str(x) for x in sraw["mutants"]]
            pm = np.asarray(pn["mutant"]).astype(str)
            yv = np.asarray(pn["DMS_score"], np.float64)
            i6 = {x: i for i, x in enumerate(muts)}
            isd = {x: i for i, x in enumerate(sm)}
            keep = [i for i, x in enumerate(pm) if x in i6 and x in isd]
            if len(keep) < 2000:          # needs enough variants to subsample the training fold
                continue
            F = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])].to(DEV)
            W = F.shape[1] // 9
            allb = F.view(len(keep), 9, W)
            groups = [allb[:, g::K_FIXED, :].reshape(len(keep), -1) for g in range(K_FIXED)]
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr_full = np.where(fold != f)[0]
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr_full) < 100 or len(te) < 20:
                        continue
                    rng = np.random.default_rng(0)
                    pool = [list(np.random.default_rng(1234 + j).dirichlet(np.ones(K_FIXED))) + [1.0]
                            for j in range(NCAND)]
                    w_one = [1.0] * K_FIXED + [1.0]
                    for n_lab in GRID:
                        if n_lab > len(tr_full):
                            continue
                        sub = rng.choice(tr_full, n_lab, replace=False)
                        tr = torch.as_tensor(sub)
                        for tag, w in (("K1", w_one), ("K16", None)):
                            if w is None:
                                best, bwb = -2.0, None
                                for cand in pool:
                                    acc, m = 0.0, 0
                                    for _ in range(1):
                                        p_ = rng.permutation(len(tr))
                                        a = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                        b = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                        r_ = fit(groups, side, y, a, b, LAM, cand)
                                        if r_ is not None:
                                            acc += r_; m += 1
                                    if m and acc / m > best:
                                        best, bwb = acc / m, cand
                                w = bwb or w_one
                            s_ = fit(groups, side, y, tr, te, LAM, w)
                            if s_ is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "n_labels": n_lab, "cfg": tag, "r": s_})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"curve_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (cfg, n), g in df.groupby(["cfg", "n_labels"]):
            print(f"  CURVE {cfg:4s} n={n:<5d} {g.r.mean():.6f}  (folds {len(g)})", flush=True)
    print("CURVE_DONE", flush=True)


if __name__ == "__main__":
    main()
