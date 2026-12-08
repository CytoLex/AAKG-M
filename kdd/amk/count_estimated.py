"""Separate "how many weights are estimated" from "how big each piece is".

The dose-response cut the block into K pieces and estimated all K weights, so K controlled two things at once: the number of
quantities estimated, **and the fraction of the representation each one governs**. Since a weight error on 1/K of the features can matter
at most 1/K as much, the sublinear exponent of 0.71 may be entirely mechanical and say nothing about estimation noise.

This holds the pieces fixed at eight and varies only **how many of them are estimated**, leaving the rest at the uniform 1/8:

  n = 0    nothing estimated            (the reference)
  n = 2    two weights on a simplex, six fixed
  n = 4    four on a simplex, four fixed
  n = 8    all eight on a simplex       (what the previous design measured at K = 8)

If the cost rises with n at fixed piece size, the previous curve was measuring something real. If it is flat, the curve was measuring
how the representation was cut, and the capacity story loses its dose.

Usage: python3 count_estimated.py <offset> <count>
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
SCHEMES = ("fold_random_5", "fold_modulo_5")
LAM = 0.3
PIECES = 8
NS = (0, 2, 4, 8)
NCAND = 8


def split_dims(block, K):
    d = block.shape[1]
    w = d // K
    assert w > 0
    groups = [block[:, i * w:(i + 1) * w] for i in range(K)]
    for g in groups:
        assert g.shape[1] > 0, "empty group"
    return groups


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
        g = gauss(xm, xm, blk.shape[1]) * w[i]
        gq = gauss(xmv, xm, blk.shape[1]) * w[i]
        G = g if G is None else G + g
        Gq = gq if Gq is None else Gq + gq
    xs, xsv = std(side[tr], side[te])
    n = len(groups) + 1
    G = (G + gauss(xs, xs, side.shape[1]) * w[-1]) / n
    Gq = (Gq + gauss(xsv, xs, side.shape[1]) * w[-1]) / n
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
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 55
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"count estimated, {len(assays)} assays | pieces {PIECES} | n in {NS}", flush=True)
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
            if len(keep) < 200:
                continue
            F = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])].to(DEV)
            groups = split_dims(F, PIECES)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            base = [1.0 / PIECES] * PIECES + [1.0]     # the uniform weight on every piece
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 100 or len(te) < 20:
                        continue
                    rng = np.random.default_rng(0)
                    for n_est in NS:
                        if n_est == 0:
                            w = list(base)
                        else:
                            best, bw = -2.0, None
                            for _ in range(NCAND):
                                sub = np.random.default_rng(777 + _).dirichlet(np.ones(n_est)) * (n_est / PIECES)
                                cand = list(sub) + [1.0 / PIECES] * (PIECES - n_est) + [1.0]
                                acc, m = 0.0, 0
                                for _s in range(2):
                                    p_ = rng.permutation(len(tr))
                                    a = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                    b = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                    r_ = fit(groups, side, y, a, b, LAM, cand)
                                    if r_ is not None:
                                        acc += r_; m += 1
                                if m and acc / m > best:
                                    best, bw = acc / m, cand
                            if bw is None:
                                continue
                            w = bw
                        s_ = fit(groups, side, y, tr, te, LAM, w)
                        if s_ is not None:
                            rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                         "n_est": n_est, "n_labels": int(len(tr)), "r": s_})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"nest_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        ref = df[df.n_est == 0].groupby("assay")["r"].mean()
        for n_est, g in df.groupby("n_est"):
            per = g.groupby("assay")["r"].mean()
            j = pd.concat([per.rename("v"), ref.rename("b")], axis=1).dropna()
            print(f"  NEST n_est={n_est:<2d} score {j.v.mean():.6f}  vs none {j.v.mean()-j.b.mean():+.6f}  (assays {len(j)})", flush=True)
    print("NEST_DONE", flush=True)


if __name__ == "__main__":
    main()
