"""The missing information: 3D spatial distance between mutated sites.

Inventory of what Kermut's kernel uses against what this method uses:

  mean-pooled sequence representation   Kermut yes  / this yes, as a second block (+0.0042)
  inverse-folding distributions          Kermut yes  / this yes, as log q
  mutation-probability similarity        Kermut yes  / this yes, via the structural LLR
  spatial distance between residues      Kermut yes  / **this no**
  zero-shot prior mean                   Kermut yes  / this yes, via the LLR mean arm

Kermut's own ablation reports that dropping the residue-distance term costs about 0.035 on its 174-assay setting, one of
its largest components. The coordinates are on disk for 182 assays in probability.pt as `xyz`, and nothing in this method
has ever read them.

This adds a spatial block: a Gaussian kernel on the 3D distance between the two variants' positions. Two substitutions at
neighbouring residues are treated as similar; far apart, as not.

Configurations, all on top of the three-block method with the second per-site block:
  plus_both        current best
  +spatial         add the distance kernel
  +spatial_only    the distance kernel alone with the sequence block (diagnostic)

Usage: python3 amk_spatial.py <n_assays> [offset] [ridge]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE650 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
LAM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
SIGMAS = (2.0, 5.0, 10.0, 20.0)   # Angstrom; the kernel is averaged over these to avoid picking one by hand


def std_fit(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gauss_block(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(b.shape[1], 1))


def structural(q, positions, wts, muts):
    logq = torch.log(q.clamp_min(1e-9))
    pos = torch.as_tensor(positions, dtype=torch.long, device=q.device)
    w = torch.as_tensor([AA.index(a) for a in wts], dtype=torch.long, device=q.device)
    m = torch.as_tensor([AA.index(a) for a in muts], dtype=torch.long, device=q.device)
    site = logq[pos]
    llr = logq[pos].gather(1, m[:, None]) - logq[pos].gather(1, w[:, None])
    nb = torch.zeros_like(site)
    for off in range(-4, 5):
        nb = nb + logq[(pos + off).clamp(0, logq.shape[0] - 1)]
    return torch.cat([site, llr, nb / 9.0], 1)


def spatial_kernel(pos_idx, xyz, sigma):
    """Gaussian on the 3D distance between the positions being compared."""
    p = xyz[pos_idx]
    d2 = (p.square().sum(1)[:, None] + p.square().sum(1)[None, :] - 2 * p @ p.T).clamp_min(0)
    return torch.exp(-0.5 * d2 / (sigma ** 2))


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"this shard {len(assays)} | ridge {LAM} | sigmas {SIGMAS}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        pos_site = np.asarray(fp["positions"], np.int64)
        site_mut = [str(m) for m in fp["mutants"]]
        e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
        e_mut = np.asarray(e["mutant"]).astype(str)
        site650 = torch.from_numpy(np.asarray(e["emb"], np.float32)).to(DEV)
        y650 = np.asarray(e["DMS_score"], np.float64)
        idx = {m: i for i, m in enumerate(site_mut)}
        keep = np.array([i for i, m in enumerate(e_mut) if m in idx])
        if len(keep) < 10:
            continue
        mutant, y_all = e_mut[keep], y650[keep]
        row = np.array([idx[m] for m in mutant])
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        mutant, y_all = mutant[ok], y_all[ok]
        row = row[ok]
        main_b = main_all[torch.as_tensor(row)]
        side_b = sraw["side"].float().to(DEV)[torch.as_tensor(srow[ok])]
        site_b = site650[torch.as_tensor(keep[ok])]
        struct_b = None
        xyz = None
        pos_idx = pos_site[row]
        if (STRUCT / assay / "probability.pt").is_file():
            try:
                st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                struct_b = structural(q, pos_idx, [m[0] for m in mutant], [m[-1] for m in mutant])
                xyz = torch.as_tensor(np.asarray(st["xyz"], np.float64)).float().to(DEV)
                if xyz.shape[0] <= int(pos_idx.max()):
                    xyz = None
            except Exception:
                struct_b, xyz = None, None
        for scheme in SCHEMES:
            fold = np.asarray(e[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 20 or len(te) < 3:
                    continue
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                base = {"main": main_b, "side": side_b, "site": site_b}
                if struct_b is not None:
                    base["struct"] = struct_b
                for cfg in ("plus_both", "plus_spatial", "spatial_only"):
                    blocks = dict(base) if cfg != "spatial_only" else {"site": site_b, "side": side_b}
                    if cfg == "spatial_only":
                        blocks["main"] = main_b
                    g, gq = None, None
                    for v in blocks.values():
                        x, xv = std_fit(v[itr], v[ite])
                        a, b = gauss_block(x), gauss_block(xv, x)
                        g, gq = (a, b) if g is None else (g + a, gq + b)
                    nb = len(blocks)
                    if cfg in ("plus_spatial", "spatial_only") and xyz is not None:
                        for sg in SIGMAS:
                            ks = spatial_kernel(pos_idx, xyz, sg)
                            g = g + ks[itr][:, itr]
                            gq = gq + ks[ite][:, itr]
                            nb += 1
                    g, gq = g / nb, gq / nb
                    reg = g.clone()
                    reg.diagonal().add_(LAM)
                    try:
                        alpha = torch.cholesky_solve(yz[:, None].double(),
                                                    torch.linalg.cholesky(reg.double())).ravel()
                    except Exception:
                        continue
                    pred = (gq.double() @ alpha).cpu().numpy()
                    tgt = y_all[te]
                    if len(np.unique(pred)) < 3 or len(np.unique(tgt)) < 3:
                        continue
                    r = spearmanr(pred, tgt).correlation
                    if np.isfinite(r):
                        rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": cfg,
                                     "has_xyz": xyz is not None, "r": float(r)})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    out = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"spatial_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()} | with xyz {int(df[df.has_xyz].assay.nunique())}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:14s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("SPATIAL_DONE", flush=True)


if __name__ == "__main__":
    main()
