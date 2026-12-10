"""Can an assay's own data decide how much model it supports?

The evidence: every added block helps on three shards and fails on the one whose assays have the least data. So the limit
is not which information exists but how much of it a given assay can absorb. Weight tuning failed to exploit that, both per
fold and globally. Selection is coarser and can switch a block off entirely rather than down-weighting it into noise.

Candidates are nested subsets of the optional blocks, chosen by an inner split of each training fold:

  1  main + side                       (two blocks)
  2  main + side + struct
  3  main + side + site
  4  main + side + struct + site
  5  4 + spatial, where coordinates exist

Weights inside the chosen subset stay equal, because equal weighting beat every learned alternative. The selection is
recorded per assay so we can check the hypothesis directly: do the assays with least data pick the simpler candidates?

Usage: python3 amk_select.py <n_assays> [offset] [ridge]
"""
import os as _os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE650 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
ADAPT_DIR = R / "kdd_out" / ("adapt_feats" + _os.environ.get("AAKG_ADAPT_SEED", "0"))
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
SEED = int(_os.environ.get("AAKG_SEED", "0"))
INNER_REPS = int(_os.environ.get("AAKG_INNER_REPS", "3"))
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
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
    if d:
        q = STRUCT / d / "probability.pt"
        if q.is_file():
            return q
    return None
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LAM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
SPATIAL_SIGMAS = (5.0, 10.0, 20.0)


def topk_recall(pred, truth, fracs=(0.01, 0.05, 0.10)):
    """Fraction of the true top-`frac` that is inside the predicted top-`frac`."""
    out = {}
    n = len(truth)
    truth = np.asarray(truth)
    pred = np.asarray(pred)
    for f in fracs:
        k = max(1, int(round(n * f)))
        if k >= n:
            continue
        true_top = set(np.argsort(-truth)[:k].tolist())
        pred_top = set(np.argsort(-pred)[:k].tolist())
        out[f] = len(true_top & pred_top) / k
    return out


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


def build(subset, blk, tr, te, xyz, pos_idx):
    g = gq = None
    n = 0
    for name in subset:
        if name == "spatial":
            for sg in SPATIAL_SIGMAS:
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


