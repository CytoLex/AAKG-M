"""Average or product: how should two kernel blocks be combined?

The method's composite kernel is an **arithmetic mean** of the main-block kernel and the side-block kernel. Nothing about that is forced.
The alternative is a **geometric mean** — the product taken to the power 1/2 — and the two are different functions rather than
reparameterisations of one another:

    mean     G = (G_main + G_side) / 2
    product  G = sqrt(G_main * G_side)

**Why this is worth a run.** The whole estimability line turned out to be measuring how the representation is cut, and the arithmetic
mean is where the cutting bites: by AM-GM the mean of sub-kernels is greater than their geometric mean whenever the sub-kernels differ,
as they always do. A geometric mean of per-block kernels *is* the kernel on the concatenated blocks, so if products are better the
method improves without adding anything — it changes how existing pieces are combined, not which pieces exist.

**Both are tested at the same ridge grid on the same folds**, so the comparison isolates the combination rule.

Usage: python3 kernel_combination.py <offset> <count>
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
LAMBDAS = (0.03, 0.1, 0.3, 1.0)
EPS = 1e-12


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


def score(main, side, y, tr, te, lam, rule):
    xm, xmv = std(main[tr], main[te])
    xs, xsv = std(side[tr], side[te])
    gm, gmq = gauss(xm, xm, main.shape[1]), gauss(xmv, xm, main.shape[1])
    gs, gsq = gauss(xs, xs, side.shape[1]), gauss(xsv, xs, side.shape[1])
    if rule == "mean":
        G, Gq = (gm + gs) / 2, (gmq + gsq) / 2
    else:
        G = (gm.clamp_min(EPS) * gs.clamp_min(EPS)).sqrt()
        Gq = (gmq.clamp_min(EPS) * gsq.clamp_min(EPS)).sqrt()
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
    print(f"kernel combination, {len(assays)} assays", flush=True)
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
            M = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])].to(DEV)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    for rule in ("mean", "product"):
                        for lam in LAMBDAS:
                            r = score(M, side, y, tr, te, lam, rule)
                            if r is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "rule": rule, "lam": lam, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"rule_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (rule, lam), g in df.groupby(["rule", "lam"]):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  RULE {rule:8s} lam {lam:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("RULE_DONE", flush=True)


if __name__ == "__main__":
    main()
