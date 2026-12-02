"""Adapter ablation: which of the two suspected defects causes the failure?

The first adapter lost 0.0026 against a zero-initialised baseline it starts exactly at. Two explanations are separable:

  1. the inner objective (Huber on inner query) is not the reported metric (Spearman on the outer fold)
  2. the inner task isolates positions, so it asks for a transform that works when half the sites are missing

This runs the 2x2 and reports all four, plus the nested baseline each is a difference from.

Usage: python3 amk_adapter2.py <n_assays> [offset] [epochs] [rank]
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
LAM, SCALE, LR = 0.1, 0.05, 1e-3

N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 30
RANK = int(sys.argv[4]) if len(sys.argv) > 4 else 16
CONFIGS = (("pos", "huber"), ("pos", "spearman"), ("random", "huber"), ("random", "spearman"))


class Adapter(nn.Module):
    def __init__(self, ctx_dim, rank, out_dim, hidden=64):
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(ctx_dim, hidden), nn.GELU(), nn.Linear(hidden, rank))
        self.B = nn.Linear(rank, out_dim, bias=False)
        nn.init.zeros_(self.B.weight)
        self.register_buffer("P", torch.randn(out_dim, out_dim) / np.sqrt(out_dim))

    def forward(self, ctx):
        return (self.B(self.enc(ctx)) @ self.P) * SCALE


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def krr(main_s, side_s, main_q, side_q, y_s):
    gs = (gauss(main_s, main_s) + gauss(side_s, side_s)) / 2
    gq = (gauss(main_q, main_s) + gauss(side_q, side_s)) / 2
    reg = gs + LAM * torch.eye(gs.shape[0], device=gs.device, dtype=gs.dtype)
    alpha = torch.cholesky_solve(y_s[:, None], torch.linalg.cholesky(reg))
    return (gq @ alpha).ravel()


def soft_rank(x, tau=0.05):
    """Differentiable rank: each value counts how many others it exceeds, softly."""
    d = (x[:, None] - x[None, :]) / tau
    return torch.sigmoid(d).sum(1)


def soft_spearman(pred, target):
    rp, rt = soft_rank(pred), soft_rank(target)
    rp = rp - rp.mean()
    rt = rt - rt.mean()
    denom = rp.square().sum().sqrt() * rt.square().sum().sqrt()
    return ((rp * rt).sum() / denom) if float(denom) > 0 else torch.zeros((), device=pred.device)


def std_fit(x):
    m, s = x.mean(0), x.std(0, unbiased=False)
    return m, torch.where(s > 0, s, torch.ones_like(s))


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    names = [a for a in names if a in {q.stem for q in POOLED.glob("*.npz")}]
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"this shard {len(assays)} of {len(names)} | device {DEV} | rank {RANK} | epochs {EPOCHS}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        llr_all = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)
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
        if len(ok) < 40:
            continue
        row, srow = row[ok], srow[ok]
        y_all = y_all[keep][ok]
        main_all = main_all[torch.as_tensor(row)]
        llr_all = llr_all[torch.as_tensor(row)]
        pos_all = pos_all[torch.as_tensor(row)]
        st = torch.as_tensor(srow)
        side_all = sraw["side"].float().to(DEV)[st]
        wt_oh = nn.functional.one_hot(sraw["wt"].to(DEV)[st].long(), 20).float()
        mut_oh = nn.functional.one_hot(sraw["mut"].to(DEV)[st].long(), 20).float()
        ctx = torch.cat([side_all, wt_oh, mut_oh, llr_all[:, None],
                         pos_all.float()[:, None] / 1000.0], 1)
        D = main_all.shape[1]
        for scheme in SCHEMES:
            fold = np.asarray(pn[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 40 or len(te) < 8:
                    continue
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                m_mean, m_std = std_fit(main_all[itr])
                s_mean, s_std = std_fit(side_all[itr])
                mainz = (main_all - m_mean) / m_std
                sidez = (side_all - s_mean) / s_std
                tgt = y_all[te]
                # nested baseline: the same predictor with the transform identically zero
                with torch.no_grad():
                    base_pred = krr(mainz[itr], sidez[itr], mainz[ite], sidez[ite], yz).cpu().numpy()
                if len(np.unique(base_pred)) >= 3 and len(np.unique(tgt)) >= 3:
                    rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": "baseline",
                                 "r": spearmanr(base_pred, tgt).correlation})
                positions = pos_all[itr].cpu().numpy()
                uniq = np.unique(positions)
                for split, loss_kind in CONFIGS:
                    adapter = Adapter(ctx.shape[1], RANK, D).to(DEV)
                    opt = torch.optim.AdamW(adapter.parameters(), lr=LR, weight_decay=1e-4)
                    torch.manual_seed(1234 + f)
                    for ep in range(EPOCHS):
                        rng = np.random.default_rng(ep * 31 + f)
                        if split == "pos":
                            perm = rng.permutation(uniq)
                            half = max(1, len(perm) // 2)
                            s_set = set(perm[:half].tolist())
                            q_set = set(perm[half:].tolist())
                            s_mask = np.array([p in s_set for p in positions])
                            q_mask = np.array([p in q_set for p in positions])
                        else:
                            m = rng.permutation(len(positions))
                            half = len(m) // 2
                            s_mask = np.zeros(len(positions), bool)
                            q_mask = np.zeros(len(positions), bool)
                            s_mask[m[:half]] = True
                            q_mask[m[half:]] = True
                        if s_mask.sum() < 20 or q_mask.sum() < 10:
                            break
                        si = torch.as_tensor(np.where(s_mask)[0])
                        qi = torch.as_tensor(np.where(q_mask)[0])
                        m_s = mainz[itr][si] + adapter(ctx[itr][si])
                        m_q = mainz[itr][qi] + adapter(ctx[itr][qi])
                        pred = krr(m_s, sidez[itr][si], m_q, sidez[itr][qi], yz[si])
                        tq = yz[qi]
                        if len(torch.unique(tq)) < 3:
                            continue
                        if loss_kind == "huber":
                            loss = nn.functional.huber_loss(pred, tq, delta=1.0)
                        else:
                            loss = 1.0 - soft_spearman(pred, tq)
                        opt.zero_grad()
                        loss.backward()
                        opt.step()
                    with torch.no_grad():
                        m_tr = mainz[itr] + adapter(ctx[itr])
                        m_te = mainz[ite] + adapter(ctx[ite])
                        pred = krr(m_tr, sidez[itr], m_te, sidez[ite], yz).cpu().numpy()
                    if len(np.unique(pred)) >= 3 and len(np.unique(tgt)) >= 3:
                        r = spearmanr(pred, tgt).correlation
                        if np.isfinite(r):
                            rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                         "cfg": f"{split}_{loss_kind}", "r": r})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"/tmp/adapter2_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:18s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("ADAPTER2_DONE", flush=True)


if __name__ == "__main__":
    main()
