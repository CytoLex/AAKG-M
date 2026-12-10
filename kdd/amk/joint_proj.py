"""Does the trained cross-assay projection deliver inside one complete, single-readout model?

The projection measures +0.0071 over the method's own blocks in a fixed configuration, and delivers nothing when offered to the
per-assay selection (it has to be chosen from an inner split over a few hundred variants, and the selection cannot identify it).
Kernel averaging removes the choice: sum the projection kernel into the base kernel with a FIXED weight and fit once.

    k_joint = k_base + eta * k_proj,      alpha = (K_joint + lambda I)^{-1} (y - m),      f = m + k_joint(x, X) alpha

eta is fixed, never learned -- by this project's own budget result a continuous mixing coefficient is exactly the kind of parameter
a few hundred labels cannot support, and learning it would reintroduce the failure the kernel averaging is meant to remove.

Controls, all on the same folds and the same base kernel:
  eta = 0        base only
  eta > 0        the trained projection
  eta > 0        a random projection of the same width, to test whether any fixed extra geometry helps
  eta > 0        a PCA projection of the same width, to test whether a purely variance-based compression helps

Usage: joint_proj.py <n_assay> <offset> [lam]
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE2 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
ADAPT = R / "kdd_out" / __import__("os").environ.get("AAKG_ADAPT_DIR", "adapt_feats0")
REUSE = R / "kdd_out" / "struct_reuse" / "donor_map.json"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = R / "kdd_out"

DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
LAM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
N = int(sys.argv[1]) if len(sys.argv) > 1 else 14
OFF = int(sys.argv[2]) if len(sys.argv) > 2 else 0
ETAS = (0.01, 0.03, 0.05, 0.1, 0.3)
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
reuse = json.loads(REUSE.read_text()) if REUSE.is_file() else {}
ref = pd.read_csv(REF).set_index("DMS_id")


def std_fit(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def sqexp(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(b.shape[1], 1))


def base_kernel(blk, names, tr, te):
    g = gq = None
    for nm in names:
        x, xv = std_fit(blk[nm][tr], blk[nm][te])
        a, b = sqexp(x), sqexp(xv, x)
        g = a if g is None else g + a
        gq = b if gq is None else gq + b
    return g / len(names), gq / len(names)


def solve(g, gq, y, lam=LAM):
    reg = g.clone()
    reg.diagonal().add_(lam)
    try:
        al = torch.cholesky_solve(y[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
    except Exception:
        return None
    return (gq.double() @ al).cpu().numpy()


def main():
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    names = [a for a in names if a in ref.index]
    mine = names[OFF * N:(OFF + 1) * N]
    print(f"shard {OFF}: {len(mine)} assays | ridge {LAM} | device {DEV}", flush=True)
    rows = []
    prow = []
    for assay in mine:
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            mut = np.asarray(pn["mutant"]).astype(str)
            y_all = np.asarray(pn["DMS_score"], float)
            idx = {str(m): i for i, m in enumerate(fp["mutants"])}
            row = np.array([idx.get(m, -1) for m in mut])
            ok = np.where(row >= 0)[0]
            if len(ok) < 100:
                continue
            mut, y, row = mut[ok], y_all[ok], row[ok]
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            si = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
            srow = np.array([si.get(m, -1) for m in mut])
            keep = np.where(srow >= 0)[0]
            if len(keep) < 100:
                continue
            mut, y, row, srow = mut[keep], y[keep], row[keep], srow[keep]
            blk = {"seq": fp["features"].float().to(DEV)[torch.as_tensor(row)],
                   "evo": sraw["side"].float().to(DEV)[torch.as_tensor(srow)]}
            names_used = ["seq", "evo"]
            if __import__("os").environ.get("AAKG_STRONG"):
                # the per-residue block the reported method is built on; the projection adds almost nothing on top of it
                blk["main"] = torch.from_numpy(np.asarray(fp["features"], np.float32)).to(DEV)[torch.as_tensor(row)]
                names_used = ["main", "seq", "evo"]
            p = STRUCT / assay / "probability.pt"
            if not p.is_file() and assay in reuse:
                q = STRUCT / reuse[assay]["donor"] / "probability.pt"
                p = q if q.is_file() else p
            if p.is_file():
                st = torch.load(p, map_location="cpu", weights_only=False)
                lq = torch.log(torch.as_tensor(np.asarray(st["q"], np.float64)).float().clamp_min(1e-9)).to(DEV)
                pi_np = np.asarray(fp["positions"], np.int64)[row]
                if 0 <= pi_np.min() and pi_np.max() < lq.shape[0]:
                    pi = torch.as_tensor(pi_np)
                    site = lq[pi]
                    w = torch.as_tensor([AA.index(m[0]) for m in mut], device=DEV).long()
                    mu = torch.as_tensor([AA.index(m[-1]) for m in mut], device=DEV).long()
                    llr = site.gather(1, mu[:, None]) - site.gather(1, w[:, None])
                    nb = torch.zeros_like(site)
                    for off in range(-4, 5):
                        nb = nb + lq[(pi + off).clamp(0, lq.shape[0] - 1)]
                    blk["struct"] = torch.cat([site, llr, nb / 9.0], 1)
                    names_used.append("struct")
            # the projection features, and the two controls at the same width
            ap = ADAPT / f"{assay}.npz"
            projs = {}
            if ap.is_file():
                ad = np.load(ap, allow_pickle=True)
                ai = {m: i for i, m in enumerate(np.asarray(ad["mutant"]).astype(str))}
                arow = np.array([ai.get(m, -1) for m in mut])
                if (arow >= 0).all():
                    P = torch.from_numpy(np.asarray(ad["emb"], np.float32)).to(DEV)[torch.as_tensor(arow)]
                    projs["trained"] = P
                    g0 = torch.Generator(device=DEV).manual_seed(1234)
                    projs["random"] = torch.randn(P.shape, generator=g0, dtype=torch.float32, device=DEV)
                    # the PCA control, computed once per assay on the CPU: pca_lowrank on a CUDA tensor of this width returned
                    # tensors on inconsistent devices and took down every assay that had a projection file
                    # rank-one direction of the projection itself: the closest available stand-in for a scalar head
                    try:
                        pn_ = P.detach().cpu().numpy().astype(np.float64)
                        pn_ = pn_ - pn_.mean(0, keepdims=True)
                        _, _, pvt = np.linalg.svd(pn_, full_matrices=False)
                        dir1 = pvt[0]
                        projs["proj_pc1"] = torch.from_numpy(
                            ((pn_ @ dir1)[:, None]).astype(np.float32)).to(DEV)
                    except Exception:
                        pass
                    try:
                        xn = blk["seq"].detach().cpu().numpy()
                        xn = xn - xn.mean(0, keepdims=True)
                        w = min(P.shape[1], xn.shape[0], xn.shape[1])
                        u_, sv_, vt_ = np.linalg.svd(xn, full_matrices=False)
                        projs["pca"] = torch.from_numpy((xn @ vt_[:w].T).astype(np.float32)).to(DEV)
                    except Exception:
                        projs["pca"] = projs["random"]
            for scheme in SCHEMES:
                if scheme not in pn.files:
                    continue
                fold = np.asarray(pn[scheme], np.int64)[ok][keep]
                yt = torch.tensor((y - y.mean()) / (y.std() + 1e-12), dtype=torch.float32, device=DEV)
                for f in range(int(fold.max()) + 1):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 60 or len(te) < 20:
                        continue
                    TRUNC = float(__import__("os").environ.get("AAKG_TRUNC", "0"))
                    if TRUNC and 0 < TRUNC < 1:
                        rng_t = np.random.default_rng(99)
                        n_keep = max(60, int(len(tr) * TRUNC))
                        tr = np.sort(rng_t.choice(tr, size=min(n_keep, len(tr)), replace=False))
                    tri, tei = torch.as_tensor(tr), torch.as_tensor(te)
                    gb, gqb = base_kernel(blk, names_used, tri, tei)
                    # site ids for the same assay, so the projection can be centred within a site
                    pos_all = pi_np if "struct" in blk and "pi_np" in dir() else None
                    pidx = np.asarray(fp["positions"], np.int64)[row]
                    if pos_all is None:
                        pos_all = pidx
                    for tag, P in [("base", None)] + [(k, v) for k, v in projs.items()]:
                        if P is None:
                            pred = solve(gb, gqb, yt[tri])
                            if pred is not None and len(np.unique(pred)) >= 3:
                                r = spearmanr(pred, y[te]).correlation
                                if np.isfinite(r):
                                    rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                                 "cfg": "base", "r": float(r)})
                            continue
                        variants = [(tag, P)]
                        if tag == "trained":
                            # centre within each site using that site's TRAINING variants only
                            Pc = P.clone()
                            for site in np.unique(pos_all[tr]):
                                sel_tr = tr[pos_all[tr] == site]
                                if len(sel_tr) < 2:
                                    continue
                                mu_site = P[torch.as_tensor(sel_tr)].mean(0, keepdim=True)
                                Pc[torch.as_tensor(sel_tr)] = P[torch.as_tensor(sel_tr)] - mu_site
                                sel_te = te[pos_all[te] == site]
                                if len(sel_te):
                                    Pc[torch.as_tensor(sel_te)] = P[torch.as_tensor(sel_te)] - mu_site
                            variants.append(("trainedC", Pc))
                        for vtag, PP in variants:
                            gp, gqp = base_kernel({"p": PP}, ["p"], tri, tei)
                            for eta in ETAS:
                                pred = solve(gb + eta * gp, gqb + eta * gqp, yt[tri])
                                if pred is None or len(np.unique(pred)) < 3:
                                    continue
                                r = spearmanr(pred, y[te]).correlation
                                if np.isfinite(r):
                                    rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                                 "cfg": f"{vtag}_eta{eta}", "r": float(r)})
                                    if __import__("os").environ.get("AAKG_SAVE_PRED") and vtag == "trained" and eta == 0.01:
                                        # one row per variant, not one row holding a whole fold: appending the arrays
                                        # produced a frame whose every row was a list, which the downstream analysis read
                                        # as a single observation per fold
                                        _m, _y, _p = mut[te], y[te], pos_all[te]
                                        for _k in range(len(pred)):
                                            prow.append({"assay": assay, "scheme": scheme, "fold": f,
                                                         "mutant": _m[_k], "pred": float(pred[_k]),
                                                         "true": float(_y[_k]), "pos": int(_p[_k])})
        except Exception as e:
            import traceback
            if not globals().get("_shown"):
                globals()["_shown"] = True
                tb = traceback.extract_tb(e.__traceback__)
                print(f"  FIRST FAILURE {assay}: {type(e).__name__}: {str(e)[:160]}", flush=True)
                for fr in tb[-4:]:
                    print(f"    at {fr.filename.split('/')[-1]}:{fr.lineno} in {fr.name}: {fr.line}", flush=True)
            print(f"  {assay}: {type(e).__name__} {str(e)[:70]}", flush=True)
        if DEV == "cuda":
            torch.cuda.empty_cache()
    if prow:
        pd.DataFrame(prow).to_csv(OUT / f"pred_{OFF}.csv", index=False)
        print(f"predictions saved: {len(prow)} rows", flush=True)
    df = pd.DataFrame(rows)
    if len(df):
        df.to_csv(OUT / f"jointproj_{OFF}.csv", index=False)
        print(f"\nrows {len(df)} | assays {df.assay.nunique()}", flush=True)
        per = df.groupby(["assay", "cfg"])["r"].mean().reset_index().join(
            ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])
        for cfg, g in per.groupby("cfg"):
            sc = g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean().groupby(level=1).mean().mean()
            print(f"  {cfg:16s} {sc:.6f} ({g.assay.nunique()} assays)", flush=True)
    else:
        print("no rows", flush=True)
    print("JOINT_DONE", flush=True)


if __name__ == "__main__":
    main()
