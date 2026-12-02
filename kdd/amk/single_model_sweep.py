"""Free hyperparameters of the single kernel-ridge model that were never tuned.

The released kernel is [G(main) + G(side)] / 2 with each G a squared exponential whose length scale is *the block width*
-- an arbitrary choice the original code hard-codes. This sweeps the two things that follow from it:

  ls_main    length scale as a multiple of the main block's width (1.0 is what ships)
  add_pooled whether a third Gaussian block over the pooled sequence embedding joins the per-site one

Everything else is held at the release configuration: per-site ESM-C main, LLR mean arm, no identity terms, active-term
normalisation. Closed form throughout, so each cell is one Cholesky solve per fold.

Usage: AAKG_LSMAIN=0.5,1,2 AAKG_ADDPOOLED=1 python3 single_model_sweep.py <n_assays> [offset]
"""
import os
import sys

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

import amk_ksweep as ks  # noqa: E402

N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LS_MAIN = [float(x) for x in os.environ.get("AAKG_LSMAIN", "0.5,1,2").split(",")]
ADD_POOLED = os.environ.get("AAKG_ADDPOOLED", "0") == "1"
RIDGES = (0.03, 0.1, 0.3)
DEV = ks.DEV


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / (max(a.shape[1], 1) * ls))


def main():
    ref = pd.read_csv(ks.REF).set_index("DMS_id")
    pool = sorted(p.stem for p in ks.SITE.glob("*") if (p / "features.pt").is_file())
    have_pooled = {p.stem for p in ks.POOLED.glob("*.npz")}
    names = [a for a in pool if a in have_pooled]
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"shard {OFFSET} | assays {len(assays)} | ls_main {LS_MAIN} | add_pooled {ADD_POOLED} | device {DEV}",
          flush=True)
    rows, skipped = [], []
    for k, assay in enumerate(assays):
        try:
            fp = torch.load(ks.SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            site = fp["features"].float().to(DEV)
            site_mut = [str(m) for m in fp["mutants"]]
            llr_site = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)
            pn = np.load(ks.POOLED / f"{assay}.npz", allow_pickle=True)
            mutant = np.asarray(pn["mutant"]).astype(str)
            y_all = np.asarray(pn["DMS_score"], np.float64)
            pooled_all = torch.from_numpy(np.asarray(pn["mut"], np.float32)).to(DEV)
            idx = {m: i for i, m in enumerate(site_mut)}
            row = np.array([idx.get(m, -1) for m in mutant])
            keep = np.where(row >= 0)[0]
            row = row[keep]
            sraw = torch.load(ks.SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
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
            side = sraw["side"].float().to(DEV)[torch.as_tensor(srow)]
            for scheme in ks.SCHEMES:
                fold = np.asarray(pn[scheme], np.int64)[keep][ok]
                for f in range(5):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 10 or len(te) < 3:
                        continue
                    yy = y_all[tr]
                    yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV)
                    itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                    xm, xmv = ks.standardise(site[itr], site[ite])
                    xs, xsv = ks.standardise(side[itr], side[ite])
                    xp, xpv = ks.standardise(pooled[itr], pooled[ite])
                    for ls in LS_MAIN:
                        # both variants are built every time: the pooled block is an extra candidate, not a
                        # replacement, so a single pass answers "does it join" and "what length scale" together
                        pair = [(False,)] + ([(True,)] if ADD_POOLED else [])
                        for (use_pooled,) in pair:
                            base = gauss(xm, xm, ls) + gauss(xs, xs, 1.0)
                            base_te = gauss(xmv, xm, ls) + gauss(xsv, xs, 1.0)
                            tag = f"ls{ls:g}"
                            n_terms = 2.0
                            if use_pooled:
                                base = base + gauss(xp, xp, 1.0)
                                base_te = base_te + gauss(xpv, xp, 1.0)
                                tag += "+pooled"
                                n_terms = 3.0
                            gram, gram_te = base / n_terms, base_te / n_terms
                            mtr, mte = ks.mean_parts(yz, llr[itr], llr[ite], "llr")
                            resid = (yz - mtr)[:, None].double()
                            gd = gram.double()
                            for lam in RIDGES:
                                reg = gd.clone()
                                reg.diagonal().add_(lam)
                                try:
                                    fac = torch.linalg.cholesky(reg)
                                except Exception:
                                    continue
                                alpha = torch.cholesky_solve(resid, fac).ravel()
                                pred = (gram_te.double() @ alpha + mte.double()).cpu().numpy()
                                tgt = y_all[te]
                                if len(np.unique(tgt)) < 3 or len(np.unique(pred)) < 3:
                                    continue
                                r = spearmanr(pred, tgt).correlation
                                if np.isfinite(r):
                                    rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                                 "cfg": tag, "ridge": lam, "r": r})
        except Exception as e:
            skipped.append((assay, f"{type(e).__name__} {str(e)[:60]}"))
        if (k + 1) % 20 == 0:
            print(f"  {k+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    out = os.environ.get("AAKG_OUT", "/tmp")
    os.makedirs(out, exist_ok=True)
    df.to_csv(f"{out}/ls_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0} | skipped {len(skipped)}", flush=True)
    if skipped and OFFSET == 0:
        for s in skipped[:5]:
            print("  skipped", s, flush=True)
    for (cfg, lam), g in df.groupby(["cfg", "ridge"]):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        if per.empty:
            continue
        score = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:14s} lam {lam:<6g} {score:.6f} ({per.shape[0]})", flush=True)
    print("LSDONE", flush=True)


if __name__ == "__main__":
    main()
