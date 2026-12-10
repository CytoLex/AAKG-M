"""Is the projection a scalar prior or a rich relation? One kernel, three views of the same trained projection.

The projection's scalar readout is the **mean over its output coordinates**, so the review's decomposition applies exactly:
with z in R^512, s = sum(z)/sqrt(512) and r = z - mean(z) (z centred across its coordinates),

    ||z - z'||^2 = |s - s'|^2 + ||r - r'||^2

so the kernel on the full projection is the **product** of a one-dimensional kernel on the scalar prediction and a kernel on the residual. Testing
them separately answers the question that decides the method's direction:

  scalar    does the gain come from a cross-assay fitness prior and nothing more?     (then the method is far simpler)
  perp      is there a relation beyond that prior?
  full      the deployed view

A one-dimensional kernel also has a different distance scale, so each view gets its own length-scale grid and the same ridge grid; comparing them
at a single inherited scale would decide the answer by arithmetic rather than by data.

Usage: python3 scalar_vs_full.py <offset> <count> [epochs]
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
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE2 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = 0.3
ETA = float(os.environ.get("AAKG_ETA", "0.2"))
DIM, HID = int(os.environ.get("AAKG_DIM", "512")), 1024
SCALES = (0.1, 0.3, 1.0, 3.0)


class Proj(nn.Module):
    def __init__(self, d_in, hidden, d_out):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d_in, hidden), nn.GELU(), nn.Dropout(0.1), nn.Linear(hidden, d_out))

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
    e = np.load(POOLED / f"{a}.npz", allow_pickle=True)
    mut = np.asarray(e["mutant"]).astype(str)
    y = np.asarray(e["DMS_score"], float)
    i6 = {str(m): i for i, m in enumerate(fp["mutants"])}
    isd = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
    s2i = {m: i for i, m in enumerate(np.asarray(s2["mutant"]).astype(str))}
    keep = np.array([i for i, m in enumerate(mut) if m in i6 and m in isd and m in s2i])
    if len(keep) < 150:
        return None
    m = mut[keep]
    return {"assay": a,
            "main": torch.from_numpy(np.asarray(fp["features"], np.float32))[torch.as_tensor([i6[x] for x in m])],
            "evo": sraw["side"].float()[torch.as_tensor([isd[x] for x in m])],
            "x": torch.from_numpy(np.asarray(s2["emb"], np.float32))[torch.as_tensor([s2i[x] for x in m])],
            "y": torch.tensor(((y[keep] - y[keep].mean()) / (y[keep].std() + 1e-12)).tolist(), dtype=torch.float32),
            "fold": np.asarray(e["fold_random_5"], np.int64)[keep]}


def views(z):
    """The three views of one projection, and the identity that ties them: ||z-z'||^2 splits into the scalar part and the residual."""
    s = z.sum(1, keepdim=True) / (z.shape[1] ** 0.5)
    r = z - z.mean(1, keepdim=True)
    return {"scalar": s, "perp": r, "full": z}


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    tr_names = names[off:off + cnt]
    ev_names = names[(off + cnt) % max(len(names) - 40, 1):][:40]
    print(f"scalar vs full: {len(tr_names)} source, {len(ev_names)} eval | eta {ETA} dim {DIM}", flush=True)
    data = [(a, load(a)) for a in tr_names]
    data = [(a, d) for a, d in data if d is not None]
    print(f"  usable source {len(data)}", flush=True)
    proj = Proj(data[0][1]["x"].shape[1], HID, DIM).to(DEV)
    opt = torch.optim.Adam(proj.parameters(), lr=1e-3)
    rng = np.random.default_rng(0)
    for ep in range(epochs):
        tot, n = 0.0, 0
        for _, d in data:
            x, y = d["x"].to(DEV), d["y"].to(DEV)
            z = proj(x)
            s = z.sum(1) / (z.shape[1] ** 0.5)
            o = rng.permutation(len(s))
            half = len(s) // 2
            # both halves must be the same length or the difference below is not elementwise
            i, j = torch.as_tensor(o[:half]), torch.as_tensor(o[half:2 * half])
            dy = y[i] - y[j]
            k = dy.abs() > 1e-9
            if not bool(k.any()):
                continue
            loss = torch.nn.functional.softplus(-(s[i] - s[j])[k] * dy[k].sign()).mean()
            opt.zero_grad(); loss.backward(); opt.step()
            tot += float(loss); n += 1
        print(f"  epoch {ep+1}/{epochs} loss {tot/max(n,1):.4f}", flush=True)

    rows = []
    for a in ev_names:
        d = load(a)
        if d is None:
            continue
        M, E, X = d["main"].to(DEV), d["evo"].to(DEV), d["x"].to(DEV)
        y = d["y"].to(DEV)
        with torch.no_grad():
            z = proj(X)
        vs = views(z)
        fold = d["fold"]
        for f in range(5):
            tr = torch.as_tensor(np.where(fold != f)[0])
            te = torch.as_tensor(np.where(fold == f)[0])
            if len(tr) < 60 or len(te) < 20:
                continue
            base = []
            for b in (M, E):
                aa_, bb_ = std_t(b[tr], b[te])
                base.append((gauss(aa_, aa_, b.shape[1]), gauss(bb_, aa_, b.shape[1])))
            ys = y[tr]
            yz = (ys - ys.mean()) / (ys.std() + 1e-12)
            for tag, blk in [("none", None)] + [(k_, v_) for k_, v_ in vs.items()]:
                rows_for_tag = None
                for sc in (SCALES if blk is not None else (1.0,)):
                    parts = list(base)
                    den = len(base)
                    if blk is not None:
                        aa_, bb_ = std_t(blk[tr], blk[te])
                        parts.append((gauss(aa_, aa_, blk.shape[1] * sc) * ETA,
                                      gauss(bb_, aa_, blk.shape[1] * sc) * ETA))
                        den = len(base) + ETA
                    G = sum(p[0] for p in parts) / den
                    Gq = sum(p[1] for p in parts) / den
                    reg = G + LAM * torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
                    al = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
                    p = (Gq @ al).detach().cpu().numpy()
                    from scipy.stats import spearmanr
                    r = spearmanr(p, y[te].detach().cpu().numpy()).correlation
                    if np.isfinite(r):
                        rows.append({"assay": a, "fold": f, "view": tag, "scale": sc, "r": float(r)})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"svf_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        best = df.groupby(["view", "scale"])["r"].mean().reset_index()
        for _, r in best.sort_values("r", ascending=False).iterrows():
            print(f"  SVF {r['view']:7s} scale {r['scale']:<5g} {r['r']:.6f}", flush=True)
    print("SVF_DONE", flush=True)


if __name__ == "__main__":
    main()
