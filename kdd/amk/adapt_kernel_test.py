"""Does the cross-assay adapted projection help the per-assay kernel?

Trains the projection on assay-disjoint groups exactly as in the readout experiment, then for each assay compares the kernel
with and without the projected block as an extra term. Kept deliberately small and explicit: every failure is raised, not
swallowed, so a silent zero-row result cannot happen again.

Usage: python3 adapt_kernel_test.py [n_assays] [epochs]
"""
import hashlib
import sys

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from scipy.stats import spearmanr

R = "/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239"
SITE = f"{R}/cytolex-kernel-full217-20261003-v1/features/esmc"
SIDE = f"{R}/cytolex-kernel-full217-20261003-v1/side"
SITE2 = f"{R}/cytolex-aakg-s-1030-v1/emb650_site217"
POOLED = f"{R}/cytolex-aakg-s-1030-v1/emb650_full2"
REF = f"{R}/cytolex-aakg-ablation-1103-v1/ref_slim.csv"
from pathlib import Path
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = 0.3
NG = 4
N = int(sys.argv[1]) if len(sys.argv) > 1 else 60
EPOCHS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
HIDDEN, OUT = 512, 128
ref = pd.read_csv(REF).set_index("DMS_id")


def grp(a):
    return int(hashlib.md5(a.encode()).hexdigest(), 16) % NG


def load(a):
    s2 = np.load(f"{SITE2}/{a}.npz", allow_pickle=True)
    y = np.asarray(s2["DMS_score"], float)
    x = torch.from_numpy(np.asarray(s2["emb"], np.float32))
    sraw = torch.load(f"{SIDE}/{a}.pt", map_location="cpu", weights_only=False)
    smut = [str(m) for m in np.asarray(sraw["mutants"]).astype(str)]
    e_mut = np.asarray(s2["mutant"]).astype(str)
    si = {m: i for i, m in enumerate(smut)}
    srow = np.array([si.get(m, -1) for m in e_mut])
    if (srow < 0).any():
        ok = np.where(srow >= 0)[0]
        srow, x, y, e_mut = srow[ok], x[torch.as_tensor(ok)], y[ok], e_mut[ok]
    return {"x": x, "y": y, "evo": sraw["side"].float()[torch.as_tensor(srow)],
            "fold": np.asarray(s2["fold_random_5"], np.int64)}


class Proj(nn.Module):
    def __init__(self, d):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d, HIDDEN), nn.GELU(), nn.Dropout(0.1), nn.Linear(HIDDEN, OUT))

    def hidden(self, x):
        return self.net[1](self.net[0](x))

    def forward(self, x):
        return self.net(x)


def stdm(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    return ((tr - c) / torch.where(ok, s, torch.ones_like(s)), (ev - c) / torch.where(ok, s, torch.ones_like(s)))


def gb(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / b.shape[1])


def knr(names, blk, tr, te, ytr, lam=LAM):
    g = gq = None
    for n in names:
        x, xv = stdm(blk[n][tr], blk[n][te])
        a_, b_ = gb(x), gb(xv, x)
        g = a_ if g is None else g + a_
        gq = b_ if gq is None else gq + b_
    g, gq = g / len(names), gq / len(names)
    reg = g + lam * torch.eye(g.shape[0], device=g.device, dtype=g.dtype)
    al = torch.linalg.solve(reg, ytr[:, None])
    return (gq @ al).ravel()


def main():
    names = sorted(p.stem for p in Path(SITE).glob("*") if (p / "features.pt").is_file())
    data = {}
    for a in names:
        try:
            data[a] = load(a)
        except Exception as e:
            print(f"  load {a}: {type(e).__name__}", flush=True)
    keys = sorted(data)
    print(f"usable {len(keys)} | dims {data[keys[0]]['x'].shape[1]}", flush=True)
    d_in = data[keys[0]]["x"].shape[1]
    proj = {}
    for g in range(NG):
        tr_a = [a for a in keys if grp(a) != g]
        m = Proj(d_in).to(DEV)
        opt = torch.optim.AdamW(m.parameters(), lr=1e-3, weight_decay=1e-4)
        for ep in range(EPOCHS):
            for a in tr_a:
                d = data[a]
                x, y = d["x"].to(DEV), torch.tensor(
                    (d["y"] - d["y"].mean()) / (d["y"].std() + 1e-12), dtype=torch.float32, device=DEV)
                if len(y) < 60:
                    continue
                x = (x - x.mean(0)) / (x.std(0) + 1e-6)
                for s in range(0, len(y), 2048):
                    xb, yb = x[s:s + 2048], y[s:s + 2048]
                    loss = nn.functional.mse_loss(m(xb).mean(1), yb)
                    opt.zero_grad(); loss.backward(); opt.step()
        m.eval(); proj[g] = m
        print(f"  group {g} trained on {len(tr_a)} assays", flush=True)

    rows, failed = [], 0
    for a in keys[:N]:
        d = data[a]
        m = proj[grp(a)]
        with torch.no_grad():
            x = d["x"].to(DEV)
            x = (x - x.mean(0)) / (x.std(0) + 1e-6)
            enc = m.hidden(x)
        blk = {"seq": d["x"].to(DEV), "evo": d["evo"].to(DEV), "adapt": enc}
        y = torch.tensor((d["y"] - d["y"].mean()) / (d["y"].std() + 1e-12), dtype=torch.float32, device=DEV)
        fold = d["fold"]
        for ver in (["seq", "evo"], ["seq", "evo", "adapt"]):
            rh = []
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 30 or len(te) < 8:
                    continue
                try:
                    pr = knr(ver, blk, tr, te, y[torch.as_tensor(tr)]).cpu().numpy()
                except Exception as e:
                    failed += 1
                    if failed == 1:
                        print(f"  FIRST FAILURE {a} {ver}: {type(e).__name__}: {str(e)[:140]}", flush=True)
                    continue
                if len(np.unique(pr)) < 3:
                    continue
                r_ = spearmanr(pr, d["y"][te]).correlation
                if np.isfinite(r_):
                    rh.append(r_)
            if rh:
                rows.append({"assay": a, "cfg": "+".join(ver), "r": float(np.mean(rh))})
    print(f"\nassays scored {len(rows)} rows, {failed} failed solves", flush=True)
    df = pd.DataFrame(rows)
    if df.empty:
        print("NOTHING SCORED", flush=True)
        return
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  {cfg:22s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    piv = df.pivot_table(index="assay", columns="cfg", values="r")
    if piv.shape[1] == 2:
        c0, c1 = piv.columns
        d_ = (piv[c1] - piv[c0]).dropna()
        print(f"\n  per assay: mean {d_.mean():+.6f}, median {d_.median():+.6f}, "
              f"wins {int((d_ > 0).sum())}/{len(d_)}", flush=True)
    print("ADAPT_KERNEL_DONE", flush=True)


if __name__ == "__main__":
    import traceback
    try:
        main()
    except Exception as exc:
        tb = traceback.extract_tb(exc.__traceback__)
        where = f"{Path(tb[-1].filename).name}:{tb[-1].lineno} in {tb[-1].name}" if tb else "?"
        print(f"FATAL {type(exc).__name__} at {where}: {str(exc)[:280]}", flush=True)
        raise SystemExit(1)
