"""Capacity or search: one experiment, two sweeps, at a dose that is valid.

The correct dose-response is monotone from K = 1 to K = 32, but why is unresolved. Two mechanisms predict the same curve and differ
in what they should respond to:

  capacity  the harm is estimation noise on K weights from n labels, so it should **fall as labels rise at fixed K**
  search    the harm is the argmax of a noisy inner-CV criterion over candidates, so it should **rise with the candidate count at
            fixed K and fixed labels**

This runs both sweeps at **K = 8**, which is valid under the dimension split, around a shared operating point so the two can be
compared on the same fits:

  candidates {5, 20, 60} at full labels        -- the search sweep
  labels {full, 3200, 1600, 800} at 20 candidates -- the capacity sweep

If the harm moves on both axes, both mechanisms are present and their relative size is measurable. If it moves on one only, that is
the mechanism.

Usage: python3 law_mechanism.py <offset> <count>
"""
import os
import sys
from pathlib import Path

import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAM = 0.3
K = 8
CANDS = (5, 20, 60)
BASE_NC = 20
LABELS = ("full", 3200, 1600, 800)


def split_dims(block, K):
    d = block.shape[1]
    w = d // K
    assert w > 0, f"K={K} exceeds width {d}"
    groups = [block[:, i * w:(i + 1) * w] for i in range(K)]
    for g in groups:
        assert g.shape[1] > 0 and g.shape[0] > 0, "empty group"
    return groups


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def rho(pred, tgt):
    def rank(v):
        return torch.argsort(torch.argsort(v)).double()
    a, b = rank(pred), rank(tgt)
    a = a - a.mean(); b = b - b.mean()
    return float((a * b).sum() / (a.norm() * b.norm()).clamp_min(1e-12))


def fit(groups, side, y, tr, te, lam, w):
    G = Gq = None
    for i, blk in enumerate(groups):
        xm, xmv = std(blk[tr], blk[te])
        g = gauss(xm, xm, blk.shape[1]) * w[i]
        gq = gauss(xmv, xm, blk.shape[1]) * w[i]
        G = g if G is None else G + g
        Gq = gq if Gq is None else Gq + gq
    xs, xsv = std(side[tr], side[te])
    G = (G + gauss(xs, xs, side.shape[1]) * w[-1]) / (K + 1)
    Gq = (Gq + gauss(xsv, xs, side.shape[1]) * w[-1]) / (K + 1)
    yy = y[tr]
    yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
    reg = G.clone().double(); reg.diagonal().add_(lam)
    try:
        al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    return rho((Gq.double() @ al), y[te].double())


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"mechanism, {len(assays)} assays | K={K} | cands {CANDS} | labels {LABELS}", flush=True)
    rows = []
    for k_asm, assay in enumerate(assays):
        try:
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in fp["mutants"]]
            sm = [str(x) for x in sraw["mutants"]]
            pm = np.asarray(pn["mutant"]).astype(str)
            yv = np.asarray(pn["DMS_score"], np.float64)
            i6 = {x: i for i, x in enumerate(muts)}
            isd = {x: i for i, x in enumerate(sm)}
            keep = [i for i, x in enumerate(pm) if x in i6 and x in isd]
            if len(keep) < 200:
                continue
            F = fp["features"].float()[torch.as_tensor([i6[pm[i]] for i in keep])].to(DEV)
            groups = split_dims(F, K)
            side = sraw["side"].float()[torch.as_tensor([isd[pm[i]] for i in keep])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr_full = np.where(fold != f)[0]
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr_full) < 100 or len(te) < 20:
                        continue
                    rng = np.random.default_rng(0)
                    pool = [list(np.random.default_rng(900 + j).dirichlet(np.ones(K))) + [1.0]
                            for j in range(max(CANDS))]
                    # search sweep and capacity sweep, sharing the (full, 20) operating point
                    # the capacity sweep is only comparable across label counts on assays that support all of them,
                    # since otherwise the largest counts silently select the largest assays
                    cover = int(os.environ.get("AAKG_MIN_TR", "0"))
                    jobs = [("search", nc, "full") for nc in CANDS]
                    if len(tr_full) >= cover:
                        # both arms at every label count: without one, the "capacity" sweep measures the learning curve
                        # rather than the cost of estimating, which is the difference between the two arms
                        for n in LABELS:
                            if n == "full":
                                continue
                            jobs.append(("capacity_k1", 0, n))
                            jobs.append(("capacity_k8", BASE_NC, n))
                    for axis, nc, nlab in jobs:
                        if nlab == "full":
                            tr = torch.as_tensor(tr_full)
                        else:
                            if nlab > len(tr_full):
                                continue
                            tr = torch.as_tensor(rng.choice(tr_full, nlab, replace=False))
                        if axis == "capacity_k1":
                            s_ = fit(groups, side, y, tr, te, LAM, [1.0] * K + [1.0])
                            if s_ is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f, "axis": axis,
                                             "ncand": 0, "n_labels": nlab, "n_used": int(len(tr)), "r": s_})
                            continue
                        best, bwb = -2.0, None
                        for cand in pool[:nc]:
                            acc, m = 0.0, 0
                            for _s in range(2):
                                p_ = rng.permutation(len(tr))
                                a = tr[torch.as_tensor(p_[: len(p_) // 2])]
                                b = tr[torch.as_tensor(p_[len(p_) // 2:])]
                                r_ = fit(groups, side, y, a, b, LAM, cand)
                                if r_ is not None:
                                    acc += r_; m += 1
                            if m and acc / m > best:
                                best, bwb = acc / m, cand
                        if bwb is None:
                            continue
                        s_ = fit(groups, side, y, tr, te, LAM, bwb)
                        if s_ is not None:
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "axis": axis,
                                         "ncand": nc, "n_labels": nlab, "n_used": int(len(tr)), "r": s_})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k_asm + 1) % 5 == 0:
            print(f"  {k_asm+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"mech_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (axis, nc, nl), g in df.groupby(["axis", "ncand", "n_labels"]):
            print(f"  MECH {axis:8s} ncand={nc:<3d} labels={str(nl):5s} {g.r.mean():.6f} (folds {len(g)})", flush=True)
    print("MECH_DONE", flush=True)


if __name__ == "__main__":
    main()
