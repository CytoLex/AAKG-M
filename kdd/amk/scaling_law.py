"""Is "how much model an assay supports" a function of how many labels it has?

The paper's finding is currently qualitative: at a few hundred labels there is signal for a discrete choice and none for an
estimate. That is not enough for a venue that desk-rejects applications of existing tools without methodological innovation.
This turns it into a testable scaling relation.

The mechanism is a bias-variance one. A component that estimates k parameters on n labels can only help if the bias it removes
exceeds the variance it introduces, and for a linear readout that variance scales as k/n. So the largest useful k should grow
with n, and the gain from adding components should grow with n.

Two measurements:

  1  the number of blocks the per-assay selection chooses, as a function of the fold's training-set size
  2  the gain from the full block set over the two-block base, as a function of training-set size, with the training labels
     artificially truncated to 25, 50 and 100 per cent so that n is varied within an assay and not only between assays

Prediction under the law: both increase with n. Prediction under "it is just noise": neither does.
"""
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
DISTILL = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
REUSE = R / "kdd_out" / "struct_reuse" / "donor_map.json"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
LAM = 0.3
FRACS = (0.25, 0.50, 1.00)
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 217  # cap the assay count so the run finishes
CAP = 1200  # cap the variants per assay so every truncation fraction is cheap
reuse = __import__("json").loads(REUSE.read_text()) if REUSE.is_file() else {}
ref = pd.read_csv(REF).set_index("DMS_id")


