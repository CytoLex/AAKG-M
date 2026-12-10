"""Train the projection through the predictor it will be used in.

The existing projection is trained to predict a standardised label with a scalar head, the head is then removed, and the *distances* of the
remaining representation are used in a kernel. **Those two objectives are not the same.** For any invertible R, replacing P by RP and the head
by R^-T leaves every scalar prediction identical while changing every pairwise distance, so a projection can fit the label perfectly and hand
the kernel a geometry that is wrong for it.

This trains P directly on what the predictor is scored on. Each episode takes a source assay, splits it **by site** into a support set and a
query set -- so the training task is the deployment task, predicting unseen positions -- solves the joint kernel ridge on the support set with
a differentiable Cholesky, and takes a ranking loss on the query predictions. The gradient reaches P through the projection's kernel term.

  K = ( sum_b k_b + e k_proj(P) ) / (n_b + 1)          e fixed, not learned
  alpha = (K_SS + lam I)^-1 y_S
  loss = ranking( m_Q + K_QS alpha , y_Q )

Usage: python3 query_trained_proj.py <offset> <count> [epochs]
"""
import os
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
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = 0.3
ETA = float(os.environ.get("AAKG_ETA", "0.2"))
DIM = int(os.environ.get("AAKG_DIM", "128"))
HID = 512
PER_EP = int(os.environ.get("AAKG_PER_EP", "3"))


