"""Is the cost of estimating really the cost of *searching*?

The closed form c*(K-1)/n failed with R^2 = 0.07, and the reason is visible in the numbers: K = 16 weights estimated from about
a thousand labels is a ratio of 1/62, which should be nearly free, and yet it costs three points. **Something other than the
parameter-to-label ratio is doing the damage.**

The candidate explanation is selection bias. The weights are not fitted by maximum likelihood; they are **chosen as the argmax of
an inner-CV statistic over a finite candidate set**. Taking the maximum of a noisy criterion is biased upward by an amount that
grows with the size of the set searched and shrinks with the sample the criterion is evaluated on. **On that account the cost
depends on the search, not on the parameter count.**

This separates the two by holding K fixed and varying only the number of candidates searched:

  K = 16, candidates in {1, 5, 20, 60, 240}

  * if harm grows with the candidate count at fixed K, the mechanism is search, and the law is about searching;
  * if harm is flat in the candidate count and only K matters, the mechanism is estimation, and the law is about parameters.

Either answer is worth more than the failed form, and the first would unify this with the forced-versus-selected result, where a
component gains +0.0071 forced and loses 0.0006 when offered to a selection.

Usage: python3 law_selection_bias.py <offset> <count>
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
K_FIXED = 16
CANDS = (1, 5, 20, 60, 240)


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
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"selection bias, {len(assays)} assays | K fixed at {K_FIXED} | candidates {CANDS}", flush=True)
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
            allb = F.view(len(keep), 9, W)
            groups = [allb[:, g::K_FIXED, :].reshape(len(keep), -1) for g in range(K_FIXED)]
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
                    # one fixed pool of candidates, then take the first N of them, so N is the only thing that changes
                    pool = [list(np.random.default_rng(1234 + j).dirichlet(np.ones(K_FIXED))) + [1.0]
                            for j in range(max(CANDS))]
                    for NC in CANDS:
                        best = -2.0
                        for w in pool[:NC]:
                            acc, m = 0.0, 0
                            for _ in range(2):
                                p_ = rng.permutation(len(tr))
                                a = torch.as_tensor(p_[: len(p_) // 2])
                                b = torch.as_tensor(p_[len(p_) // 2:])
                                r_ = fit(groups, side, y, a, b, LAM, w)
                                if r_ is not None:
                                    acc += r_; m += 1
                            if m and acc / m > best:
                                best = acc / m
                                bwb = w
                        s_ = fit(groups, side, y, tr, te, LAM, bwb)
                        if s_ is not None:
                            rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                         "ncand": NC, "n_labels": int(len(tr)), "r": s_})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"selbias_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for NC, g in df.groupby("ncand"):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  SELB NC={NC:<4d} {sc:.6f} ({per.shape[0]})", flush=True)
    print("SELB_DONE", flush=True)


if __name__ == "__main__":
    main()
