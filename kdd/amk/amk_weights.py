"""Learn the block weights instead of averaging the blocks equally.

The method currently averages its blocks with weight 1/n. That is arbitrary, and it is the one thing Kermut does that this
does not: Kermut learns its mixture weight pi by marginal likelihood. The deficit against Kermut is concentrated in the
Activity category and in the contiguous split, which is what a badly weighted mixture would produce.

So: choose the weights by inner cross-validation inside each training fold, exactly as AMK already chooses its ridge
strength. Nothing is learned from the test fold; the weights are selected on held-out slices of the training fold and then
applied to a refit on all of it.

Configurations:
  equal      the current method, weights fixed at 1/3
  learned    3-block weights on a simplex grid, selected by inner CV
  learned4   adds the second per-site block as a fourth candidate

Usage: python3 amk_weights.py <n_assays> [offset] [ridge]
"""
import itertools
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
INNER = 3

# simplex grid with step 0.2 over three blocks
GRID3 = [w for w in itertools.product([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], repeat=3)
         if abs(sum(w) - 1.0) < 1e-9]


def std_fit(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gram(a):
    d = (a.square().sum(1)[:, None] + a.square().sum(1)[None, :] - 2 * a @ a.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def gram_cross(a, b):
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


def predict(grams_tr, grams_te, weights, yz, lam):
    g = None
    for w, gm in zip(weights, grams_tr):
        if w <= 0:
            continue
        g = w * gm if g is None else g + w * gm
    gq = None
    for w, gm in zip(weights, grams_te):
        if w <= 0:
            continue
        gq = w * gm if gq is None else gq + w * gm
    reg = g.clone()
    reg.diagonal().add_(lam)
    try:
        alpha = torch.cholesky_solve(yz[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
    except Exception:
        return None
    return (gq.double() @ alpha).cpu().numpy()


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"panel {len(ref)} | usable {len(names)} | this shard {len(assays)} | ridge {LAM} | "
          f"grid {len(GRID3)} | inner {INNER}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        site_mut = [str(m) for m in fp["mutants"]]
        pos_site = np.asarray(fp["positions"], np.int64)
        e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
        e_mut = np.asarray(e["mutant"]).astype(str)
        site650 = torch.from_numpy(np.asarray(e["emb"], np.float32)).to(DEV)
        y650 = np.asarray(e["DMS_score"], np.float64)
        idx = {m: i for i, m in enumerate(site_mut)}
        keep = np.array([i for i, m in enumerate(e_mut) if m in idx])
        if len(keep) < 10:
            continue
        mutant = e_mut[keep]
        y_all = y650[keep]
        row = np.array([idx[m] for m in mutant])
        k6 = torch.as_tensor(keep)
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        mutant, y_all = mutant[ok], y_all[ok]
        row, k6 = row[ok], k6[ok]
        main_b = main_all[torch.as_tensor(row)]
        side_b = sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])]
        site_b = site650[k6]
        struct_b = None
        if (STRUCT / assay / "probability.pt").is_file():
            try:
                st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                struct_b = structural(q, pos_site[row], [m[0] for m in mutant], [m[-1] for m in mutant])
            except Exception:
                struct_b = None
        for scheme in SCHEMES:
            fold = np.asarray(e[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 20 or len(te) < 3:
                    continue
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                # inner split of the training fold, by position so the weights cannot exploit local proximity
                pos_tr = pos_site[row][tr]
                uniq = np.unique(pos_tr)
                rng = np.random.default_rng(7 + f)
                perm = rng.permutation(uniq)
                half = max(1, len(perm) // 2)
                inner = np.isin(pos_tr, perm[:half])
                if inner.sum() < 10 or (~inner).sum() < 10:
                    inner = rng.random(len(tr)) < 0.5
                a_i, b_i = itr[torch.as_tensor(inner)], itr[torch.as_tensor(~inner)]
                blk_names = ["main", "side", "struct"] if struct_b is not None else ["main", "side"]
                blk_vals = {"main": main_b, "side": side_b, "struct": struct_b, "site": site_b}
                for cfg in ("equal", "learned"):
                    names_cfg = blk_names
                    if cfg == "equal":
                        w = [1.0 / len(names_cfg)] * len(names_cfg)
                        gtr = []
                        gte = []
                        for n in names_cfg:
                            xa, xb = std_fit(blk_vals[n][a_i], blk_vals[n][b_i])
                            gtr.append(gram(xa))
                            gte.append(gram_cross(xb, xa))
                        best_w = w
                    else:
                        if len(names_cfg) == 3:
                            cands = GRID3
                        else:
                            cands = [(0.5, 0.5)]
                        acc = {}
                        for n in names_cfg:
                            xa, xb = std_fit(blk_vals[n][a_i], blk_vals[n][b_i])
                            acc[n] = (gram(xa), gram_cross(xb, xa))
                        best, best_w = -2.0, [1.0 / len(names_cfg)] * len(names_cfg)
                        for cand in cands:
                            pr = predict([acc[n][0] for n in names_cfg], [acc[n][1] for n in names_cfg],
                                         list(cand), yz[torch.as_tensor(inner)], LAM)
                            if pr is None or len(np.unique(pr)) < 3:
                                continue
                            r = spearmanr(pr, y_all[tr][~inner]).correlation
                            if np.isfinite(r) and r > best:
                                best, best_w = float(r), list(cand)
                    gtr, gte = [], []
                    for n in names_cfg:
                        xa, xb = std_fit(blk_vals[n][itr], blk_vals[n][ite])
                        gtr.append(gram(xa))
                        gte.append(gram_cross(xb, xa))
                    pred = predict(gtr, gte, best_w, yz, LAM)
                    if pred is None or len(np.unique(pred)) < 3:
                        continue
                    tgt = y_all[te]
                    if len(np.unique(tgt)) < 3:
                        continue
                    r = spearmanr(pred, tgt).correlation
                    if np.isfinite(r):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": cfg, "r": r,
                                     "w_struct": best_w[2] if len(best_w) > 2 else np.nan})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"weights_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:9s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    if "w_struct" in df and df["w_struct"].notna().any():
        print(f"  mean struct weight {df['w_struct'].mean():.3f} | median {df['w_struct'].median():.3f}", flush=True)
    print("WEIGHTS_DONE", flush=True)


if __name__ == "__main__":
    main()
