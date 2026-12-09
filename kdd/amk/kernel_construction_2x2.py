"""Joint or additive: the kernel construction the method has never chosen between.

The method builds one squared-exponential kernel per information block and **averages them**. Nothing forced that. The alternative is to
**sum the block distances first and exponentiate once**, which is exactly the kernel on the concatenated blocks:

    additive  k_add   = (1/J) sum_j exp( -D_j / 2L_j )
    joint     k_joint = exp( -sum_j D_j / 2L_j )       with L_j the block's own width

These are different functions. By AM-GM the additive one is pointwise larger whenever the blocks disagree, and the concatenation argument is
that **k_joint is the kernel of the representation the per-residue result says carries the information**. If that reading is right, joint
should win -- and the method has been using additive throughout.

A 2x2, because the two axes are independent: construction (additive / joint) and weights (fixed uniform / estimated by inner CV). All four
cells share inputs, labels, normalization, ridge grid and folds.

Usage: python3 kernel_construction_2x2.py <offset> <count>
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
NCAND = 8


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def sqdist(a, b):
    return (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)


def std_t(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 1e-8
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def rho(pred, tgt):
    def rank(v):
        return torch.argsort(torch.argsort(v)).double()
    a, b = rank(pred), rank(tgt)
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (a.norm() * b.norm()).clamp_min(1e-12))


def build(bases, tr, te, w, mode):
    """Return (G, Gq) for the requested construction, with every block standardized on the training fold."""
    D, Dq, L = [], [], []
    for b in bases:
        xm, xmv = std_t(b[tr], b[te])
        D.append(sqdist(xm, xm) / (2.0 * b.shape[1]))
        Dq.append(sqdist(xmv, xm) / (2.0 * b.shape[1]))
        L.append(b.shape[1])
    if mode == "additive":
        G = None
        Gq = None
        for j in range(len(bases)):
            t1 = torch.exp(-D[j]) * w[j]
            t2 = torch.exp(-Dq[j]) * w[j]
            G = t1 if G is None else G + t1
            Gq = t2 if Gq is None else Gq + t2
        n = sum(w)
        return G / n, Gq / n
    # joint: sum the scaled distances, then exponentiate once
    Dt = None
    Dqt = None
    for j in range(len(bases)):
        t1 = D[j] * w[j]
        t2 = Dq[j] * w[j]
        Dt = t1 if Dt is None else Dt + t1
        Dqt = t2 if Dqt is None else Dqt + t2
    n = sum(w)
    return torch.exp(-Dt / n), torch.exp(-Dqt / n)


def solve(G, Gq, y, tr, te, lam):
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
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"kernel construction 2x2, {len(assays)} assays", flush=True)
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
            bases = [F[:, j * W:(j + 1) * W] for j in range(9)]
            bases.append(sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV))
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            M = len(bases)
            w_unif = [1.0] * M
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 100 or len(te) < 20:
                        continue
                    for mode in ("additive", "joint"):
                        for wt in ("fixed", "learned"):
                            if wt == "fixed":
                                G, Gq = build(bases, tr, te, w_unif, mode)
                            else:
                                best, bw = -2.0, None
                                rng = np.random.default_rng(5 + f)
                                for _ in range(NCAND):
                                    cand = list(rng.dirichlet(np.ones(M)))
                                    acc, m = 0.0, 0
                                    for _s in range(2):
                                        p_ = rng.permutation(len(tr))
                                        a = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                        b = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                        Ga, Gqa = build(bases, a, b, cand, mode)
                                        r_ = solve(Ga, Gqa, y, a, b, LAM)
                                        if r_ is not None:
                                            acc += r_; m += 1
                                    if m and acc / m > best:
                                        best, bw = acc / m, cand
                                if bw is None:
                                    G, Gq = build(bases, tr, te, w_unif, mode)
                                else:
                                    G, Gq = build(bases, tr, te, bw, mode)
                            r = solve(G, Gq, y, tr, te, LAM)
                            if r is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "mode": mode, "wt": wt, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:70]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"kc2_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (mode, wt), g in df.groupby(["mode", "wt"]):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  KC2 {mode:9s} {wt:8s} {sc:.6f} ({per.shape[0]})", flush=True)
    print("KC2_DONE", flush=True)


if __name__ == "__main__":
    main()
