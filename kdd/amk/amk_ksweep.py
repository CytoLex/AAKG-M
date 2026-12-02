"""The full AMK-style fit: two mean arms, identity-indicator ablation, ridge sweep, whole panel.

Reimplemented from kernel_readout_v1.py, which fits two predictors per fold and takes their residuals before the
Cholesky solve:

  normalise the training target per assay
  K-feature         mean = b, a constant
  K-explicit-mean   mean = a*llr + (b - a*mean(llr)), a from regressing the normalised target on centred llr
  residual          normalised - mean
  alpha             cholesky_solve(K + lam I, residual)
  prediction        K_test @ alpha + mean_test

The kernel is [G(sequence block) + G(side) + w_wt*1[wt equal] + w_mut*1[mut equal]] / n_blocks, and this script toggles
the identity weights and the mean model so the ablation the review asked for falls out of one pass.

Everything joins on the mutant string, never on row position.

Usage: python3 amk_ksweep.py <n_assays> [offset]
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
RIDGES = (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0)
INDICATORS = {"both": (1.0, 1.0), "none": (0.0, 0.0)}
MEANS = ("constant", "llr")
BLOCKS = ("per_site", "pooled")

N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0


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


def mean_parts(ytr, llr_tr, llr_te, kind):
    """Return (train mean, test mean) for one mean arm, on the normalised target scale."""
    if kind == "zero":
        return torch.zeros((), device=ytr.device), torch.zeros_like(llr_te)
    b = ytr.mean()
    if kind == "constant":
        return b, torch.full_like(llr_te, b)
    lc = llr_tr - llr_tr.mean()
    denom = lc.square().sum()
    a = (lc * (ytr - b)).sum() / denom if float(denom) > 0 else torch.zeros((), device=ytr.device)
    return a * (llr_tr - llr_tr.mean()) + b, a * (llr_te - llr_tr.mean()) + b


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    pool = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    have_pooled = {p.stem for p in POOLED.glob("*.npz")}
    names = [a for a in pool if a in have_pooled]
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"panel {len(ref)} | features.pt {len(pool)} | also pooled {len(names)} | this shard {len(assays)} "
          f"| device {DEV}", flush=True)
    missing = sorted(set(ref.index) - set(names))
    if missing and OFFSET == 0:
        print(f"  no features/pooled for {len(missing)}: {missing[:8]}", flush=True)
    rows, skipped = [], []
    for k, assay in enumerate(assays):
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            site = fp["features"].float().to(DEV)
            site_mut = [str(m) for m in fp["mutants"]]
            llr_site = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            mutant = np.asarray(pn["mutant"]).astype(str)
            y_all = np.asarray(pn["DMS_score"], np.float64)
            pooled_all = torch.from_numpy(np.asarray(pn["mut"], np.float32)).to(DEV)
            idx = {m: i for i, m in enumerate(site_mut)}
            row = np.array([idx.get(m, -1) for m in mutant])
            keep = np.where(row >= 0)[0]
            row = row[keep]
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
            srow = np.array([sidx.get(m, -1) for m in mutant[keep]])
            ok = np.where(srow >= 0)[0]
            if len(ok) < 10:
                skipped.append((assay, f"only {len(ok)} joined rows"))
                continue
            row, srow = row[ok], srow[ok]
            y_all = y_all[keep][ok]
            site = site[torch.as_tensor(row)]
            llr = llr_site[torch.as_tensor(row)]
            pooled = pooled_all[torch.as_tensor(keep)][torch.as_tensor(ok)]
            st = torch.as_tensor(srow)
            side = sraw["side"].float().to(DEV)[st]
            wtI, mutI = sraw["wt"].to(DEV)[st], sraw["mut"].to(DEV)[st]
            for scheme in SCHEMES:
                fold = np.asarray(pn[scheme], np.int64)[keep][ok]
                for f in range(5):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 10 or len(te) < 3:
                        continue
                    yy = y_all[tr]
                    yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV)
                    itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                    for blk in BLOCKS:
                        seq = site if blk == "per_site" else pooled
                        base, base_te = None, None
                        for part in (seq, side):
                            x, xv = standardise(part[itr], part[ite])
                            g, gv = gauss_block(x, x), gauss_block(xv, x)
                            base, base_te = (g, gv) if base is None else (base + g, base_te + gv)
                        eq_wt = (wtI[itr][:, None] == wtI[itr][None, :]).float()
                        eq_mut = (mutI[itr][:, None] == mutI[itr][None, :]).float()
                        eq_wt_te = (wtI[ite][:, None] == wtI[itr][None, :]).float()
                        eq_mut_te = (mutI[ite][:, None] == mutI[itr][None, :]).float()
                        for iname, (ww, wm) in INDICATORS.items():
                            # Two normalisations. "fixed" divides by 4 always, which is what the code did, and which
                            # silently changes the effective ridge strength when the identity terms are switched off:
                            # the diagonal goes 1.0 -> 0.5, so the same lambda regularises twice as hard. "active"
                            # divides by the number of terms that are actually present, so the two cells differ only in
                            # which information enters and not in scale.
                            n_active = 2.0 + (1.0 if ww else 0.0) + (1.0 if wm else 0.0)
                            for norm, div in (("fixed", 4.0), ("active", n_active)):
                              gram = (base + ww * eq_wt + wm * eq_mut) / div
                              gram_te = (base_te + ww * eq_wt_te + wm * eq_mut_te) / div
                              for lam in RIDGES:
                                reg = gram.clone()
                                reg.diagonal().add_(lam)
                                try:
                                    fac = torch.linalg.cholesky(reg.double())
                                except Exception:
                                    continue
                                for mkind in MEANS:
                                    mtr, mte = mean_parts(yz, llr[itr], llr[ite], mkind)
                                    alpha = torch.cholesky_solve((yz - mtr)[:, None].double(), fac).ravel()
                                    pred = (gram_te.double() @ alpha + mte.double()).cpu().numpy()
                                    tgt = y_all[te]
                                    if len(np.unique(tgt)) < 3 or len(np.unique(pred)) < 3:
                                        continue
                                    r = spearmanr(pred, tgt).correlation
                                    if not np.isfinite(r):
                                        continue
                                    rows.append({"assay": assay, "scheme": scheme, "fold": f, "block": blk,
                                                 "mean": mkind, "ind": iname, "norm": norm,
                                                 "ridge": lam, "r": r})
            if (k + 1) % 10 == 0:
                print(f"  {k+1}/{len(assays)} assays", flush=True)
        except Exception as e:
            skipped.append((assay, f"{type(e).__name__} {str(e)[:60]}"))
    df = pd.DataFrame(rows)
    import os as _os
    _out = Path(_os.environ.get("AAKG_OUT", "/tmp"))
    _out.mkdir(parents=True, exist_ok=True)
    df.to_csv(f"{_out}/ksweep_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays covered {df.assay.nunique()} | skipped {len(skipped)}", flush=True)
    if skipped and OFFSET == 0:
        for s in skipped[:6]:
            print("  skipped", s, flush=True)
    collected = {}
    for key, g in df.groupby(["block", "mean", "ind", "norm", "ridge"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        if per.empty:
            continue
        score = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        collected[key] = (float(score), int(per.shape[0]))
    for (blk, mk, iname, nrm), grp in pd.Series({k: v[0] for k, v in collected.items()}).groupby(level=[0, 1, 2, 3]):
        lam_best = grp.idxmax()
        lam = lam_best[4]
        print(f"  SHARD {OFFSET} {blk:9s} mean {mk:9s} ind {iname:5s} norm {nrm:6s} best lam {lam:<7g} "
              f"{collected[lam_best][0]:.6f} ({collected[lam_best][1]} assays)", flush=True)
    print("KSWEEP_DONE", flush=True)


if __name__ == "__main__":
    main()
