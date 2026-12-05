"""Is there transferable sequence signal across assays? A cross-assay linear probe on frozen ESM-C features.

Everything in the current method is fitted per assay: the kernel sees only the target assay's training fold. The encoder X
was also per-assay, and §4.2 records that a 12,800-dimensional head "overfits before it learns" at that scale. So the frozen
representation has never been asked whether it carries a fitness direction that transfers from *other* assays.

That question decides whether backbone fine-tuning is worth attempting. If a linear probe trained on other assays beats the
per-assay kernel on the target's held-out fold, the frozen features carry transferable signal and fine-tuning has a target.
If it does not, the representation has no more extractable fitness signal at this scale and fine-tuning would have to create
it, which is a much harder claim.

Design, with the leakage rule that matters:

  * for a target assay and fold f, the probe is fitted ONLY on other assays' variants, and only rows those assays would have
    had available; the target's test fold is never seen in any form
  * features are reduced by a fixed random projection so the probe is a closed-form ridge and the whole panel fits in memory
  * three scores per fold: the per-assay kernel (the method), the cross-assay probe alone, and the probe added as one more
    kernel block

Usage: python3 cross_assay_probe.py [n_assays] [offset]
"""
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
PROJ = int(os.environ.get("AAKG_PROJ", "256"))   # fixed random projection width; 256 was a lossy view, sweep it
LAM_PROBE = 1.0     # ridge on the cross-assay pool
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")

N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def load(assay):
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
    return fp, pn


def main():
    ref = __import__("pandas").read_csv(REF).set_index("DMS_id")
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    mine = assays[OFFSET:OFFSET + N_ASSAY]
    print(f"shard {OFFSET}: {len(mine)} targets of {len(assays)} | device {DEV}", flush=True)
    rng = np.random.default_rng(20261205)

    # one fixed projection shared by every assay, so the probe lives in one basis
    P = torch.from_numpy(rng.standard_normal((10368, PROJ)).astype(np.float32) / np.sqrt(PROJ)).to(DEV)

    # build the cross-assay pool once: every assay except the targets of this shard
    poolX, poolY = [], []
    for a in assays:
        if a in mine:
            continue
        try:
            fp, pn = load(a)
            X = fp["features"].float().to(DEV)
            y = np.asarray(pn["DMS_score"], np.float64)
            n = min(len(y), X.shape[0])
            if n < 200:
                continue
            mu, sd = X[:n].mean(0), X[:n].std(0).clamp_min(1e-6)
            Xs = ((X[:n] - mu) / sd)
            poolX.append((Xs @ P).cpu())
            yy = y[:n]
            poolY.append(((yy - yy.mean()) / (yy.std() + 1e-12)))
        except Exception:
            continue
    if not poolX:
        print("empty pool"); return
    PX = torch.cat(poolX, 0).to(DEV)
    PY = torch.from_numpy(np.concatenate(poolY)).float().to(DEV)
    print(f"cross-assay pool: {tuple(PX.shape)}", flush=True)
    # closed-form ridge on the pool
    A = PX.T @ PX + LAM_PROBE * torch.eye(PROJ, device=DEV)
    w = torch.linalg.solve(A.double(), (PX.T @ PY).double()[:, None]).ravel().float()

    rows = []
    for k, assay in enumerate(mine):
        try:
            fp, pn = load(assay)
            X = fp["features"].float().to(DEV)
            side = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(m) for m in fp["mutants"]]
            sidx = {m: i for i, m in enumerate(np.asarray(side["mutants"]).astype(str))}
            p_mut = np.asarray(pn["mutant"]).astype(str)
            y_all = np.asarray(pn["DMS_score"], np.float64)
            idx = {m: i for i, m in enumerate(muts)}
            rows_keep = np.array([i for i, m in enumerate(p_mut) if m in idx and m in sidx])
            if len(rows_keep) < 200:
                continue
            src = torch.as_tensor([idx[p_mut[i]] for i in rows_keep])
            sid = torch.as_tensor([sidx[p_mut[i]] for i in rows_keep])
            Xa = X[src]
            side_a = side["side"].float().to(DEV)[sid]
            y_a = y_all[rows_keep]
            for scheme in SCHEMES:
                fold = np.asarray(pn[scheme], np.int64)[rows_keep]
                for f in range(5):
                    tr = np.where(fold != f)[0]
                    te = np.where(fold == f)[0]
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                    mu, sd = Xa[itr].mean(0), Xa[itr].std(0).clamp_min(1e-6)
                    Z = ((Xa - mu) / sd) @ P
                    # the method's own kernel on this fold
                    xm, xmv = Z[itr], Z[ite]
                    xs, xsv = side_a[itr], side_a[ite]
                    g = (gauss(xm, xm) + gauss(xs, xs)) / 2
                    gq = (gauss(xmv, xm) + gauss(xsv, xs)) / 2
                    yy = y_a[tr]
                    yz = torch.from_numpy(((yy - yy.mean()) / (yy.std() + 1e-12))).float().to(DEV)
                    reg = g.clone().double(); reg.diagonal().add_(0.3)
                    try:
                        alpha = torch.cholesky_solve(yz.double()[:, None], torch.linalg.cholesky(reg)).ravel()
                    except Exception:
                        continue
                    kern = (gq.double() @ alpha).cpu().numpy()
                    Ztr, Zte = Z[itr], Z[ite]
                    probe_tr = (Ztr @ w).detach()
                    probe_te = (Zte @ w).detach().cpu().numpy()
                    # The probe is fitted on OTHER assays, so it is information the per-assay kernel cannot have. The
                    # question is whether it adds as a prior mean: fit a, b on the target's training rows only, then
                    # centre the kernel on it.
                    pc = probe_tr - probe_tr.mean()
                    denom = float(pc.square().sum())
                    ac = float((pc * (yz - yz.mean())).sum() / denom) if denom > 1e-9 else 0.0
                    m_tr = yz.mean() + ac * pc
                    m_te = torch.from_numpy(yz.mean().item() + ac * (probe_te - float(probe_tr.mean()))).float().to(DEV)
                    reg2 = g.clone().double(); reg2.diagonal().add_(0.3)
                    try:
                        alpha2 = torch.cholesky_solve((yz - m_tr).double()[:, None],
                                                      torch.linalg.cholesky(reg2)).ravel()
                        blended = (gq.double() @ alpha2).cpu().numpy() + m_te.double().cpu().numpy()
                    except Exception:
                        blended = None
                    tgt = y_a[te]
                    if len(np.unique(tgt)) < 3:
                        continue
                    variants = [("kernel", kern), ("probe", probe_te)]
                    if blended is not None:
                        variants.append(("blended", blended))
                    for name, pred in variants:
                        r = spearmanr(pred, tgt).correlation
                        if np.isfinite(r):
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": name, "r": float(r)})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(mine)}", flush=True)
    import pandas as pd
    df = pd.DataFrame(rows)
    out = os.environ.get("AAKG_OUT", "/tmp")
    os.makedirs(out, exist_ok=True)
    df.to_csv(f"{out}/xprobe_{OFFSET}.csv", index=False)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:8s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("XPROBE_DONE", flush=True)


if __name__ == "__main__":
    main()
