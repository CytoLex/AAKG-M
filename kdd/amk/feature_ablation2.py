"""Feature ablation, corrected: the per-site block comes from features.pt, not the block dump.

AMK's fitting code loads its main features from `features/<assay>/features.pt`, key `features`. The earlier run of this
ablation used the separate `block_*.pt` files, which are a chunked dump and not necessarily the same tensor. This version
loads the real one, checks it against the dump, aligns everything on the `mutants` list, and sweeps a wider ridge grid.

Arms, all sharing the side block, both identity indicators, per-assay standardisation on training rows, folds and
aggregation:
  per_site   features.pt `features`       10368 dims  (what AMK actually uses)
  pooled     mean-pooled ESM-2 mutant      1280 dims  (what Kermut's k_seq uses)
  both       the two as separate Gaussian blocks

Usage: python3 feature_ablation2.py <n_assays> [ridges] [offset]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
RIDGES = tuple(float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1e-4,1e-3,1e-2,1e-1,1,10").split(","))
OFFSET = int(sys.argv[3]) if len(sys.argv) > 3 else 0


def standardise(train, evaluate):
    center = train.mean(0)
    scale = train.std(0, unbiased=False)
    active = scale > 0
    std = torch.where(active, scale, torch.ones_like(scale))
    return (torch.where(active, (train - center) / std, torch.zeros_like(train)),
            torch.where(active, (evaluate - center) / std, torch.zeros_like(evaluate)))


def gauss_block(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def fit_predict(blocks_train, blocks_test, ind_train, ind_test, y):
    total, total_test = None, None
    for key in blocks_train:
        x, xv = standardise(blocks_train[key], blocks_test[key])
        g, gv = gauss_block(x, x), gauss_block(xv, x)
        total, total_test = (g, gv) if total is None else (total + g, total_test + gv)
    for key in ind_train:
        total = total + (ind_train[key][:, None] == ind_train[key][None, :]).float()
        total_test = total_test + (ind_test[key][:, None] == ind_train[key][None, :]).float()
    nb = len(blocks_train) + len(ind_train)
    total, total_test = total / nb, total_test / nb
    out = {}
    for lam in RIDGES:
        reg = total.clone()
        reg.diagonal().add_(lam)
        try:
            alpha = torch.cholesky_solve(y[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
        except Exception:
            continue
        out[lam] = (total_test.double() @ alpha).ravel().cpu().numpy()
    return out


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in POOLED.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"assays {len(assays)} from offset {OFFSET} | ridges {RIDGES} | device {DEV}", flush=True)
    rows = []
    consistency = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        site = fp["features"].float().to(DEV)
        site_mut = [str(m) for m in fp["mutants"]]
        blocks = sorted((SITE / assay).glob("block_*.pt"))
        if blocks:
            dump = torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in blocks], 0).float()
            if dump.shape == site.shape:
                consistency.append(float((dump.to(DEV) - site).abs().max()))
        pooled_npz = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
        mutant = np.asarray(pooled_npz["mutant"]).astype(str)
        y_all = np.asarray(pooled_npz["DMS_score"], np.float64)
        pooled_full = torch.from_numpy(np.asarray(pooled_npz["mut"], np.float32))
        idx = {m: i for i, m in enumerate(site_mut)}
        row_of = np.array([idx.get(m, -1) for m in mutant])
        keep = np.where(row_of >= 0)[0]
        if len(keep) < 50:
            continue
        row_of, mutant, y_all = row_of[keep], mutant[keep], y_all[keep]
        site = site[torch.as_tensor(row_of)]
        pooled = pooled_full[torch.as_tensor(keep)].to(DEV)
        side_raw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        side_idx = {m: i for i, m in enumerate(np.asarray(side_raw["mutants"]).astype(str))}
        srow = np.array([side_idx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 50:
            continue
        site, pooled, y_all = site[torch.as_tensor(ok)], pooled[torch.as_tensor(ok)], y_all[ok]
        s = torch.as_tensor(srow[ok])
        side = side_raw["side"].float().to(DEV)[s]
        wtI, mutI = side_raw["wt"].to(DEV)[s], side_raw["mut"].to(DEV)[s]
        for scheme in SCHEMES:
            fold = np.asarray(pooled_npz[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 100 or len(te) < 50:
                    continue
                ytr = y_all[tr]
                ytr = torch.from_numpy((ytr - ytr.mean()) / (ytr.std() + 1e-12)).to(DEV)
                for name, blockset in (("per_site", {"site": site}), ("pooled", {"pooled": pooled}),
                                       ("both", {"site": site, "pooled": pooled})):
                    bt = {c: v[torch.as_tensor(tr)] for c, v in blockset.items()}
                    be = {c: v[torch.as_tensor(te)] for c, v in blockset.items()}
                    bt["side"], be["side"] = side[torch.as_tensor(tr)], side[torch.as_tensor(te)]
                    it = {"wt": wtI[torch.as_tensor(tr)], "mut": mutI[torch.as_tensor(tr)]}
                    ie = {"wt": wtI[torch.as_tensor(te)], "mut": mutI[torch.as_tensor(te)]}
                    for lam, pred in fit_predict(bt, be, it, ie, ytr).items():
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "arm": name,
                                     "ridge": lam, "r": spearmanr(pred, y_all[te]).correlation})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = f"/tmp/fa2_rows_{OFFSET}.csv"
    df.to_csv(out, index=False)
    if consistency:
        print(f"block dump vs features.pt max abs diff: {max(consistency):.3e} "
              f"(n={len(consistency)})", flush=True)
    for (arm, lam), g in df.groupby(["arm", "ridge"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        if per.empty:
            continue
        score = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {arm:9s} lam {lam:<8g} {score:.6f}  ({per.shape[0]} assays)", flush=True)
    print("FA2_DONE", flush=True)


if __name__ == "__main__":
    main()
