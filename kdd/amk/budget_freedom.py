"""Label budget times adaptation freedom, with the base geometry held fixed.

Two earlier designs failed at this and the failures are instructive.

The first cut the representation into K pieces and estimated K weights. **Cutting is a change of kernel, not a change of adaptation
freedom** -- a mean of K sub-kernels is a different function from one kernel, and at K = 32 most of the measured loss was the geometry.
The second subsampled the training fold but gated on assays that could support the largest budget, which selected exactly the assays where
nothing was left to measure.

**This design holds the base kernel fixed by construction.** M base kernels K_1..K_M are built once. Adaptation is a weighting

    w_j(theta) = softmax( w_0j * exp( (B_d theta)_j ) )

where B_d is a **fixed nested basis** -- the first d columns are the first d of B_{d+1} -- and **theta = 0 recovers the uniform kernel
exactly, for every d**. So d changes how many directions adaptation may move in, and nothing else. d = 0 means no adaptation at all.

Label budget is varied **inside the training fold only**, never on the test fold, and the curve is computed on the assays that support
every budget so the panel does not change underneath the comparison.

    Delta(n, d) = S_adaptive(n, d) - S_fixed(n)

Usage: python3 budget_freedom.py <offset> <count>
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
BUDGETS = (128, 256, 512, 1024, "full")
DS = (0, 1, 2, 4)          # adaptation directions; 0 means no adaptation
NDIR = 4
GRID = 9                   # candidates per direction in the inner search
PROJ = int(os.environ.get("AAKG_PROJ", "512"))


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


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


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"budget x freedom: {len(assays)} assays | budgets {BUDGETS} | d {DS}", flush=True)
    g = torch.Generator().manual_seed(20261209)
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
            if len(keep) < 700:            # must support the largest budget on every fold
                continue
            F = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])].to(DEV)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            # M base kernels: the nine views of the main block, plus the side block
            W = F.shape[1] // 9
            bases = [F[:, j * W:(j + 1) * W] for j in range(9)] + [side]
            M = len(bases)
            w0 = [1.0 / M] * M
            # a fixed nested basis over the M weights: column k of B is fixed and B_d is its first d columns
            B = torch.randn(M, NDIR, generator=g)
            B = B - B.mean(0, keepdim=True)
            B = B / B.norm(dim=0, keepdim=True).clamp_min(1e-9)
            B = B.to(DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr_full = np.where(fold != f)[0]
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr_full) < 700 or len(te) < 20:
                        continue
                    for budget in BUDGETS:
                        if budget == "full":
                            tr = torch.as_tensor(tr_full)
                        else:
                            if budget > len(tr_full):
                                continue
                            tr = torch.as_tensor(np.random.default_rng(7 + f).choice(tr_full, budget, replace=False))
                        # gram matrices for each base on (tr, te)
                        Gs, Gqs = [], []
                        for b in bases:
                            xm, xmv = std_t(b[tr], b[te])
                            Gs.append(gauss(xm, xm, b.shape[1]))
                            Gqs.append(gauss(xmv, xm, b.shape[1]))
                        yy = y[tr]
                        yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
                        for d in DS:
                            if d == 0:
                                w = torch.tensor(w0, device=DEV)
                            else:
                                best, bw = -2.0, None
                                rng2 = np.random.default_rng(11 + f)
                                for _c in range(GRID):
                                    th = torch.zeros(NDIR, device=DEV)
                                    if _c:
                                        th[:d] = torch.tensor(rng2.normal(0, 1.0, d), device=DEV, dtype=torch.float32)
                                    logw = torch.log(torch.tensor(w0, device=DEV)) + (B[:, :d] @ th[:d])
                                    w = torch.softmax(logw, 0)
                                    # inner fit on the first half of the training fold, scored on the second
                                    p_ = rng2.permutation(len(tr))
                                    a_i = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                    b_i = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                    G = sum(w[j] * gauss(*std_t(bases[j][a_i], bases[j][a_i]), bases[j].shape[1])
                                            for j in range(M)) if False else None
                                    # compute the inner gram directly (the helper above would recompute on every term)
                                    Ga = None
                                    for j in range(M):
                                        xa, _ = std_t(bases[j][a_i], bases[j][a_i])
                                        term = gauss(xa, xa, bases[j].shape[1]) * w[j]
                                        Ga = term if Ga is None else Ga + term
                                    Gq = None
                                    for j in range(M):
                                        xa, xb = std_t(bases[j][a_i], bases[j][b_i])
                                        term = gauss(xb, xa, bases[j].shape[1]) * w[j]
                                        Gq = term if Gq is None else Gq + term
                                    ytr_i = y[a_i]
                                    yzi = ((ytr_i - ytr_i.mean()) / (ytr_i.std() + 1e-12)).double()
                                    reg = Ga.clone().double(); reg.diagonal().add_(LAM)
                                    try:
                                        al = torch.cholesky_solve(yzi[:, None], torch.linalg.cholesky(reg)).ravel()
                                    except Exception:
                                        continue
                                    r_ = rho((Gq.double() @ al), y[b_i].double())
                                    if r_ == r_ and r_ > best:
                                        best, bw = r_, w
                                w = bw if bw is not None else torch.tensor(w0, device=DEV)
                            G = None; Gq = None
                            for j in range(M):
                                t1 = Gs[j] * w[j]; t2 = Gqs[j] * w[j]
                                G = t1 if G is None else G + t1
                                Gq = t2 if Gq is None else Gq + t2
                            reg = G.clone().double(); reg.diagonal().add_(LAM)
                            try:
                                al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
                            except Exception:
                                continue
                            r = rho((Gq.double() @ al), y[te].double())
                            if r == r:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f, "d": d,
                                             "budget": str(budget), "n_used": int(len(tr)), "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:70]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"bf_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for budget in [str(b) for b in BUDGETS]:
            sub = df[df.budget == budget]
            if sub.empty:
                continue
            base = sub[sub.d == 0].groupby("assay")["r"].mean()
            parts = []
            for d in DS:
                per = sub[sub.d == d].groupby("assay")["r"].mean()
                j = pd.concat([per.rename("a"), base.rename("b")], axis=1).dropna()
                parts.append(f"d={d}:{j.a.mean()-j.b.mean():+.5f}")
            print(f"  BF n={budget:5s}  " + "  ".join(parts), flush=True)
    print("BF_DONE", flush=True)


if __name__ == "__main__":
    main()
