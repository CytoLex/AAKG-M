"""How many parameters can a few hundred labels support? A dose-response curve instead of a slogan.

The paper currently says: at a few hundred to a few thousand labels per fold there is signal to make a *discrete* choice and
none to estimate a *continuous* quantity. Eleven mechanisms are consistent with it and the pattern is monotone in how many
parameters each one estimates — but monotone *across eleven designs* is a weak test, because those mechanisms differ in many
ways at once.

This runs a clean dose-response: one mechanism, one change, and the only variable is **how many continuous quantities are
estimated from the fold**.

  k = 1   no weight is estimated; the block is used as it stands          (the discrete case)
  k = 2   two sub-block weights on the simplex, chosen by inner CV
  k = 4   four
  k = 8   eight
  k = 16  sixteen

The prediction is that k = 1 is safe, and that harm grows with k — **and that the growth is steeper where the fold is smaller**,
which is what makes this a law about supervision rather than a list of failures. Per-assay labels per fold is recorded with
every score so the second half of that prediction is testable.

Usage: python3 estimability_law.py <offset> <count>
"""
import os
import sys
from pathlib import Path

import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAM = 0.3
KS = (1, 2, 4, 8, 16)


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


def fit(main_blocks, side, has_side, y, tr, te, lam, weights):
    """weights: one per main sub-block, and a final one for the side block."""
    nb = len(main_blocks)
    G = None
    Gq = None
    for i, blk in enumerate(main_blocks):
        xm, xmv = std(blk[tr], blk[te])
        ls = max(blk.shape[1], 1)
        g = gauss(xm, xm, ls) * weights[i]
        gq = gauss(xmv, xm, ls) * weights[i]
        G = g if G is None else G + g
        Gq = gq if Gq is None else Gq + gq
    n = nb
    if has_side:
        xs, xsv = std(side[tr], side[te])
        G = G + gauss(xs, xs, side.shape[1]) * weights[-1]
        Gq = Gq + gauss(xsv, xs, side.shape[1]) * weights[-1]
        n += 1
    G = G / n; Gq = Gq / n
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
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"estimability law, {len(assays)} assays", flush=True)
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
            W = F.shape[1] // 9
            allblocks = F.view(len(keep), 9, W)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 100 or len(te) < 20:
                        continue
                    n_lab = int(len(tr))
                    for K in KS:
                        # split the nine chunks into K groups; K=1 is the whole block with weight 1, i.e. no estimation
                        groups = [allblocks[:, g::K, :].reshape(len(keep), -1) for g in range(K)]
                        if K == 1:
                            w = [1.0, 1.0]
                        else:
                            # estimate K weights on a coarse simplex by inner CV over three random splits of the training fold
                            best, bw = -2.0, None
                            grid = [t / 4 for t in range(5)]
                            cands = []
                            for _ in range(60):
                                ws = np.random.dirichlet(np.ones(K))
                                cands.append(ws)
                            rng = np.random.default_rng(0)
                            perm = rng.permutation(len(tr))
                            for ws in cands:
                                wv = list(ws) + [1.0]
                                acc, m = 0.0, 0
                                for s_ in range(2):
                                    p_ = rng.permutation(len(tr))
                                    a = torch.as_tensor(perm[p_[: len(perm) // 2]])
                                    b = torch.as_tensor(perm[p_[len(perm) // 2:]])
                                    r_ = fit(groups, side, True, y, a, b, LAM, wv)
                                    if r_ is not None:
                                        acc += r_; m += 1
                                if m and acc / m > best:
                                    best, bw = acc / m, wv
                            w = bw if bw is not None else [1.0 / K] * K + [1.0]
                        s_ = fit(groups, side, True, y, tr, te, LAM, w)
                        if s_ is not None:
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "K": K,
                                         "n_labels": n_lab, "r": s_})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"law_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for K, g in df.groupby("K"):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  LAW K={K:<3d} {sc:.6f} ({per.shape[0]})", flush=True)
    print("LAW_DONE", flush=True)


if __name__ == "__main__":
    main()
