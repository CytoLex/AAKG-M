"""Learn the metric inside the kernel, not a perturbation of the embedding.

The previous adapter perturbed the 10368-dimensional embedding and never left zero. This one puts the learnable object
where the kernel actually reads it:

    d_M(x, y) = (x - y)^T (I + U U^T) (x - y) = ||x - y||^2 + ||U^T x - U^T y||^2
    k(x, y)   = exp(-0.5 d_M(x, y) / dim)

so U is (dim, rank), zero-initialised, and the identity costs O(n^2 rank) rather than ever forming a dim x dim matrix.
At U = 0 the kernel is exactly the baseline's, so the nested comparison is exact.

There is no arbitrary scale factor on U. Its magnitude is what is being learned and it is held in check by an explicit
Frobenius penalty, so the run can be inspected rather than guessed at: the norm is printed every few epochs, and if it
stays near zero the configuration is mis-specified and its score is uninformative.

Usage: python3 amk_metric.py <n_assays> [offset] [epochs] [rank] [lr]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM_RIDGE = 0.1
PENALTY = 1e-3
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 60
RANK = int(sys.argv[4]) if len(sys.argv) > 4 else 16
LR = float(sys.argv[5]) if len(sys.argv) > 5 else 5e-3
CONFIGS = (("random", "huber"), ("pos", "spearman"))


def pair_d2(a, b, u_a=None, u_b=None, dim=None, coeffs=None):
    """Normalised squared distance: ||x-y||^2 / dim  +  sum_k c_k (proj_k(x) - proj_k(y))^2 / n_probes.

    Both terms are brought to the same scale, because the raw ||x-y||^2 is O(dim) after standardisation while a single
    probe's squared difference is O(1). Dividing only one of them by its dimension -- in either direction -- makes the
    other invisible, which is what both earlier attempts did.

    Linear in c, so the identity (c = 0) is not a saddle. Writing the metric as I + U U^T makes the objective quadratic
    in U, whose gradient at U = 0 is exactly zero.
    """
    d = ((a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)) / dim
    if u_a is not None and coeffs is not None:
        ua2 = (u_a.square() * coeffs).sum(1)
        ub2 = (u_b.square() * coeffs).sum(1)
        cross = (u_a * coeffs) @ u_b.T
        extra = (ua2[:, None] + ub2[None, :] - 2 * cross).clamp_min(0)
        d = d + extra / coeffs.numel()
    return d


def kfun(a, b, u_a, u_b, dim, coeffs=None):
    return torch.exp(-0.5 * pair_d2(a, b, u_a, u_b, dim, coeffs))


def krr(xs, us, ss, xq, uq, sq, y, dim, coeffs=None):
    g = (kfun(xs, xs, us, us, dim, coeffs) + kfun(ss, ss, None, None, ss.shape[1])) / 2
    gq = (kfun(xq, xs, uq, us, dim, coeffs) + kfun(sq, ss, None, None, ss.shape[1])) / 2
    reg = g + LAM_RIDGE * torch.eye(g.shape[0], device=g.device, dtype=g.dtype)
    alpha = torch.cholesky_solve(y[:, None], torch.linalg.cholesky(reg))
    return (gq @ alpha).ravel()


def soft_rank(x, tau=0.05):
    return torch.sigmoid((x[:, None] - x[None, :]) / tau).sum(1)


def soft_spearman(p, t):
    rp, rt = soft_rank(p), soft_rank(t)
    rp, rt = rp - rp.mean(), rt - rt.mean()
    den = rp.square().sum().sqrt() * rt.square().sum().sqrt()
    return (rp * rt).sum() / den if float(den) > 0 else torch.zeros((), device=p.device)


def std_fit(x):
    m, s = x.mean(0), x.std(0, unbiased=False)
    return m, torch.where(s > 0, s, torch.ones_like(s))


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    names = [a for a in names if a in {q.stem for q in POOLED.glob("*.npz")}]
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"this shard {len(assays)} of {len(names)} | device {DEV} | rank {RANK} | epochs {EPOCHS} | lr {LR}",
          flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        pos_all = torch.as_tensor(np.asarray(fp["positions"], np.int64)).to(DEV)
        site_mut = [str(m) for m in fp["mutants"]]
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
        y_all = y_all[keep][ok]
        main_all = main_all[torch.as_tensor(row)]
        pos_all = pos_all[torch.as_tensor(row)]
        side_all = sraw["side"].float().to(DEV)[torch.as_tensor(srow)]
        dim = main_all.shape[1]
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
                m_mean, m_std = std_fit(main_all[itr])
                s_mean, s_std = std_fit(side_all[itr])
                mainz = (main_all - m_mean) / m_std
                sidez = (side_all - s_mean) / s_std
                tgt_te = y_all[te]
                g = torch.Generator(device="cpu").manual_seed(7)
                W = torch.randn(mainz.shape[1], RANK, generator=g).to(DEV)
                W = W / W.norm(dim=0, keepdim=True)
                with torch.no_grad():
                    bp = krr(mainz[itr], mainz[itr] @ W, sidez[itr],
                             mainz[ite], mainz[ite] @ W, sidez[ite], yz, dim,
                             torch.zeros(RANK, device=DEV)).cpu().numpy()
                if len(np.unique(bp)) >= 3 and len(np.unique(tgt_te)) >= 3:
                    rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": "baseline",
                                 "r": spearmanr(bp, tgt_te).correlation})
                positions = pos_all[itr].cpu().numpy()
                uniq = np.unique(positions)
                for split, loss_kind in CONFIGS:
                    # a = softplus(b) >= 0, so the distance stays a valid squared Euclidean distance and the Gram
                    # matrix is PSD. Starting b well negative makes the initial a small; the gradient through softplus
                    # is small there but non-zero, unlike the quadratic parameterisation which was exactly flat.
                    B = torch.full((RANK,), -5.0, device=DEV, requires_grad=True)
                    opt = torch.optim.Adam([B], lr=LR)
                    torch.manual_seed(1234 + f)
                    for ep in range(EPOCHS):
                        rng = np.random.default_rng(ep * 31 + f)
                        if split == "pos":
                            perm = rng.permutation(uniq)
                            h = max(1, len(perm) // 2)
                            ss = set(perm[:h].tolist())
                            s_mask = np.array([p in ss for p in positions])
                            q_mask = ~s_mask
                        else:
                            m = rng.permutation(len(positions))
                            h = len(m) // 2
                            s_mask = np.zeros(len(positions), bool)
                            s_mask[m[:h]] = True
                            q_mask = ~s_mask
                        if s_mask.sum() < 20 or q_mask.sum() < 10:
                            break
                        si = torch.as_tensor(np.where(s_mask)[0])
                        qi = torch.as_tensor(np.where(q_mask)[0])
                        xs, us = mainz[itr][si], mainz[itr][si] @ W
                        xq, uq = mainz[itr][qi], mainz[itr][qi] @ W
                        A = torch.nn.functional.softplus(B)
                        pred = krr(xs, us, sidez[itr][si], xq, uq, sidez[itr][qi], yz[si], dim, A)
                        tq = yz[qi]
                        if len(torch.unique(tq)) < 3:
                            continue
                        if loss_kind == "huber":
                            loss = nn.functional.huber_loss(pred, tq, delta=1.0)
                        else:
                            loss = 1.0 - soft_spearman(pred, tq)
                        loss = loss + PENALTY * A.square().sum()
                        opt.zero_grad()
                        loss.backward()
                        opt.step()
                        if ep in (0, 20, 40, EPOCHS - 1):
                            print(f"    {assay[:22]}/{scheme[:9]}/f{f} {split}_{loss_kind} ep{ep:3d} "
                                  f"|a| {float(A.detach().sum()):.4e} loss {float(loss):.4f}", flush=True)
                    with torch.no_grad():
                        xs, us = mainz[itr], mainz[itr] @ W
                        xq, uq = mainz[ite], mainz[ite] @ W
                        pred = krr(xs, us, sidez[itr], xq, uq, sidez[ite], yz, dim,
                                   torch.nn.functional.softplus(B)).cpu().numpy()
                    if len(np.unique(pred)) >= 3 and len(np.unique(tgt_te)) >= 3:
                        r = spearmanr(pred, tgt_te).correlation
                        if np.isfinite(r):
                            rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                         "cfg": f"{split}_{loss_kind}", "r": r,
                                         "a_sum": float(torch.nn.functional.softplus(B).detach().sum())})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"/tmp/metric_{OFFSET}.csv", index=False)
    covered = set(df["assay"].unique())
    missing = [a for a in names if a not in covered]
    print(f"rows {len(df)} | assays covered {len(covered)} of {len(names)} | missing {len(missing)}", flush=True)
    if missing:
        print(f"  missing: {missing[:12]}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:18s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    if "a_sum" in df:
        print("  median sum(a): " + str(float(df["a_sum"].dropna().median())), flush=True)
    print("METRIC_DONE", flush=True)


if __name__ == "__main__":
    main()