def run(subset, blk, tr, te, yz, xyz, pos_idx):
    g, gq = build(subset, blk, tr, te, xyz, pos_idx)
    reg = g.clone()
    reg.diagonal().add_(LAM)
    try:
        alpha = torch.cholesky_solve(yz[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
    except Exception:
        return None
    return (gq.double() @ alpha).cpu().numpy()


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"this shard {len(assays)} | ridge {LAM} | seed {SEED}", flush=True)
    rows = []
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
        pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
        p_mut = np.asarray(pn["mutant"]).astype(str)
        p_idx = {m: i for i, m in enumerate(p_mut)}
        pooled_all = torch.from_numpy(np.asarray(pn["mut"], np.float32)).to(DEV)
        row = np.array([idx[m] for m in mutant])
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        mutant, y_all = mutant[ok], y_all[ok]
        row = row[ok]
        prow = np.array([p_idx.get(m, -1) for m in mutant])
        ap = ADAPT_DIR / f"{assay}.npz"
        adapt_b = None
        if ap.is_file():
            ad = np.load(ap, allow_pickle=True)
            aidx = {m: i for i, m in enumerate(np.asarray(ad["mutant"]).astype(str))}
            arow = np.array([aidx.get(m, -1) for m in mutant])
            if (arow >= 0).all():
                adapt_b = torch.from_numpy(np.asarray(ad["emb"], np.float32)).to(DEV)[torch.as_tensor(arow)]
        blk = {"main": main_all[torch.as_tensor(row)],
               "side": sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])],
               "site": site650[torch.as_tensor(keep[ok])]}
        if (prow >= 0).all():
            blk["pool"] = pooled_all[torch.as_tensor(prow)]
        if adapt_b is not None:
            blk["adapt"] = adapt_b
        xyz = None
        pos_idx = pos_site[row]
        dist_b = None
        sf = struct_file(assay)
        if sf is not None:
            try:
                st = torch.load(sf, map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                blk["struct"] = structural(q, pos_idx, [m[0] for m in mutant], [m[-1] for m in mutant])
                xy = torch.as_tensor(np.asarray(st["xyz"], np.float64)).float().to(DEV)
                if xy.shape[0] > int(pos_idx.max()):
                    xyz = xy
                    # global structural context: nearest residues in 3D plus the spread of distances to the whole chain
                    dmat = (xy[torch.as_tensor(pos_idx)][:, None, :] - xy[None, :, :]).norm(dim=2)
                    nearest = torch.sort(dmat, 1).values[:, 1:9]
                    dist_b = torch.cat([nearest, dmat.mean(1, keepdim=True), dmat.std(1, keepdim=True)], 1)
                    blk["dist"] = dist_b
            except Exception:
                pass
        # The first run always included main and side. This one lets the selection drop side, which is only nine
        # dimensions and may not be paying for itself, and lets it keep the sequence block without it.
        cands = [("main", "side"), ("main",)]
        if "struct" in blk:
            cands += [("main", "side", "struct"), ("main", "struct"), ("side", "struct")]
        cands += [("main", "side", "site"), ("main", "site")]
        if "pool" in blk:
            cands += [("main", "side", "pool"), ("main", "pool"), ("side", "pool")]
        if "dist" in blk:
            cands += [("main", "side", "dist"), ("main", "dist"),
                      ("main", "side", "struct", "dist")]
        if "adapt" in blk:
            cands += [("main", "side", "adapt"), ("main", "adapt"),
                      ("main", "side", "struct", "adapt"), ("main", "struct", "adapt")]
        if "struct" in blk:
            cands += [("main", "side", "struct", "site"), ("main", "struct", "site")]
            if "pool" in blk:
                cands += [("main", "side", "struct", "pool"), ("main", "struct", "pool"),
                          ("main", "pool", "site")]
            if xyz is not None:
                cands += [("main", "side", "struct", "site", "spatial"), ("main", "struct", "spatial")]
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
                pos_tr = pos_idx[tr]
                uniq = np.unique(pos_tr)
                acc = {}
                for rep in range(INNER_REPS):
                    rng = np.random.default_rng(7 + f + 1000 * SEED + 97 * rep)
                    perm = rng.permutation(uniq)
                    inner = np.isin(pos_tr, perm[:max(1, len(perm) // 2)])
                    if inner.sum() < 10 or (~inner).sum() < 10:
                        inner = rng.random(len(tr)) < 0.5
                    a_i, b_i = itr[torch.as_tensor(inner)], itr[torch.as_tensor(~inner)]
                    for sub in cands:
                        pr = run(sub, blk, a_i, b_i, yz[torch.as_tensor(inner)], xyz, pos_idx)
                        if pr is None or len(np.unique(pr)) < 3:
                            continue
                        r = spearmanr(pr, y_all[tr][~inner]).correlation
                        if np.isfinite(r):
                            acc.setdefault(sub, []).append(float(r))
                scored = [(float(np.mean(v)), sub) for sub, v in acc.items() if len(v) == INNER_REPS]
                if not scored:
                    scored = [(float(np.mean(v)), sub) for sub, v in acc.items()]
                scored.sort(reverse=True, key=lambda t: t[0])
                best, best_sub = (scored[0][0], scored[0][1]) if scored else (-2.0, cands[0])
                shortlist = [sub for _, sub in scored[:3]]
                pred = run(best_sub, blk, itr, ite, yz, xyz, pos_idx)
                if pred is None or len(np.unique(pred)) < 3:
                    continue
                tgt = y_all[te]
                if len(np.unique(tgt)) < 3:
                    continue
                r = spearmanr(pred, tgt).correlation
                if np.isfinite(r):
                    rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": "selected",
                                 "nblocks": len(best_sub), "has_site": int("site" in best_sub),
                                 "has_struct": int("struct" in best_sub),
                                 "has_spatial": int("spatial" in best_sub), "has_main": int("main" in best_sub),
                                 "has_side": int("side" in best_sub), "has_pool": int("pool" in best_sub), "has_adapt": int("adapt" in best_sub), "r": float(r),
                                 "n_train": len(tr)})
                per_cand = {}
                for sub in [x for _, x in scored]:
                    pp = run(sub, blk, itr, ite, yz, xyz, pos_idx)
                    if pp is None or len(np.unique(pp)) < 3:
                        continue
                    per_cand[sub] = pd.Series(pp).rank().to_numpy()
                ranked = [per_cand[x] for _, x in scored if x in per_cand]
                if len(ranked) > 1 and len(np.unique(tgt)) >= 3:
                    for tag, k in (("top3_avg", 3), ("top5_avg", 5), ("allcand_avg", len(ranked))):
                        sel = ranked[:k]
                        if len(sel) < 2:
                            continue
                        rr = spearmanr(np.mean(sel, 0), tgt).correlation
                        if np.isfinite(rr):
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": tag,
                                         "r": float(rr)})
                # kernel-averaged then jointly fitted: average the selected kernels into one and fit a SINGLE
                # read-out, which is a different estimator from averaging J separately fitted predictions
                top_subs = [x for _, x in scored if x in per_cand][:5]
                if len(top_subs) >= 2:
                    gs, gqs = [], []
                    for sub in top_subs:
                        g_j, gq_j = build(sub, blk, itr, ite, xyz, pos_idx)
                        gs.append(g_j)
                        gqs.append(gq_j)
                    gbar = torch.stack(gs).mean(0)
                    gqbar = torch.stack(gqs).mean(0)
                    if "adapt" in blk:
                        ga, gqa = build(["adapt"], blk, itr, ite, xyz, pos_idx)
                        ETA = float(_os.environ.get("AAKG_ETA", "0.01"))
                        gbar = gbar + ETA * ga
                        gqbar = gqbar + ETA * gqa
                    reg2 = gbar.clone()
                    reg2.diagonal().add_(LAM)
                    try:
                        al2 = torch.cholesky_solve(yz[:, None].double(),
                                                   torch.linalg.cholesky(reg2.double())).ravel()
                        pred_k = (gqbar.double() @ al2).cpu().numpy()
                        if len(np.unique(pred_k)) >= 3 and len(np.unique(tgt)) >= 3:
                            rr = spearmanr(pred_k, tgt).correlation
                            if np.isfinite(rr):
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": "kavg_joint", "r": float(rr)})
                    except Exception:
                        pass
                for f_, v_ in topk_recall(pred, tgt).items():
                    rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": "topk",
                                 "frac": f_, "tk": v_})
                for fixed_name, fixed in (("all", cands[-1]), ("two", cands[0])):
                    pr = run(fixed, blk, itr, ite, yz, xyz, pos_idx)
                    if pr is None or len(np.unique(pr)) < 3 or len(np.unique(tgt)) < 3:
                        continue
                    rr = spearmanr(pr, tgt).correlation
                    if np.isfinite(rr):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": fixed_name,
                                     "r": float(rr)})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"select_{OFFSET}_s{SEED}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:9s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    sel = df[df.cfg == "selected"]
    if len(sel):
        print(f"  mean blocks {sel['nblocks'].mean():.2f} | main {sel['has_main'].mean():.2f} | "
              f"side {sel['has_side'].mean():.2f} | struct {sel['has_struct'].mean():.2f} | "
              f"site {sel['has_site'].mean():.2f} | pool {sel['has_pool'].mean():.2f} | spatial {sel['has_spatial'].mean():.2f}", flush=True)
        q = sel.dropna(subset=["n_train"]).groupby(pd.qcut(sel["n_train"], 4, duplicates="drop"))["nblocks"].mean()
        print("  blocks chosen by training-set size quartile: " + str({str(i): round(float(v), 2) for i, v in q.items()}),
              flush=True)
    print("SELECT_DONE", flush=True)


if __name__ == "__main__":
    main()
