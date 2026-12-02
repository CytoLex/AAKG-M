"""A structure-conditioned transform of the mutation representation, inside the recovered kernel.

The proposal: keep AMK's kernel and closed-form fit, but let the feature geometry itself be learned. The transform is

    main -> main + P @ (B @ h(context))

  P    fixed random projection back to the main block's width, scaled small
  B    low-rank trainable matrix, initialised to zero
  h    encoder over what the kernel currently treats as a fixed distance: the side block, the substitution identity,
       and the assay-level context

At B = 0 the transform is the identity, the Gram matrix is unchanged, and the prediction is exactly the untransformed
kernel's -- so the baseline is nested rather than approximated.

Supervision. The adapter cannot be trained on the test fold. It is trained on inner tasks carved from the training fold:
positions are split into support and query, the kernel-ridge predictor is fit on support through the differentiable
solve, and the adapter is updated by the query error. The test fold is touched once, by the final refit.

Usage: python3 amk_adapter.py <n_assays> [offset] [epochs] [rank]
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
AA = "ACDEFGHIKLMNPQRSTVWY"
LAM = 0.1          # the ridge strength every arm of the sweep preferred
RANK = 16
EPOCHS = 30
LR = 1e-3
SCALE = 0.05       # the transform is a perturbation, not a replacement

N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else EPOCHS
INNER = sys.argv[5] if len(sys.argv) > 5 else "huber"   # "huber" | "spearman"
SCALE = float(sys.argv[6]) if len(sys.argv) > 6 else SCALE
RANK = int(sys.argv[4]) if len(sys.argv) > 4 else RANK


class Adapter(nn.Module):
    """Small encoder plus a zero-initialised low-rank map into the main block."""

    def __init__(self, ctx_dim, rank, out_dim, hidden=64):
        super().__init__()
        self.enc = nn.Sequential(nn.Linear(ctx_dim, hidden), nn.GELU(), nn.Linear(hidden, rank))
        self.B = nn.Linear(rank, rank, bias=False)
        nn.init.zeros_(self.B.weight)
        self.register_buffer("P", torch.randn(rank, out_dim) / np.sqrt(rank))

    def forward(self, ctx):
        return ((self.B(self.enc(ctx)) @ self.P) * SCALE)


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def krr_predict(main_s, side_s, main_q, side_q, y_s, lam=LAM):
    """Closed-form kernel ridge through a differentiable solve, so the adapter gets gradients."""
    gs, gq = gauss(main_s, main_s), gauss(main_q, main_s)
    gs = (gs + gauss(side_s, side_s)) / 2
    gq = (gq + gauss(side_q, side_s)) / 2
    reg = gs + lam * torch.eye(gs.shape[0], device=gs.device, dtype=gs.dtype)
    alpha = torch.cholesky_solve(y_s[:, None], torch.linalg.cholesky(reg))
    return (gq @ alpha).ravel()


def std_fit(x):
    m = x.mean(0)
    s = x.std(0, unbiased=False)
    s = torch.where(s > 0, s, torch.ones_like(s))
    return m, s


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
        wtI = sraw["wt"].to(DEV)[st].long()
        mutI = sraw["mut"].to(DEV)[st].long()
        wt_oh = nn.functional.one_hot(wtI, 20).float()
        mut_oh = nn.functional.one_hot(mutI, 20).float()
        ctx = torch.cat([side_all, wt_oh, mut_oh, llr_all[:, None], pos_all.float()[:, None] / 1000.0], 1)
        D = main_all.shape[1]
        n_rows = len(y_all)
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
                adapter = Adapter(ctx.shape[1], RANK, D).to(DEV)
                opt = torch.optim.AdamW(adapter.parameters(), lr=LR, weight_decay=1e-4)
                # inner tasks: split the training fold by position so the adapter must transfer across sites
                positions = pos_all[itr].cpu().numpy()
                uniq = np.unique(positions)
                torch.manual_seed(1234 + f)
                for ep in range(EPOCHS):
                    perm = np.random.default_rng(ep * 31 + f).permutation(uniq)
                    half = max(1, len(perm) // 2)
                    s_pos, q_pos = set(perm[:half].tolist()), set(perm[half:].tolist())
                    s_mask = np.array([p in s_pos for p in positions])
                    q_mask = np.array([p in q_pos for p in positions])
                    if s_mask.sum() < 20 or q_mask.sum() < 10:
                        break
                    si = torch.as_tensor(np.where(s_mask)[0])
                    qi = torch.as_tensor(np.where(q_mask)[0])
                    m_s = mainz[itr][si] + adapter(ctx[itr][si])
                    m_q = mainz[itr][qi] + adapter(ctx[itr][qi])
                    pred = krr_predict(m_s, sidez[itr][si], m_q, sidez[itr][qi], yz[si])
                    target = yz[qi]
                    if len(torch.unique(target)) < 3:
                        continue
                    if INNER == "spearman":
                        # Differentiable rank correlation. argsort has no gradient, so the ranks are approximated by
                        # soft ranks: the number of elements x is greater than, with the step replaced by a sigmoid.
                        # Pearson on those soft ranks is a smooth surrogate for Spearman.
                        def soft_rank(v, tau=0.1):
                            d = v[:, None] - v[None, :]
                            return torch.sigmoid(d / tau).sum(1)
                        pr = soft_rank(pred)
                        tr_ = soft_rank(target.detach())
                        pr = (pr - pr.mean()) / (pr.std() + 1e-8)
                        tr_ = (tr_ - tr_.mean()) / (tr_.std() + 1e-8)
                        loss = -(pr * tr_).mean()
                    else:
                        loss = nn.functional.huber_loss(pred, target, delta=1.0)
                    opt.zero_grad()
                    loss.backward()
                    opt.step()
                with torch.no_grad():
                    m_tr = mainz[itr] + adapter(ctx[itr])
                    m_te = mainz[ite] + adapter(ctx[ite])
                    pred = krr_predict(m_tr, sidez[itr], m_te, sidez[ite], yz).cpu().numpy()
                tgt = y_all[te]
                if len(np.unique(tgt)) < 3 or len(np.unique(pred)) < 3:
                    continue
                r = spearmanr(pred, tgt).correlation
                if not np.isfinite(r):
                    continue
                bn = float(sum(float(w.detach().abs().sum()) for w in adapter.parameters()))
                with torch.no_grad():
                    delta = adapter(ctx[itr])
                    rel = float(delta.norm() / (mainz[itr].norm() + 1e-8))
                rows.append({"assay": assay, "scheme": scheme, "fold": f, "r": r,
                             "b_norm": bn, "rel": rel})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"/tmp/adapter_{OFFSET}.csv", index=False)
    per = df.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
    score = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
    bn = float(np.mean([x["b_norm"] for x in rows])) if rows else float("nan")
    rl = float(np.mean([x["rel"] for x in rows])) if rows else float("nan")
    print(f"  SHARD {OFFSET} adapter scale={SCALE} inner={INNER} {score:.6f} ({per.shape[0]} assays) "
          f"| |B|1 {bn:.4f} | rel perturbation {rl:.6f}", flush=True)
    print("ADAPTER_DONE", flush=True)


if __name__ == "__main__":
    main()
