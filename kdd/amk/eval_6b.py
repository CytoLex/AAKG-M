"""Does the 6B representation improve the single model? Same kernel, same recipe, larger backbone.

The comparison this must make honestly:

  * the 6B block replaces the main block and nothing else changes -- same side block, same mean arm, same assembly
  * **the ridge is re-selected per fold**, because the block width changes from 10,368 to 9 x 2,560 = 23,040 and the kernel's
    length scale is proportional to block width in this model, so carrying the old lambda over would compare two different
    regularisation regimes
  * the reference is the current model at *its* best ridge on the same folds, recomputed here rather than quoted

Reported per assay, then aggregated the way the benchmark does.

Usage: python3 eval_6b.py <offset> <count> <out_dir>
"""
import glob
import json
import os
import sys
from pathlib import Path

import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
FEAT6B = R / "feat6b"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAMBDAS = (0.03, 0.1, 0.3, 1.0)


def gauss(a, b, ls=1.0):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / (max(a.shape[1], 1) * ls))


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def fit_score(main, side, y, tr, te, lam):
    xm, xmv = std(main[tr], main[te])
    xs, xsv = std(side[tr], side[te])
    g = (gauss(xm, xm) + gauss(xs, xs)) / 2
    gq = (gauss(xmv, xm) + gauss(xsv, xs)) / 2
    yy = y[tr]
    yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).float().to(DEV)
    reg = g.clone().double(); reg.diagonal().add_(lam)
    try:
        alpha = torch.cholesky_solve(yz.double()[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    pred = (gq.double() @ alpha).cpu().numpy()
    tgt = y[te]
    if len(set(tgt.tolist())) < 3:
        return None
    r = spearmanr(pred, tgt).correlation
    return float(r) if r == r else None


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 6
    out = Path(sys.argv[3] if len(sys.argv) > 3 else "/tmp")
    out.mkdir(parents=True, exist_ok=True)
    import pandas as pd
    ref = pd.read_csv(REF).set_index("DMS_id")
    have6b = {Path(p).stem for p in glob.glob(str(FEAT6B / "*.pt"))}
    assays = sorted(a for a in have6b if (SITE / a / "features.pt").is_file())[off:off + cnt]
    print(f"shard {off}: {len(assays)} assays with 6B features | device {DEV}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            f6 = torch.load(FEAT6B / f"{assay}.pt", map_location="cpu", weights_only=False).float()
            pn = __import__("numpy").load(POOLED / f"{assay}.npz", allow_pickle=True)
            side_raw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts6 = [str(m) for m in fp["mutants"]]
            muts6b = [str(m) for m in side_raw["mutants"]]
            p_mut = __import__("numpy").asarray(pn["mutant"]).astype(str)
            y_all = __import__("numpy").asarray(pn["DMS_score"], __import__("numpy").float64)
            i6 = {m: i for i, m in enumerate(muts6)}
            i6b = {m: i for i, m in enumerate(muts6b)}
            keep = [i for i, m in enumerate(p_mut) if m in i6 and m in i6b]
            if len(keep) < 200:
                continue
            main600 = fp["features"].float().to(DEV)[torch.as_tensor([i6[p_mut[i]] for i in keep])]
            main6b = f6.to(DEV)[torch.as_tensor([i6b[p_mut[i]] for i in keep])]
            side = side_raw["side"].float().to(DEV)[torch.as_tensor([i6b[p_mut[i]] for i in keep])]
            y = torch.from_numpy(y_all[keep]).float().to(DEV)
            for scheme in SCHEMES:
                fold = __import__("numpy").asarray(pn[scheme], __import__("numpy").int64)[keep]
                for f in range(5):
                    tr = torch.as_tensor(__import__("numpy").where(fold != f)[0])
                    te = torch.as_tensor(__import__("numpy").where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    for tag, M in (("600M", main600), ("6B", main6b)):
                        for lam in LAMBDAS:
                            r = fit_score(M, side, y, tr, te, lam)
                            if r is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": tag, "lam": lam, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(out / f"eval6b_{off}.csv", index=False)
    print(f"rows {len(df)}", flush=True)
    for (cfg, lam), g in df.groupby(["cfg", "lam"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        if per.empty:
            continue
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {off} {cfg:5s} lam {lam:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("EVAL6B_DONE", flush=True)


if __name__ == "__main__":
    main()
