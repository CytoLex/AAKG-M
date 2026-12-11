"""Train the projection through the joint kernel-ridge solve, not through a scalar head.

The projection was trained to predict a scalar, then frozen and used to define a distance. Those are different objectives: for any
invertible R, P' = RP with v' = R^{-T}v gives identical scalar predictions and a different kernel, because the kernel uses P^T P rather
than v^T P. Regularisation shrinks that freedom but does not remove it, so a well-predicting projection need not be a well-placed one.

This trains the geometry directly on what it is used for. For a source assay, split its variants into a support set and a query set with
the SPLIT BY SITE, so training practises predicting new sites rather than new substitutions at known ones:

    alpha = (K_SS + lam I)^{-1} (y_S - m_S)
    yhat_Q = m_Q + K_QS alpha
    minimise a rank loss on yhat_Q

and backpropagate through the Cholesky solve to the projection.

Episode sampling is protein-disjoint at the outer level: a source assay is only ever drawn from a protein group it is not evaluating.

Usage: proj_meta.py [epochs] [out_suffix]
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
SITE2 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = R / "kdd_out"

DEV = "cuda" if torch.cuda.is_available() else "cpu"
NG = 4
EPOCHS = int(sys.argv[1]) if len(sys.argv) > 1 else 3
SUFFIX = sys.argv[2] if len(sys.argv) > 2 else "meta"
OUT_DIM, HIDDEN, LR = 128, 256, 1e-3
LAM = 0.3
N_SUP, N_QRY = 200, 100
ref = pd.read_csv(REF).set_index("DMS_id")


def grp(a):
    up = ref.loc[a, "UniProt_ID"] if a in ref.index else a
    return int(hashlib.md5(str(up).encode()).hexdigest(), 16) % NG


class Proj(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, HIDDEN), nn.GELU(), nn.Linear(HIDDEN, OUT_DIM))

    def forward(self, x):
        return self.net(x)


def load(a):
    s2 = np.load(SITE2 / f"{a}.npz", allow_pickle=True)
    e = np.load(POOLED / f"{a}.npz", allow_pickle=True)
    fp = torch.load(SITE / a / "features.pt", map_location="cpu", weights_only=False)
    mut = np.asarray(s2["mutant"]).astype(str)
    y = np.asarray(s2["DMS_score"], float)
    idx = {str(m): i for i, m in enumerate(fp["mutants"])}
    row = np.array([idx.get(m, -1) for m in mut])
    ok = np.where(row >= 0)[0]
    if len(ok) < N_SUP + N_QRY + 50:
        return None
    pos = np.asarray(fp["positions"], np.int64)[row[ok]]
    nuniq = len(np.unique(pos))
    if nuniq < 6:
        return None
    return {"x": torch.from_numpy(np.asarray(s2["emb"], np.float32))[torch.as_tensor(ok)],
            "y": torch.tensor(y[ok], dtype=torch.float32),
            "pos": pos,
            "mut": mut[ok],
            "seq": fp["features"].float()[torch.as_tensor(row[ok])]}


def rank_loss(pred, target):
    """Spearman-friendly: compare every pair, weighted so the loss is a plain mean over pairs."""
    p = pred[:, None] - pred[None, :]
    t = target[:, None] - target[None, :]
    return (torch.nn.functional.softplus(-p * torch.sign(t)) * (t.abs() > 1e-9)).sum() / ((t.abs() > 1e-9).sum() + 1)


def episode(d, model, opt):
    """Support and query are separated BY SITE, so the model is trained to predict sites it has not seen."""
    sites = np.unique(d["pos"])
    perm = np.random.default_rng().permutation(sites)
    half = max(2, len(sites) // 2)
    sup_sites, qry_sites = set(perm[:half].tolist()), set(perm[half:].tolist())
    si = np.array([i for i, p in enumerate(d["pos"]) if p in sup_sites])
    qi = np.array([i for i, p in enumerate(d["pos"]) if p in qry_sites])
    if len(si) < 40 or len(qi) < 40:
        return None
    si = np.random.default_rng().choice(si, size=min(N_SUP, len(si)), replace=False)
    qi = np.random.default_rng().choice(qi, size=min(N_QRY, len(qi)), replace=False)
    si_t, qi_t = torch.as_tensor(si), torch.as_tensor(qi)
    xs, xq = d["x"][si_t].to(DEV), d["x"][qi_t].to(DEV)
    ys, yq = d["y"][si_t].to(DEV), d["y"][qi_t].to(DEV)
    # the base kernel too, so the projection is trained to correct a kernel and not to stand alone
    bs = d["seq"][si_t].float().to(DEV)
    bq = d["seq"][qi_t].float().to(DEV)
    bmean, bstd = bs.mean(0), bs.std(0).clamp_min(1e-6)
    bs, bq = (bs - bmean) / bstd, (bq - bmean) / bstd
    gb_ss = torch.exp(-0.5 * ((bs.square().sum(1)[:, None] + bs.square().sum(1)[None, :] - 2 * bs @ bs.T).clamp_min(0)) / bs.shape[1])
    gb_qs = torch.exp(-0.5 * ((bq.square().sum(1)[:, None] + bs.square().sum(1)[None, :] - 2 * bq @ bs.T).clamp_min(0)) / bs.shape[1])
    # projection geometry
    zs, zq = model(xs), model(xq)
    gp_ss = torch.exp(-0.5 * ((zs.square().sum(1)[:, None] + zs.square().sum(1)[None, :] - 2 * zs @ zs.T).clamp_min(0)) / OUT_DIM)
    gp_qs = torch.exp(-0.5 * ((zq.square().sum(1)[:, None] + zs.square().sum(1)[None, :] - 2 * zq @ zs.T).clamp_min(0)) / OUT_DIM)
    ETA = 0.1
    g_ss = gb_ss + ETA * gp_ss
    g_qs = gb_qs + ETA * gp_qs
    yz = (ys - ys.mean()) / (ys.std() + 1e-12)
    reg = g_ss + LAM * torch.eye(g_ss.shape[0], device=DEV)
    try:
        L = torch.linalg.cholesky(reg)
    except Exception:
        return None
    alpha = torch.cholesky_solve(yz[:, None], L).ravel()
    pred = g_qs @ alpha
    loss = rank_loss(pred, yq)
    opt.zero_grad(); loss.backward(); opt.step()
    return float(loss)


def main():
    torch.manual_seed(0)
    names = sorted(p.stem for p in SITE2.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    data = {}
    for a in names:
        try:
            d = load(a)
            if d is not None:
                data[a] = d
        except Exception:
            pass
    keys = sorted(data)
    print(f"assays {len(keys)} | groups {[sum(1 for a in keys if grp(a)==g) for g in range(NG)]}", flush=True)
    d_in = int(data[keys[0]]["x"].shape[1])
    for g in range(NG):
        tr = [a for a in keys if grp(a) != g]
        model = Proj(d_in).to(DEV)
        opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
        for ep in range(EPOCHS):
            tot = n = 0
            order = list(np.random.default_rng(ep).permutation(len(tr)))
            for j in order:
                r = episode(data[tr[j]], model, opt)
                if r is None:
                    continue
                tot += r; n += 1
            print(f"  group {g} epoch {ep}: rank loss {tot/max(n,1):.4f} over {n} episodes", flush=True)
        model.eval()
        outp = OUT / f"adapt{SUFFIX}feats0"
        outp.mkdir(parents=True, exist_ok=True)
        with torch.no_grad():
            for a in names:
                if grp(a) != g:
                    continue
                if a in data:
                    x, muts = data[a]["x"].to(DEV), data[a]["mut"]
                else:
                    # too small to train on, but its embeddings are still readable and the projection is trained elsewhere
                    try:
                        s2 = np.load(SITE2 / f"{a}.npz", allow_pickle=True)
                        x = torch.from_numpy(np.asarray(s2["emb"], np.float32)).to(DEV)
                        muts = np.asarray(s2["mutant"]).astype(str)
                    except Exception:
                        continue
                h = model(x).cpu().numpy().astype(np.float32)
                np.savez_compressed(outp / f"{a}.npz", mutant=muts, emb=h)
        print(f"  group {g}: wrote {len(list(outp.glob(chr(42) + chr(46) + chr(110) + chr(112) + chr(122))))} files total so far to {outp}", flush=True)
    print("META_DONE", flush=True)


if __name__ == "__main__":
    main()