class Proj(nn.Module):
    def __init__(self, d_in, hidden, d_out):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d_in, hidden), nn.GELU(), nn.Linear(hidden, d_out))

    def forward(self, x):
        return self.net(x)


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def std_t(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 1e-8
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def load(a):
    fp = torch.load(SITE / a / "features.pt", map_location="cpu", weights_only=False)
    sraw = torch.load(SIDE / f"{a}.pt", map_location="cpu", weights_only=False)
    s2 = np.load(SITE2 / f"{a}.npz", allow_pickle=True)
    e = np.load(R / "cytolex-aakg-s-1030-v1" / "emb650_full2" / f"{a}.npz", allow_pickle=True)
    mut = np.asarray(e["mutant"]).astype(str)
    y = np.asarray(e["DMS_score"], float)
    i6 = {str(m): i for i, m in enumerate(fp["mutants"])}
    isd = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
    s2i = {m: i for i, m in enumerate(np.asarray(s2["mutant"]).astype(str))}
    keep = np.array([i for i, m in enumerate(mut) if m in i6 and m in isd and m in s2i])
    if len(keep) < 150:
        return None
    m = mut[keep]
    return {"assay": a, "mut": m,
            "main": torch.from_numpy(np.asarray(fp["features"], np.float32))[torch.as_tensor([i6[x] for x in m])],
            "evo": sraw["side"].float()[torch.as_tensor([isd[x] for x in m])],
            "x": torch.from_numpy(np.asarray(s2["emb"], np.float32))[torch.as_tensor([s2i[x] for x in m])],
            "pos": np.asarray(fp["positions"], np.int64)[[i6[x] for x in m]],
            "y": torch.tensor(((y[keep] - y[keep].mean()) / (y[keep].std() + 1e-12)).tolist(), dtype=torch.float32)}


def rho_loss(pred, tgt, m=128):
    n = pred.shape[0]
    if n < 8:
        return pred.sum() * 0.0
    tot, seen = 0.0, 0
    for _ in range(4):
        i = torch.randint(0, n, (m,), device=pred.device)
        j = torch.randint(0, n, (m,), device=pred.device)
        dy = tgt[i] - tgt[j]
        k = dy.abs() > 1e-9
        if bool(k.any()):
            tot = tot + torch.nn.functional.softplus(-(pred[i] - pred[j])[k] * dy[k].sign()).mean()
            seen += 1
    return tot / seen if seen else pred.sum() * 0.0


def episode(d, proj, support_idx, query_idx):
    """One differentiable solve: the exact predictor, on a support set, scored on a query set."""
    blocks = []
    for name, key in (("main", "main"), ("evo", "evo")):
        b = d[key]
        a, av = std_t(b[support_idx], b[query_idx])
        blocks.append((gauss(a, a, b.shape[1]), gauss(av, a, b.shape[1])))
    xa, xav = std_t(d["x"][support_idx], d["x"][query_idx])
    za, zav = proj(xa), proj(xav)
    za_s, zav_s = std_t(za, zav)
    blocks.append((gauss(za_s, za_s, za.shape[1]) * ETA, gauss(zav_s, za_s, za.shape[1]) * ETA))
    G = sum(b[0] for b in blocks) / (len(blocks) - 1 + ETA)
    Gq = sum(b[1] for b in blocks) / (len(blocks) - 1 + ETA)
    ys = d["y"][support_idx].to(DEV)
    yz = (ys - ys.mean()) / (ys.std() + 1e-12)
    reg = G + LAM * torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
    al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    return Gq @ al


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    ref = pd.read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    tr_names = assays[off:off + cnt]
    ev_names = assays[(off + cnt) % max(len(assays) - 40, 1):][:40]
    print(f"query-trained projection: {len(tr_names)} source, {len(ev_names)} eval | eta {ETA} dim {DIM}", flush=True)
    data = [(a, load(a)) for a in tr_names]
    data = [(a, d) for a, d in data if d is not None]
    print(f"  usable source {len(data)}", flush=True)
    proj = Proj(data[0][1]["x"].shape[1], HID, DIM).to(DEV)
    opt = torch.optim.Adam(proj.parameters(), lr=1e-3)
    rng = np.random.default_rng(0)
    for ep in range(epochs):
        tot, n = 0.0, 0
        for _, d in data:
            y = d["y"].to(DEV)
            sites = d["pos"]
            us = np.unique(sites)
            for _ in range(PER_EP):
                perm = rng.permutation(us)
                half = max(2, len(perm) // 2)
                ss, qs = set(perm[:half].tolist()), set(perm[half:].tolist())
                si = torch.as_tensor([i for i, p in enumerate(sites) if p in ss])
                qi = torch.as_tensor([i for i, p in enumerate(sites) if p in qs])
                if len(si) < 60 or len(qi) < 60:
                    continue
                for k_ in ("main", "evo", "x"):
                    d[k_] = d[k_].to(DEV)
                try:
                    pred = episode(d, proj, si, qi)
                except Exception as e:
                    print(f"    solve failed {type(e).__name__}: {str(e)[:60]}", flush=True)
                    continue
                loss = rho_loss(pred, y[qi])
                opt.zero_grad(); loss.backward(); opt.step()
                tot += float(loss); n += 1
        print(f"  epoch {ep+1}/{epochs} loss {tot/max(n,1):.4f} episodes {n}", flush=True)
    torch.save(proj.state_dict(), OUT / f"qproj_{off}.pt")
    print("  saved", flush=True)

    # evaluate: the trained projection in the kernel on held-out assays, against the same kernel without it
    rows = []
    for a in ev_names:
        d = load(a)
        if d is None:
            continue
        for k_ in ("main", "evo", "x"):
            d[k_] = d[k_].to(DEV)
        y = d["y"].to(DEV)
        fold = np.asarray(np.load(R / "cytolex-aakg-s-1030-v1" / "emb650_full2" / f"{a}.npz",
                                  allow_pickle=True)["fold_random_5"], np.int64)
        keep = None
        for f in range(5):
            idx = np.arange(len(y))
            tr = torch.as_tensor(idx[fold[:len(y)] != f])
            te = torch.as_tensor(idx[fold[:len(y)] == f])
            if len(tr) < 60 or len(te) < 20:
                continue
            for tag, use in (("base", False), ("with_proj", True)):
                saves = {k_: d[k_] for k_ in ("main", "evo", "x")}
                if not use:
                    d["x"], d["main"], d["evo"] = saves["x"], saves["main"], saves["evo"]
                blocks = []
                for key in ("main", "evo"):
                    b = d[key]
                    aa_, bb_ = std_t(b[tr], b[te])
                    blocks.append((gauss(aa_, aa_, b.shape[1]), gauss(bb_, aa_, b.shape[1])))
                if use:
                    with torch.no_grad():
                        xa, xav = std_t(d["x"][tr], d["x"][te])
                        za, zav = proj(xa), proj(xav)
                        za_s, zav_s = std_t(za, zav)
                    blocks.append((gauss(za_s, za_s, za.shape[1]) * ETA, gauss(zav_s, za_s, za.shape[1]) * ETA))
                    den = (len(blocks) - 1 + ETA)
                else:
                    den = len(blocks)
                G = sum(b[0] for b in blocks) / den
                Gq = sum(b[1] for b in blocks) / den
                ys = y[tr]
                yz = (ys - ys.mean()) / (ys.std() + 1e-12)
                reg = G + LAM * torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
                al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
                p = (Gq @ al).detach().cpu().numpy()
                t = y[te].detach().cpu().numpy()
                from scipy.stats import spearmanr
                r = spearmanr(p, t).correlation
                if np.isfinite(r):
                    rows.append({"assay": a, "cfg": tag, "r": float(r)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"qproj_eval_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean()
        print(f"  QP {cfg:10s} {per.mean():.6f} ({len(per)} assays)", flush=True)
    print("QPROJ_DONE", flush=True)


if __name__ == "__main__":
    main()
