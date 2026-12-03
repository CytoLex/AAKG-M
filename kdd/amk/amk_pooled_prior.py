"""Use the labels this method currently discards: a supervised prior trained on the other 216 assays.

Every fold so far fits one assay with its own few hundred to few thousand labels. The panel holds 696,311 labelled
variants across 217 assays, so roughly 99.8% of the available supervision is thrown away for any given prediction. Every
attempt to learn a component in this work failed inside a single fold, at that data size, and the failures were explained
as "no room to estimate a geometry on a few hundred variants".

This tests the obvious alternative: estimate on all the other assays, apply to the one being predicted.

Design, with assay-disjoint folds so nothing leaks:

  1  split the 217 assays into four groups
  2  for each held-out group, fit a ridge model on every variant of the other three groups
     features: a fixed random projection of the per-site block (512 dims), the side block, the structural block
     target: the per-assay standardised label, so assays are commensurable
  3  predict the held-out group, giving each of its variants a supervised score from the other 216 assays
  4  use that score two ways inside the per-assay kernel:
       as a block      (a one-dimensional feature, so a 1x1 Gaussian)
       as the mean arm (replacing the LLR-linear mean with a cross-assay supervised one)
       both
  5  the per-assay kernel and ridge solve are unchanged, so the comparison isolates the prior

Usage: python3 amk_pooled_prior.py <n_assays> [offset] [ridge]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE650 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LAM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
PROJ = 512
N_GROUPS = 4
PRIOR_LAM = 10.0


def rp(dim, out, seed=11):
    g = torch.Generator(device="cpu").manual_seed(seed)
    m = torch.randn(dim, out, generator=g)
    return (m / np.sqrt(out)).to(DEV)


def std_fit(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gb(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(b.shape[1], 1))


def structural(q, positions, wts, muts):
    logq = torch.log(q.clamp_min(1e-9))
    pos = torch.as_tensor(positions, dtype=torch.long, device=q.device)
    w = torch.as_tensor([AA.index(a) for a in wts], dtype=torch.long, device=q.device)
    m = torch.as_tensor([AA.index(a) for a in muts], dtype=torch.long, device=q.device)
    site = logq[pos]
    llr = logq[pos].gather(1, m[:, None]) - logq[pos].gather(1, w[:, None])
    nb = torch.zeros_like(site)
    for off in range(-4, 5):
        nb = nb + logq[(pos + off).clamp(0, logq.shape[0] - 1)]
    return torch.cat([site, llr, nb / 9.0], 1)


def load_assay(assay):
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    main = fp["features"].float().to(DEV)
    pos_site = np.asarray(fp["positions"], np.int64)
    site_mut = [str(m) for m in fp["mutants"]]
    e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
    e_mut = np.asarray(e["mutant"]).astype(str)
    y650 = np.asarray(e["DMS_score"], np.float64)
    idx = {m: i for i, m in enumerate(site_mut)}
    keep = np.array([i for i, m in enumerate(e_mut) if m in idx])
    if len(keep) < 10:
        return None
    mutant, y_all = e_mut[keep], y650[keep]
    row = np.array([idx[m] for m in mutant])
    sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
    sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
    srow = np.array([sidx.get(m, -1) for m in mutant])
    ok = np.where(srow >= 0)[0]
    if len(ok) < 10:
        return None
    mutant, y_all, row = mutant[ok], y_all[ok], row[ok]
    srow = srow[ok]
    d = {"assay": assay, "y": y_all, "mutant": mutant,
         "main": main[torch.as_tensor(row)],
         "side": sraw["side"].float().to(DEV)[torch.as_tensor(srow)],
         "struct": None, "pos": pos_site[row]}
    if (STRUCT / assay / "probability.pt").is_file():
        try:
            st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
            q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
            d["struct"] = structural(q, d["pos"], [m[0] for m in mutant], [m[-1] for m in mutant])
        except Exception:
            pass
    return d


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    print(f"loading {len(names)} assays", flush=True)
    data = {}
    for i, a in enumerate(names):
        d = load_assay(a)
        if d is not None:
            data[a] = d
        if (i + 1) % 40 == 0:
            print(f"  loaded {i+1}", flush=True)
    keys = sorted(data)
    print(f"usable {len(keys)}", flush=True)
    # fixed random projection of the main block, applied once
    P = rp(int(data[keys[0]]["main"].shape[1]), PROJ)
    # feature matrix per assay for the pooled prior
    for a in keys:
        d = data[a]
        f = d["main"] @ P
        parts = [f, d["side"]]
        if d["struct"] is not None:
            parts.append(d["struct"])
        else:
            parts.append(torch.zeros(d["side"].shape[0], 41, device=DEV))
        d["feat"] = torch.cat(parts, 1)
        yy = d["y"]
        d["yz"] = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
    # assay-disjoint groups by a fixed hash so the split is deterministic and independent of the shard
    grp = {a: (sum(ord(ch) for ch in a) % N_GROUPS) for a in keys}
    print("group sizes:", {g: sum(1 for a in keys if grp[a] == g) for g in range(N_GROUPS)}, flush=True)
    # one pooled prior per held-out group
    prior = {}
    for g in range(N_GROUPS):
        tr_keys = [a for a in keys if grp[a] != g]
        te_keys = [a for a in keys if grp[a] == g]
        X = torch.cat([data[a]["feat"] for a in tr_keys], 0)
        Y = torch.cat([data[a]["yz"] for a in tr_keys], 0)
        X = X.double()
        reg = X.T @ X + PRIOR_LAM * torch.eye(X.shape[1], device=DEV, dtype=torch.float64)
        coef = torch.linalg.solve(reg, X.T @ Y.double())
        for a in te_keys:
            prior[a] = (data[a]["feat"].double() @ coef).float()
        print(f"  prior group {g}: trained on {len(tr_keys)} assays, applied to {len(te_keys)}", flush=True)
        del X, Y, reg
    rows = []
    assays = keys[OFFSET:OFFSET + N_ASSAY]
    for k, assay in enumerate(assays):
        d = data[assay]
        y_all = d["y"]
        blk = {"main": d["main"], "side": d["side"]}
        if d["struct"] is not None:
            blk["struct"] = d["struct"]
        pr = prior[assay]
        for scheme in SCHEMES:
            base_mut = d["mutant"]
            # fold assignment comes from the pooled npz, so re-derive it on the aligned rows
            e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
            e_mut = np.asarray(e["mutant"]).astype(str)
            foldmap = {m: int(fv) for m, fv in zip(e_mut, np.asarray(e[scheme], np.int64))}
            fold = np.array([foldmap.get(m, -1) for m in base_mut])
            if (fold < 0).any():
                continue
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 20 or len(te) < 3:
                    continue
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                g, gq = None, None
                for v in blk.values():
                    x, xv = std_fit(v[itr], v[ite])
                    a1, b1 = gb(x), gb(xv, x)
                    g, gq = (a1, b1) if g is None else (g + a1, gq + b1)
                g, gq = g / len(blk), gq / len(blk)
                for cfg in ("base", "prior_block", "prior_mean", "prior_both"):
                    gg, ggq = g.clone(), gq.clone()
                    if cfg in ("prior_block", "prior_both"):
                        x, xv = std_fit(pr[itr][:, None], pr[ite][:, None])
                        n = len(blk) + 1
                        gg = (g * len(blk) + gb(x)) / n
                        ggq = (gq * len(blk) + gb(xv, x)) / n
                    reg = gg.clone()
                    reg.diagonal().add_(LAM)
                    resid = yz.clone()
                    if cfg in ("prior_mean", "prior_both"):
                        mtr, mte = pr[itr], pr[ite]
                        mc = mtr - mtr.mean()
                        den = mc.square().sum()
                        ac = (mc * (yz - yz.mean())).sum() / den if float(den) > 0 else torch.zeros((), device=DEV)
                        resid = yz - (yz.mean() + ac * mc)
                        add = yz.mean() + ac * (mte - mtr.mean())
                    else:
                        add = torch.zeros(len(te), device=DEV)
                    try:
                        alpha = torch.cholesky_solve(resid[:, None].double(),
                                                    torch.linalg.cholesky(reg.double())).ravel()
                    except Exception:
                        continue
                    pred = (ggq.double() @ alpha + add.double()).cpu().numpy()
                    tgt = y_all[te]
                    if len(np.unique(pred)) < 3 or len(np.unique(tgt)) < 3:
                        continue
                    r = spearmanr(pred, tgt).correlation
                    if np.isfinite(r):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": cfg, "r": float(r)})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"prior_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:12s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("PRIOR_DONE", flush=True)


if __name__ == "__main__":
    main()
