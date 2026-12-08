"""The capacity question, asked without subsampling: does estimating cost more where the fold is naturally small?

Every previous attempt at this had a defect. The first changed the assay panel across label counts. The second gated on assays
supporting 3,200 labels per fold, which selects exactly the large assays where the harm is already zero. **Subsampling is what
created both problems.**

This asks the question the other way round: **use every assay at its own natural fold size, measure the harm from estimating eight
weights against the same model with none, and correlate the harm with the fold size.** No subsampling, no gating, no panel that
changes underneath the comparison.

The register of tests it supersedes, so this one is not added to the pile:

  * the dose-response (K = 1 … 32, length scale unpinned) is **valid** and is not retested here
  * the candidate-count sweep is **valid** and ruled search out
  * the subsampled curves are **superseded**: they could not isolate this

Usage: python3 capacity_natural.py <offset> <count>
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
SCHEMES = ("fold_random_5", "fold_modulo_5")
LAM = 0.3
KS = (2, 4, 16)      # K = 8 was measured; these complete the interaction
NCAND = 8            # the candidate count is a ruled-out mechanism, so this only saves time


def split_dims(block, K):
    d = block.shape[1]
    w = d // K
    assert w > 0
    groups = [block[:, i * w:(i + 1) * w] for i in range(K)]
    for g in groups:
        assert g.shape[1] > 0 and g.shape[0] > 0, "empty group"
    return groups


def gauss(a, b, ls):
    # the length scale is each block's own width: standardised features have expected squared distance 2d, so this keeps the
    # typical kernel value constant across K. Pinning it to the full width degenerates the kernel and was a mistake.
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
    ngrp = len(groups) + 1
    G = (G + gauss(xs, xs, side.shape[1]) * w[-1]) / ngrp
    Gq = (Gq + gauss(xsv, xs, side.shape[1]) * w[-1]) / ngrp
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
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 220
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"capacity, natural folds, {len(assays)} assays | K in {KS}", flush=True)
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
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 100 or len(te) < 20:
                        continue
                    rng = np.random.default_rng(0)
                    for K in KS:
                        groups = split_dims(F, K)
                        s1 = fit(groups, side, y, tr, te, LAM, [1.0] * K + [1.0])
                        best, bwb = -2.0, None
                        for _ in range(NCAND):
                            cand = list(np.random.default_rng(555 + _).dirichlet(np.ones(K))) + [1.0]
                            acc, m = 0.0, 0
                            for _s in range(2):
                                p_ = rng.permutation(len(tr))
                                a = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                b = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                r_ = fit(groups, side, y, a, b, LAM, cand)
                                if r_ is not None:
                                    acc += r_; m += 1
                            if m and acc / m > best:
                                best, bwb = acc / m, cand
                        sK = fit(groups, side, y, tr, te, LAM, bwb) if bwb else None
                        if s1 is not None and sK is not None:
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "K": K,
                                         "n_labels": int(len(tr)), "k1": s1, "kK": sK, "harm": s1 - sK})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"capnat_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        from scipy.stats import spearmanr
        for K, gK in df.groupby("K"):
            per = gK.groupby("assay").agg(harm=("harm", "mean"), n=("n_labels", "mean")).reset_index()
            per["q"] = pd.qcut(per.n, 4, labels=["Q1", "Q2", "Q3", "Q4"])
            line = " ".join(f"{q}:{g.harm.mean():+.6f}" for q, g in per.groupby("q", observed=True))
            r = spearmanr(per.n, per.harm)
            print(f"  K={K:<3d} {line}  spearman {r.statistic:+.4f} p={r.pvalue:.4f} (assays {len(per)})", flush=True)
    print("CAPNAT_DONE", flush=True)


if __name__ == "__main__":
    main()
