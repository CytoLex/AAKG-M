"""Learn a cross-assay geometry for the mutation representation, then use it in the unchanged kernel.

Three attempts at "learn something on top" are often conflated and only two have been run. The per-assay adapter learned a
geometry from a few thousand within-assay samples and returned -0.0016. A cross-assay linear probe transferred a *direction*
and reached 0.307 against the kernel's 0.624 and cost -0.008 as a prior. A cross-assay contrastive projection has not been
run, and the distinction matters: a probe says "fitness points this way", which the per-assay kernel already fits for itself,
while a projection says "these two variants are alike", after which the kernel fits its own direction inside that geometry.

Design, with the leakage rule that decides whether the result means anything:

  * the projection is trained ONLY on assays outside this shard's targets -- never on the targets, never with them as pair
    partners, at any point
  * one projection per shard, trained once and reused for all of that shard's target assays, so the cost does not multiply
    by 217 and neither does the leakage surface
  * supervision is the cosine regressed on the normalised fitness difference, which uses every pair rather than a thresholded
    subset and is smooth
  * the kernel, the side block, the mean arm and the recipe are unchanged; only the main block is replaced, and the ridge is
    re-selected per fold because the block width changes

Usage: python3 contrastive_proj.py <offset> <count>
"""
import json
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
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAMBDAS = (0.03, 0.1, 0.3, 1.0)
DIM = 256
POOL_ASSAYS = int(os.environ.get("AAKG_POOL", "48"))
EPOCHS = int(os.environ.get("AAKG_EPOCHS", "12"))


class Proj(nn.Module):
    def __init__(self, din, dout):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(din, 1024), nn.GELU(), nn.Linear(1024, dout))

    def forward(self, x):
        z = self.net(x)
        return z / z.norm(dim=1, keepdim=True).clamp_min(1e-6)


def load_assay(assay, device="cpu"):
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    import numpy as np
    pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
    muts = [str(m) for m in fp["mutants"]]
    idx = {m: i for i, m in enumerate(muts)}
    pm = np.asarray(pn["mutant"]).astype(str)
    y = np.asarray(pn["DMS_score"], np.float64)
    keep = [i for i, m in enumerate(pm) if m in idx]
    if len(keep) < 200:
        return None
    X = fp["features"].float()[torch.as_tensor([idx[pm[i]] for i in keep])]
    yy = y[keep]
    return X, yy, [pm[i] for i in keep], pn, np.asarray(keep)


def train_projection(pool, din):
    m = Proj(din, DIM).to(DEV)
    opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
    for ep in range(EPOCHS):
        tot, n = 0.0, 0
        for X, ys in pool:
            X, ys = X.to(DEV), ys.to(DEV)
            z = m(X)
            cos = z @ z.T
            d = (ys[:, None] - ys[None, :]).abs()
            tgt = (1.0 - d).clamp(-1.0, 1.0)          # normalised scores, |diff| in [0,2]
            loss = ((cos - tgt) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss); n += 1
        print(f"    epoch {ep+1}/{EPOCHS} loss {tot/max(n,1):.4f}", flush=True)
    return m.eval()


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def score(main, side, y, tr, te, lam):
    from scipy.stats import spearmanr
    xm, xmv = std(main[tr], main[te])
    xs, xsv = std(side[tr], side[te])
    g = (gauss(xm, xm) + gauss(xs, xs)) / 2
    gq = (gauss(xmv, xm) + gauss(xsv, xs)) / 2
    yy = y[tr]
    yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
    reg = g.clone().double(); reg.diagonal().add_(lam)
    try:
        a = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    pred = (gq.double() @ a).cpu().numpy()
    tgt = y[te].detach().cpu().numpy()
    if len(set(tgt.tolist())) < 3:
        return None
    r = spearmanr(pred, tgt).correlation
    return float(r) if r == r else None


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 27
    import numpy as np
    import pandas as pd
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    targets = assays[off:off + cnt]
    others = [a for a in assays if a not in targets]
    import random as _r
    _r.seed(off)
    _r.shuffle(others)
    pool_names = others[:POOL_ASSAYS]
    print(f"shard {off}: {len(targets)} targets, training pool {len(pool_names)} other assays | {DEV}", flush=True)

    pool = []
    for a in pool_names:
        r = load_assay(a)
        if r is None:
            continue
        X, yy, _, _, _ = r
        ys = (yy - yy.mean()) / (yy.std() + 1e-12)
        pool.append((X, torch.from_numpy(ys).float()))
    print(f"  pool variants: {sum(len(p[1]) for p in pool)}", flush=True)
    proj = train_projection(pool, pool[0][0].shape[1])
    torch.save(proj.state_dict(), OUT / f"proj_{off}.pt")
    print(f"  projection saved ({sum(p.numel() for p in proj.parameters())/1e6:.1f}M params)", flush=True)
    del pool

    rows = []
    for k, assay in enumerate(targets):
        try:
            r = load_assay(assay)
            if r is None:
                continue
            X, yy, muts, pn, keep = r
            side_raw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            sidx = {m: i for i, m in enumerate(np.asarray(side_raw["mutants"]).astype(str))}
            ok = [i for i, m in enumerate(muts) if m in sidx]
            if len(ok) < 200:
                continue
            X = X[torch.as_tensor(ok)]
            yy = yy[ok]
            side = side_raw["side"].float()[torch.as_tensor([sidx[muts[i]] for i in ok])].to(DEV)
            with torch.no_grad():
                Z = proj(X.to(DEV))
            X6 = X.to(DEV)
            y = torch.from_numpy(yy).float().to(DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep][ok] if len(pn[scheme]) == len(pn["mutant"]) else pn[scheme][ok]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    for tag, M in (("600M", X6), ("proj", Z)):
                        for lam in LAMBDAS:
                            s = score(M, side, y, tr, te, lam)
                            if s is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": tag, "lam": lam, "r": s})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 5 == 0:
            print(f"  {k+1}/{len(targets)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"contr_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    for (cfg, lam), g in df.groupby(["cfg", "lam"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        if per.empty:
            continue
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {off} {cfg:5s} lam {lam:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("CONTRAST_DONE", flush=True)


if __name__ == "__main__":
    main()
