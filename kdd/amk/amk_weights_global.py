"""One weight vector for the whole panel, selected on inner splits -- which is what Kermut actually does.

Learning the weights per assay-fold was unstable: three shards improved by 0.002 to 0.009 and one fell by 0.024, for a net
loss. Kermut does not learn a weight per assay; it learns one mixture weight for the model. This does the same: every fold
scores every candidate weight vector on its inner split, the average inner score per vector is accumulated across the whole
panel, and the single best vector is then applied everywhere.

Two passes over the same folds, so nothing from a test fold enters the choice.

Usage: python3 amk_weights_global.py <n_assays> [offset] [ridge]
"""
import itertools
import json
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
GRID = [w for w in itertools.product([0.0, 0.2, 0.4, 0.6, 0.8, 1.0], repeat=3) if abs(sum(w) - 1.0) < 1e-9]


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


def comb(gtr, gte, w, yz, lam):
    g = None
    for wi, gm in zip(w, gtr):
        if wi <= 0:
            continue
        g = wi * gm if g is None else g + wi * gm
    gq = None
    for wi, gm in zip(w, gte):
        if wi <= 0:
            continue
        gq = wi * gm if gq is None else gq + wi * gm
    if g is None:
        return None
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
    print(f"this shard {len(assays)} | ridge {LAM} | {len(GRID)} candidates", flush=True)
    inner_scores, outer = {}, []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        site_mut = [str(m) for m in fp["mutants"]]
        pos_site = np.asarray(fp["positions"], np.int64)
        e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
        e_mut = np.asarray(e["mutant"]).astype(str)
        y650 = np.asarray(e["DMS_score"], np.float64)
        idx = {m: i for i, m in enumerate(site_mut)}
        keep = np.array([i for i, m in enumerate(e_mut) if m in idx])
        if len(keep) < 10:
            continue
        mutant, y_all = e_mut[keep], y650[keep]
        row = np.array([idx[m] for m in mutant])
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        mutant, y_all = mutant[ok], y_all[ok]
        row = row[ok]
        main_b = main_all[torch.as_tensor(row)]
        side_b = sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])]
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
                pos_tr = pos_site[row][tr]
                uniq = np.unique(pos_tr)
                rng = np.random.default_rng(7 + f)
                perm = rng.permutation(uniq)
                half = max(1, len(perm) // 2)
                inner = np.isin(pos_tr, perm[:half])
                if inner.sum() < 10 or (~inner).sum() < 10:
                    inner = rng.random(len(tr)) < 0.5
                a_i, b_i = itr[torch.as_tensor(inner)], itr[torch.as_tensor(~inner)]
                blk = {"main": main_b, "side": side_b}
                names_b = ["main", "side"]
                if struct_b is not None:
                    blk["struct"] = struct_b
                    names_b.append("struct")
                if len(names_b) == 3:
                    cands = GRID
                else:
                    cands = [(0.5, 0.5)]
                ia, ib = {}, {}
                for n in names_b:
                    ia[n], ib[n] = std_fit(blk[n][a_i], blk[n][b_i])
                gtr_i = [gram(ia[n]) for n in names_b]
                gte_i = [gram_cross(ib[n], ia[n]) for n in names_b]
                for cand in cands:
                    pr = comb(gtr_i, gte_i, list(cand), yz[torch.as_tensor(inner)], LAM)
                    if pr is None or len(np.unique(pr)) < 3:
                        continue
                    r = spearmanr(pr, y_all[tr][~inner]).correlation
                    if np.isfinite(r):
                        inner_scores.setdefault(tuple(cand), []).append(float(r))
                outer.append({"assay": assay, "scheme": scheme, "fold": f, "tr": tr, "te": te,
                              "yz": yz, "names": names_b,
                              "main": main_b, "side": side_b, "struct": struct_b,
                              "y": y_all})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    best = max(inner_scores, key=lambda c: float(np.mean(inner_scores[c])))
    print(f"inner scores: {[(c, round(float(np.mean(v)),5), len(v)) for c, v in list(inner_scores.items())[:5]]}",
          flush=True)
    print(f"GLOBAL BEST WEIGHTS {best}  inner {float(np.mean(inner_scores[best])):.6f}", flush=True)
    rows = []
    for item in outer:
        nm = item["names"]
        w = list(best[:len(nm)]) if len(nm) == 3 else [0.5, 0.5]
        if len(nm) == 3:
            tot = sum(w)
            w = [x / tot for x in w]
        itr, ite = torch.as_tensor(item["tr"]), torch.as_tensor(item["te"])
        gtr, gte = [], []
        for n in nm:
            xa, xb = std_fit(item[n][itr], item[n][ite])
            gtr.append(gram(xa))
            gte.append(gram_cross(xb, xa))
        for cfg, ww in (("equal", [1.0 / len(nm)] * len(nm)), ("global", w)):
            pred = comb(gtr, gte, ww, item["yz"], LAM)
            if pred is None or len(np.unique(pred)) < 3:
                continue
            tgt = item["y"][item["te"]]
            if len(np.unique(tgt)) < 3:
                continue
            r = spearmanr(pred, tgt).correlation
            if np.isfinite(r):
                rows.append({"assay": item["assay"], "scheme": item["scheme"], "fold": item["fold"],
                             "cfg": cfg, "r": float(r)})
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"weightsg_{OFFSET}.csv", index=False)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:7s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("GLOBAL_WEIGHTS_DONE", flush=True)


if __name__ == "__main__":
    main()