def std_fit(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gb(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / b.shape[1])


def knr(names, blk, tr, te, y):
    g = gq = None
    for n in names:
        x, xv = std_fit(blk[n][tr], blk[n][te])
        a_, b_ = gb(x), gb(xv, x)
        g = a_ if g is None else g + a_
        gq = b_ if gq is None else gq + b_
    g, gq = g / len(names), gq / len(names)
    reg = g + LAM * torch.eye(g.shape[0], device=g.device, dtype=g.dtype)
    al = torch.linalg.solve(reg, y[:, None])
    return (gq @ al).ravel()


def main():
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    rng = np.random.default_rng(11)
    rows = []
    for k, a in enumerate(names[:NMAX]):
        try:
            fp = torch.load(SITE / a / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{a}.npz", allow_pickle=True)
            mut = np.asarray(pn["mutant"]).astype(str)
            y = np.asarray(pn["DMS_score"], float)
            idx = {str(m): i for i, m in enumerate(fp["mutants"])}
            row = np.array([idx.get(m, -1) for m in mut])
            ok = np.where(row >= 0)[0]
            if len(ok) < 200:
                continue
            mut, y, row = mut[ok], y[ok], row[ok]
            sraw = torch.load(SIDE / f"{a}.pt", map_location="cpu", weights_only=False)
            si = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
            srow = np.array([si.get(m, -1) for m in mut])
            ok2 = np.where(srow >= 0)[0]
            if len(ok2) < 200:
                continue
            mut, y, row, srow = mut[ok2], y[ok2], row[ok2], srow[ok2]
            blk = {"seq": fp["features"].float().to(DEV)[torch.as_tensor(row)],
                   "evo": sraw["side"].float().to(DEV)[torch.as_tensor(srow)]}
            p = STRUCT / a / "probability.pt"
            if not p.is_file() and a in reuse:
                q = STRUCT / reuse[a]["donor"] / "probability.pt"
                p = q if q.is_file() else p
            if p.is_file():
                st = torch.load(p, map_location="cpu", weights_only=False)
                lq = torch.log(torch.as_tensor(np.asarray(st["q"], np.float64)).float().clamp_min(1e-9))
                pi_np = np.asarray(fp["positions"], np.int64)[row]
                if pi_np.max() >= lq.shape[0] or pi_np.min() < 0:
                    p = Path("__missing__")  # positions exceed this asset; fall back to the two-block kernel
                    pi = None
                else:
                    pi = torch.as_tensor(pi_np)
                if pi is None:
                    raise ValueError("structure does not cover the mutated positions")
                site = lq[pi]
                w = torch.as_tensor([AA.index(m[0]) for m in mut], device=DEV).long()
                mu = torch.as_tensor([AA.index(m[-1]) for m in mut], device=DEV).long()
                llr = site.gather(1, mu[:, None]) - site.gather(1, w[:, None])
                nb = torch.zeros_like(site)
                for off in range(-4, 5):
                    nb = nb + lq[(pi + off).clamp(0, lq.shape[0] - 1)]
                blk["struct"] = torch.cat([site, llr, nb / 9.0], 1)
            d2 = np.load(DISTILL / f"{a}.npz", allow_pickle=True)
            di = {m: i for i, m in enumerate(np.asarray(d2["mutant"]).astype(str))}
            drow = np.array([di.get(m, -1) for m in mut])
            if (drow >= 0).all():
                blk["site2"] = torch.from_numpy(np.asarray(d2["emb"], np.float32))[torch.as_tensor(drow)].to(DEV)
            fold = np.asarray(pn["fold_random_5"], np.int64)[ok][ok2]
            if len(y) > CAP:
                sub = np.random.default_rng(4242).choice(len(y), CAP, replace=False)
                sub.sort()
                y, mut, row, srow, fold = y[sub], mut[sub], row[sub], srow[sub], fold[sub]
                for kk in list(blk):
                    blk[kk] = blk[kk][torch.as_tensor(sub)]
                # re-index the folds so every fold is still represented
                uniq = sorted(set(fold.tolist()))
                remap = {u: i for i, u in enumerate(uniq)}
                fold = np.array([remap[f_] for f_ in fold], np.int64)
            yt = torch.tensor((y - y.mean()) / (y.std() + 1e-12), dtype=torch.float32, device=DEV)
            base = ["seq", "evo"]
            full = base + [b for b in ("struct", "site2") if b in blk]
            for frac in FRACS:
                rhos = {tuple(base): [], tuple(full): []}
                for f in range(5):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 100 or len(te) < 30:
                        continue
                    n_use = max(60, int(len(tr) * frac))
                    tr_s = rng.choice(tr, size=min(n_use, len(tr)), replace=False)
                    for ver in (tuple(base), tuple(full)):
                        if any(n not in blk for n in ver):
                            continue
                        pr = knr(list(ver), blk, torch.as_tensor(tr_s), torch.as_tensor(te), yt[torch.as_tensor(tr_s)])
                        r = spearmanr(pr.cpu().numpy(), y[te]).correlation
                        if np.isfinite(r):
                            rhos[ver].append(r)
                if len(rhos[tuple(base)]) and len(rhos[tuple(full)]):
                    b_m, f_m = float(np.mean(rhos[tuple(base)])), float(np.mean(rhos[tuple(full)]))
                    rows.append({"assay": a, "frac": frac, "n_train": int(len(np.where(fold != 0)[0]) * frac),
                                 "base": b_m, "full": f_m, "gain": f_m - b_m, "n_blocks": len(full)})
        except Exception as e:
            print(f"  {a}: {type(e).__name__} {str(e)[:70]}", flush=True)
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(names)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out/scaling.csv", index=False)
    print(f"\nrows {len(df)} | assays {df.assay.nunique()}", flush=True)
    print("\n=== gain from extra blocks, by training-set fraction ===", flush=True)
    for f, g in df.groupby("frac"):
        print(f"  {int(f*100):3d}% of labels: median n_train {int(g.n_train.median()):5d} | "
              f"base {g.base.mean():.4f} | full {g.full.mean():.4f} | gain {g.gain.mean():+.4f} | "
              f"positive {int((g.gain>0).sum())}/{len(g)}", flush=True)
    print("\n=== correlation of gain with n_train ===", flush=True)
    for f, g in df.groupby("frac"):
        r = spearmanr(g.n_train, g.gain).correlation
        print(f"  {int(f*100):3d}%: rho(n_train, gain) = {r:+.3f} over {len(g)} assays", flush=True)
    r_all = spearmanr(df.n_train, df.gain).correlation
    print(f"  pooled across fractions: rho = {r_all:+.3f}", flush=True)
    print("SCALING_DONE", flush=True)


if __name__ == "__main__":
    main()
