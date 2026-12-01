"""Same kernel, three sequence-side feature sets: does per-site granularity carry anything?

The decisive comparison for what separates AMK from Kermut. Both are composite-kernel KRR; they differ in what the
sequence block measures:

  per-site     ESM-C embeddings at the mutated position, 10368 dims   (AMK's main block)
  pooled       mean-pooled ESM-2 over the mutant sequence, 1280 dims  (Kermut's k_seq input)
  both         the two as separate Gaussian blocks, kernel averaged over all blocks

Everything else is held fixed: the same side block (LLR + MSA), the same two identity indicators, the same per-assay
standardisation fitted on training rows only, the same fixed ridge strength, the same official folds and aggregation.

If pooled matches per-site, AMK's granularity buys nothing and the differentiation has to come from elsewhere. If
per-site is clearly ahead, granularity is the contribution.

Usage: python3 feature_ablation.py <n_assays> [ridge]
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
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 40
OFFSET = int(sys.argv[3]) if len(sys.argv) > 3 else 0
RIDGES = tuple(float(x) for x in (sys.argv[2] if len(sys.argv) > 2 else "1e-4,1e-3,1e-2,1e-1").split(","))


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


def fit_predict(blocks_train, blocks_test, ind_train, ind_test, y, ridge):
    """Kernel geometry in float32 as in kernel_readout_v1.py; the solve in float64."""
    out = None
    for key in blocks_train:
        x, yv = standardise(blocks_train[key], blocks_test[key])
        g = gauss_block(x, x)
        gtest = gauss_block(yv, x)
        out, out_test = (g, gtest) if out is None else (out + g, out_test + gtest)
    for key in ind_train:
        out = out + (ind_train[key][:, None] == ind_train[key][None, :]).float()
        out_test = out_test + (ind_test[key][:, None] == ind_train[key][None, :]).float()
    nb = len(blocks_train) + len(ind_train)
    out, out_test = out / nb, out_test / nb
    results = {}
    for lam in RIDGES:
        reg = out.clone()
        reg.diagonal().add_(lam)
        try:
            alpha = torch.cholesky_solve(y[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
        except Exception:
            results[lam] = None
            continue
        results[lam] = (out_test.double() @ alpha).ravel().cpu().numpy()
    return results


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in POOLED.glob("*.npz") if (SITE / p.stem).is_dir())[OFFSET:OFFSET + N_ASSAY]
    print(f"assays {len(assays)} from offset {OFFSET} | ridges {RIDGES} | device {DEV}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        pooled_npz = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
        mutants = np.asarray(pooled_npz["mutant"]).astype(str)
        y_all = np.asarray(pooled_npz["DMS_score"], np.float64)
        pooled = torch.from_numpy(np.asarray(pooled_npz["mut"], np.float32)).to(DEV)
        site_blocks = sorted((SITE / assay).glob("block_*.pt"))
        site = torch.cat([torch.load(b, map_location="cpu", weights_only=False) for b in site_blocks], 0).float().to(DEV)
        if site.shape[0] != len(mutants):
            print(f"  {assay}: row mismatch site {site.shape[0]} vs {len(mutants)}", flush=True)
            continue
        side_raw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        order = {m: i for i, m in enumerate(np.asarray(side_raw["mutants"]).astype(str))}
        keep = np.array([order.get(m, -1) for m in mutants])
        if (keep < 0).any():
            print(f"  {assay}: side coverage {int((keep >= 0).sum())}/{len(mutants)}", flush=True)
            continue
        side = side_raw["side"].float()[torch.as_tensor(keep)].to(DEV)
        wtI = side_raw["wt"][torch.as_tensor(keep)].to(DEV)
        mutI = side_raw["mut"][torch.as_tensor(keep)].to(DEV)
        for scheme in SCHEMES:
            fold = np.asarray(pooled_npz[scheme], np.int64)
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 100 or len(te) < 50:
                    continue
                ytr = y_all[tr]
                ytr = torch.from_numpy((ytr - ytr.mean()) / (ytr.std() + 1e-12)).to(DEV)
                for name, blocks in (("per_site", {"site": site}), ("pooled", {"pooled": pooled}),
                                     ("both", {"site": site, "pooled": pooled})):
                    blocks_tr = {k2: v[torch.as_tensor(tr)] for k2, v in blocks.items()}
                    blocks_te = {k2: v[torch.as_tensor(te)] for k2, v in blocks.items()}
                    blocks_tr["side"] = side[torch.as_tensor(tr)]
                    blocks_te["side"] = side[torch.as_tensor(te)]
                    ind_tr = {"wt": wtI[torch.as_tensor(tr)], "mut": mutI[torch.as_tensor(tr)]}
                    ind_te = {"wt": wtI[torch.as_tensor(te)], "mut": mutI[torch.as_tensor(te)]}
                    for lam, pred in fit_predict(blocks_tr, blocks_te, ind_tr, ind_te, ytr, 0.0).items():
                        if pred is None:
                            continue
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "arm": name,
                                     "ridge": lam, "r": spearmanr(pred, y_all[te]).correlation})
        if (k + 1) % 5 == 0:
            print(f"  {k+1}/{len(assays)} assays done", flush=True)
    df = pd.DataFrame(rows)
    out = f"/tmp/feature_ablation_rows_{OFFSET}.csv"
    df.to_csv(out, index=False)
    print("wrote", out, flush=True)
    print("\n=== official aggregation ===", flush=True)
    for (arm, lam), g in df.groupby(["arm", "ridge"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]])
        per = per.dropna()
        score = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {arm:9s} lam {lam:g} {score:.6f}  ({per.shape[0]} assays)", flush=True)
    print("FEATURE_ABLATION_DONE", flush=True)


if __name__ == "__main__":
    main()
