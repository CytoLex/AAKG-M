"""Bayesian model selection and averaging on the same closed-form fit, instead of inner cross-validation.

Three mechanisms in this method are currently ad hoc in the same way: the ridge strength is a grid point picked on a held-out
half, the block subset is an argmax of the same held-out half, and the top-five configurations are averaged with equal
weights. All three consume training labels to make a decision, which is expensive at a few hundred variants per assay.

The marginal likelihood does the same three jobs using every label and no split:

    log p(y | M, lam) = -0.5 y^T (K + lam I)^{-1} y - 0.5 log|K + lam I| - (n/2) log 2 pi

It is closed form for exactly this model, it penalises complexity through the determinant term, and exponentiated it gives a
posterior probability over the candidate configurations. So:

  evidence_select   argmax over (subset, lam) of the marginal likelihood            -- selection without a split
  evidence_bma      predictions averaged with weights proportional to exp(evidence) -- principled version of top-5 averaging
  evidence_top5     the top five by evidence, averaged equally                      -- isolates weight scheme from criterion

compared against the current inner-CV selection and top-5 average in the same run.

Usage: python3 amk_evidence.py <n_assays> [offset] [ridge]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE650 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 217
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LAM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
_reuse_file = R / "kdd_out" / "struct_reuse" / "donor_map.json"
REUSE = {}
if _reuse_file.is_file():
    import json as _json
    REUSE = _json.loads(_reuse_file.read_text())


def struct_file(assay):
    p = STRUCT / assay / "probability.pt"
    if p.is_file():
        return p
    d = REUSE.get(assay, {}).get("donor")
    if d and (STRUCT / d / "probability.pt").is_file():
        return STRUCT / d / "probability.pt"
    return None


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


def gram_of(subset, blk, tr, te, xyz, pos_idx):
    g = gq = None
    n = 0
    for name in subset:
        if name == "spatial":
            for sg in (5.0, 10.0, 20.0):
                p = xyz[pos_idx]
                d2 = (p.square().sum(1)[:, None] + p.square().sum(1)[None, :] - 2 * p @ p.T).clamp_min(0)
                k = torch.exp(-0.5 * d2 / (sg ** 2))
                g = k[tr][:, tr] if g is None else g + k[tr][:, tr]
                gq = k[te][:, tr] if gq is None else gq + k[te][:, tr]
                n += 1
            continue
        x, xv = std_fit(blk[name][tr], blk[name][te])
        a, b = gb(x), gb(xv, x)
        g = a if g is None else g + a
        gq = b if gq is None else gq + b
        n += 1
    return g / n, gq / n


def solve_evid(g, gq, yz, lam):
    n = g.shape[0]
    reg = g.clone()
    reg.diagonal().add_(lam)
    regd = reg.double()
    try:
        L = torch.linalg.cholesky(regd)
    except Exception:
        return None, None
    alpha = torch.cholesky_solve(yz[:, None].double(), L).ravel()
    # marginal likelihood, dropping constants that do not depend on the configuration
    quad = float((yz.double() * alpha).sum())
    logdet = 2.0 * float(torch.log(torch.diagonal(L)).sum())
    evid = -0.5 * quad - 0.5 * logdet - 0.5 * n * float(np.log(2 * np.pi))
    pred = (gq.double() @ alpha).cpu().numpy()
    return pred, evid


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"this shard {len(assays)} | base ridge {LAM}", flush=True)
    rows = []
    lam_grid = (0.03, 0.1, 0.3, 1.0)
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        pos_site = np.asarray(fp["positions"], np.int64)
        site_mut = [str(m) for m in fp["mutants"]]
        e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
        e_mut = np.asarray(e["mutant"]).astype(str)
        y650 = np.asarray(e["DMS_score"], np.float64)
        site650 = torch.from_numpy(np.asarray(e["emb"], np.float32)).to(DEV)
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
        pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
        p_idx = {m: i for i, m in enumerate(np.asarray(pn["mutant"]).astype(str))}
        pooled_all = torch.from_numpy(np.asarray(pn["mut"], np.float32)).to(DEV)
        prow = np.array([p_idx.get(m, -1) for m in mutant])
        blk = {"main": main_all[torch.as_tensor(row)],
               "side": sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])],
               "site": site650[torch.as_tensor(keep[ok])]}
        if (prow >= 0).all():
            blk["pool"] = pooled_all[torch.as_tensor(prow)]
        xyz = None
        pos_idx = pos_site[row]
        sf = struct_file(assay)
        if sf is not None:
            try:
                st = torch.load(sf, map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                blk["struct"] = structural(q, pos_idx, [m[0] for m in mutant], [m[-1] for m in mutant])
                xy = torch.as_tensor(np.asarray(st["xyz"], np.float64)).float().to(DEV)
                if xy.shape[0] > int(pos_idx.max()):
                    xyz = xy
            except Exception:
                pass
        cands = [("main", "side"), ("main",)]
        if "struct" in blk:
            cands += [("main", "side", "struct"), ("main", "struct")]
        if "pool" in blk:
            cands += [("main", "side", "pool"), ("main", "pool")]
        cands += [("main", "side", "site"), ("main", "site")]
        if "struct" in blk:
            cands += [("main", "side", "struct", "site"), ("main", "struct", "site")]
            if "pool" in blk:
                cands += [("main", "side", "struct", "pool")]
            if xyz is not None:
                cands += [("main", "side", "struct", "site", "spatial")]
        cands = [c for c in cands if all(b in blk or b == "spatial" for b in c)]
        for scheme in SCHEMES:
            fold = np.asarray(e[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 20 or len(te) < 3:
                    continue
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                tgt = y_all[te]
                if len(np.unique(tgt)) < 3:
                    continue
                scored = []
                for sub in cands:
                    g, gq = gram_of(sub, blk, itr, ite, xyz, pos_idx)
                    best = None
                    for lam in lam_grid:
                        pred, evid = solve_evid(g, gq, yz, lam)
                        if pred is None or len(np.unique(pred)) < 3:
                            continue
                        if best is None or (evid is not None and evid > best[0]):
                            best = (evid, lam, pred)
                    if best is not None:
                        scored.append((best[0], sub, best[1], best[2]))
                if not scored:
                    continue
                scored.sort(reverse=True, key=lambda t: t[0])
                def put(cfg, pr):
                    r = spearmanr(pr, tgt).correlation
                    if np.isfinite(r):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": cfg, "r": float(r)})
                put("evidence_select", scored[0][3])
                top5 = scored[:5]
                if len(top5) > 1:
                    put("evidence_top5", np.mean([pd.Series(p).rank().to_numpy() for _, _, _, p in top5], 0))
                    ev = np.array([s[0] for s in scored], dtype=float)
                    w = np.exp(ev - ev.max())
                    w = w / w.sum()
                    put("evidence_bma",
                        np.sum([wi * pd.Series(s[3]).rank().to_numpy() for wi, s in zip(w, scored)], 0))
        if (k + 1) % 20 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"evidence_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:16s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("EVIDENCE_DONE", flush=True)


if __name__ == "__main__":
    main()
