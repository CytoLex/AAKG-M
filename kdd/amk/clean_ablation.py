"""Can the method be made cleaner without losing anything?

Three simplifications, each testable, each of which would remove machinery from the description if it holds:

  A. the main block holds nine 1,152-dimension chunks, but identification showed only six distinct views exist --
     chunks 1, 2 and 8 are all the windowed difference, and chunk 0 is noise. Dropping the redundant copies takes the
     block from 10,368 to 6,912 dimensions with no information loss if the score holds.
  B. the LLR + MSA side block has never been ablated on the current configuration. If it contributes nothing it is
     another term to justify.
  C. the per-assay selection over block subsets is the most complex part of the pipeline. If a single fixed
     configuration matches it, the machinery is not earning its keep.

Usage: python3 clean_ablation.py <offset> <count>
"""
import json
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

# which of the nine 1,152-dim chunks carry distinct information, from the identification:
#   3 site wt, 4 site mut, 5 site delta, 6 window wt, 7 window mut, 8 window delta
KEEP6 = [3, 4, 5, 6, 7, 8]
DROP_ALL9 = list(range(9))


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def score(main, side, has_side, y, tr, te, lam):
    xm, xmv = std(main[tr], main[te])
    g = gauss(xm, xm)
    gq = gauss(xmv, xm)
    n = 1
    if has_side and side is not None:
        xs, xsv = std(side[tr], side[te])
        g = g + gauss(xs, xs)
        gq = gq + gauss(xsv, xs)
        n = 2
    g = g / n
    gq = gq / n
    yy = y[tr]
    yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
    reg = g.clone().double(); reg.diagonal().add_(lam)
    try:
        al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    pred = (gq.double() @ al).double()
    tgt = y[te].double()
    if int(torch.unique(tgt).numel()) < 3:
        return None
    def rank(v):
        return torch.argsort(torch.argsort(v)).double()
    a1, b1 = rank(pred), rank(tgt)
    a1 = a1 - a1.mean(); b1 = b1 - b1.mean()
    den = (a1.norm() * b1.norm()).clamp_min(1e-12)
    r = float((a1 * b1).sum() / den)
    return r if r == r else None


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 27
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"shard {off}: {len(assays)} assays", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in fp["mutants"]]
            pm = np.asarray(pn["mutant"]).astype(str)
            yv = np.asarray(pn["DMS_score"], np.float64)
            i6 = {x: i for i, x in enumerate(muts)}
            isd = {x: i for i, x in enumerate([str(m) for m in sraw["mutants"]])}
            keep = [i for i, x in enumerate(pm) if x in i6 and x in isd]
            if len(keep) < 200:
                continue
            F = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])]
            W = F.shape[1] // 9
            full = F.to(DEV)
            six = F.view(len(keep), 9, W)[:, KEEP6, :].reshape(len(keep), 6 * W).to(DEV)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    variants = (("full9_side", full, True), ("six_side", six, True), ("full9_noside", full, False))
                    for tag, M, hs in variants:
                        for lam in LAMBDAS:
                            r = score(M, side, hs, y, tr, te, lam)
                            if r is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": tag, "lam": lam, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 5 == 0:
            print(f"  {k+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"clean_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (cfg, lam), g in df.groupby(["cfg", "lam"]):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  SHARD {off} {cfg:14s} lam {lam:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("CLEAN_DONE", flush=True)


if __name__ == "__main__":
    main()
