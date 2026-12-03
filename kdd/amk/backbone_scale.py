"""Does backbone scale matter inside the ESM-2 family?

The cached series is ESM-2 35M (480 dims), 150M (640) and 650M (1280) as whole-sequence means, plus ESM-C per-residue
(10,368). The 35M and 150M caches cover only 10 and 56 assays, so this runs the comparison on the 56 that have both 150M and
650M, holding the kernel, the mean arm, the side block and the structural block fixed.

The point is not to build a model but to answer one question: if backbone scale mattered here, 650M should beat 150M by a
visible margin on the same assays. If it does not, then the backbone family -- not its size -- is what the model depends on.

Usage: python3 backbone_scale.py [n_assays]
"""
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
E = R / "cytolex-aakg-s-1030-v1"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = float(os.environ.get("AAKG_LAM", "0.3"))
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def main():
    have150 = {Path(p).stem for p in glob.glob(str(E / "emb150_full" / "*.npz"))}
    have650 = {Path(p).stem for p in glob.glob(str(E / "emb650_full2" / "*.npz"))}
    assays = sorted(have150 & have650)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
    assays = assays[:n]
    print(f"assays with both 150M and 650M: {len(assays)} | device {DEV}", flush=True)
    ref = pd.read_csv(REF).set_index("DMS_id")
    rows = []
    for k, assay in enumerate(assays):
        try:
            z15 = np.load(E / "emb150_full" / f"{assay}.npz", allow_pickle=True)
            z65 = np.load(E / "emb650_full2" / f"{assay}.npz", allow_pickle=True)
            m15 = np.asarray(z15["mut"], np.float32)
            m65 = np.asarray(z65["mut"], np.float32)
            mut = np.asarray(z65["mutant"]).astype(str)
            y = np.asarray(z65["DMS_score"], np.float64)
            s = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            sidx = {m: i for i, m in enumerate(np.asarray(s["mutants"]).astype(str))}
            keep = np.array([i for i, m in enumerate(mut) if m in sidx])
            if len(keep) < 200:
                continue
            mut_k, y_k = mut[keep], y[keep]
            side = s["side"].float().to(DEV)[torch.as_tensor([sidx[m] for m in mut_k])]
            a15 = torch.from_numpy(m15[keep]).to(DEV)
            a65 = torch.from_numpy(m65[keep]).to(DEV)
            for scheme in SCHEMES:
                fold = np.asarray(z65[scheme], np.int64)[keep]
                for f in range(5):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    yy = y_k[tr]
                    yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                    itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                    xs, xsv = std(side[itr], side[ite])
                    g_side, g_side_te = gauss(xs, xs), gauss(xsv, xs)
                    for name, emb in (("esm150", a15), ("esm650", a65)):
                        xe, xev = std(emb[itr], emb[ite])
                        g = (gauss(xe, xe) + g_side) / 2
                        gq = (gauss(xev, xe) + g_side_te) / 2
                        reg = g.clone(); reg.diagonal().add_(LAM)
                        try:
                            alpha = torch.cholesky_solve(yz[:, None].double(),
                                                         torch.linalg.cholesky(reg.double())).ravel()
                        except Exception:
                            continue
                        pred = (gq.double() @ alpha).cpu().numpy()
                        tgt = y_k[te]
                        if len(np.unique(pred)) < 3 or len(np.unique(tgt)) < 3:
                            continue
                        r = spearmanr(pred, tgt).correlation
                        if np.isfinite(r):
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": name, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 20 == 0:
            print(f"  {k+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  {cfg} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("SCALE_DONE", flush=True)


if __name__ == "__main__":
    main()
