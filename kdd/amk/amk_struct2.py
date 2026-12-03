"""Does structural information help inside the kernel? The one axis never tested.

AMK's two blocks are per-site ESM-C embeddings and an LLR + MSA side block. Neither contains any structure: the side
file's own schema says "no geometry/new information". A separate project, cytolex-structure-D-full217, holds per-residue
structural amino-acid distributions q[r] (a 20-vector per residue) obtained from the structure-conditioned model. D uses
them; AMK never has.

This adds them to the same closed-form kernel as a third Gaussian block and asks whether they are worth anything there.
The earlier AMK+D result (+0.0025) is not the same test: that mixed two independently fitted predictors through a gate,
whereas here the structural similarity enters the one fit alongside everything else.

Configurations, all at the ridge strength the sweep preferred and with the LLR mean arm and no identity terms:
  base           per-site + side                                    (the 0.6540 configuration)
  struct         per-site + side + structural block
  struct_nbhd    per-site + side + structural block + 3D neighbourhood means
  struct_only    structural block + side                            (diagnostic: is structure enough on its own)

Usage: python3 amk_struct.py <n_assays> [offset]
"""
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
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
import os
LAM = float(os.environ.get("KRR_LAM", "0.1"))
AA = "ACDEFGHIKLMNPQRSTVWY"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
CONFIGS = ("base", "struct", "struct_nbhd", "struct_only")


def standardise(train, evaluate):
    c = train.mean(0)
    s = train.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (train - c) / sd, torch.zeros_like(train)),
            torch.where(ok, (evaluate - c) / sd, torch.zeros_like(evaluate)))


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def structural_features(q, positions, wts, muts):
    """Per-variant structural description: log q at the site, the substitution LLR, and a local mean."""
    logq = torch.log(q.clamp_min(1e-9))
    pos = torch.as_tensor(positions, dtype=torch.long, device=q.device)
    w = torch.as_tensor([AA.index(a) for a in wts], dtype=torch.long, device=q.device)
    m = torch.as_tensor([AA.index(a) for a in muts], dtype=torch.long, device=q.device)
    site = logq[pos]                                    # (n, 20)
    llr = logq[pos].gather(1, m[:, None]) - logq[pos].gather(1, w[:, None])
    # local mean over +-4 residues, as a summary of the structural environment around the site
    n_res = logq.shape[0]
    nbhd = torch.zeros_like(site)
    for off in range(-4, 5):
        idx = (pos + off).clamp(0, n_res - 1)
        nbhd = nbhd + logq[idx]
    nbhd = nbhd / 9.0
    return site, llr, nbhd


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    names = [a for a in names if a in {p.stem for p in POOLED.glob("*.npz")}]
    has_struct = lambda a: (STRUCT / a / "probability.pt").is_file()
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"panel {len(ref)} | with features {len(names)} | this shard {len(assays)} | device {DEV}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        llr_all = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)
        site_mut = [str(m) for m in fp["mutants"]]
        pos_site = np.asarray(fp["positions"], np.int64)
        pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
        mutant = np.asarray(pn["mutant"]).astype(str)
        y_all = np.asarray(pn["DMS_score"], np.float64)
        idx = {m: i for i, m in enumerate(site_mut)}
        row = np.array([idx.get(m, -1) for m in mutant])
        keep = np.where(row >= 0)[0]
        row = row[keep]
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant[keep]])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        row, srow = row[ok], srow[ok]
        mutant, y_all = mutant[keep][ok], y_all[keep][ok]
        sfeat = sllr = snbhd = None
        if has_struct(assay):
            try:
                st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                sfeat, sllr, snbhd = structural_features(q, pos_site[row], [m[0] for m in mutant],
                                                         [m[-1] for m in mutant])
            except Exception as e:
                print(f"  {assay}: structural features failed {type(e).__name__}", flush=True)
        main_all = main_all[torch.as_tensor(row)]
        llr_all = llr_all[torch.as_tensor(row)]
        side_all = sraw["side"].float().to(DEV)[torch.as_tensor(srow)]
        usable = [c for c in CONFIGS if sfeat is not None or c == "base"]
        for scheme in SCHEMES:
            fold = np.asarray(pn[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 10 or len(te) < 3:
                    continue
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                for cfg in usable:
                    blocks = {"side": side_all}
                    if cfg != "struct_only":
                        blocks["main"] = main_all
                    if cfg in ("struct", "struct_only"):
                        blocks["struct"] = torch.cat([sfeat, sllr], 1)
                    if cfg == "struct_nbhd":
                        blocks["struct"] = torch.cat([sfeat, sllr, snbhd], 1)
                    g, gq = None, None
                    for name_b, val in blocks.items():
                        x, xv = standardise(val[itr], val[ite])
                        a, b = gauss(x, x), gauss(xv, x)
                        g, gq = (a, b) if g is None else (g + a, gq + b)
                    g, gq = g / len(blocks), gq / len(blocks)
                    # LLR mean arm
                    ltr, lte = llr_all[itr], llr_all[ite]
                    mtr = ltr - ltr.mean()
                    mte = lte - ltr.mean()
                    den = mtr.square().sum()
                    a_coef = (mtr * (yz - yz.mean())).sum() / den if float(den) > 0 else torch.zeros((), device=DEV)
                    ytr = yz.mean() + a_coef * mtr
                    yte = yz.mean() + a_coef * mte
                    reg = g.clone()
                    reg.diagonal().add_(LAM)
                    try:
                        alpha = torch.cholesky_solve((yz - ytr)[:, None].double(),
                                                    torch.linalg.cholesky(reg.double())).ravel()
                    except Exception:
                        continue
                    pred = (gq.double() @ alpha + yte.double()).cpu().numpy()
                    tgt = y_all[te]
                    if len(np.unique(pred)) < 3 or len(np.unique(tgt)) < 3:
                        continue
                    r = spearmanr(pred, tgt).correlation
                    if np.isfinite(r):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": cfg, "r": r})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    OUT = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / f"struct_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()} of {len(names)}", flush=True)
    print(f"  with structure: {sum(1 for a in assays if has_struct(a))}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:14s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("STRUCT_DONE", flush=True)


if __name__ == "__main__":
    main()
