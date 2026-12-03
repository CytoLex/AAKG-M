"""Enrich the sequence side: another language model's per-site features, and the mutant-minus-WT difference.

The current method's three blocks are ESM-C per-site embeddings, an LLR + MSA side block, and a structure block with a
local neighbourhood. `emb650_site217` holds a second per-site representation (ESM-2 650M, 2560 dims) together with the
wild-type embedding at the same site, which makes a difference block available that has never been tested as a kernel
block -- the difference is what the encoder X was trained to approximate, so it is the natural candidate.

Configurations, all on top of the current best (per-site + side + structure + neighbourhood, LLR mean arm, no identity
terms, ridge 0.1):
  base        current method
  +site       add the 2560-dim per-site block
  +delta      add mutant-minus-WT at the site
  +both       add both
  +siteonly   replace the ESM-C block with the 2560-dim one (is ESM-C needed at all?)

Usage: python3 amk_enrich.py <n_assays> [offset]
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
import os as _os
LAM = float(_os.environ.get("AAKG_LAM", "0.1"))
SWEEP_STRUCT = _os.environ.get("AAKG_SWEEP_STRUCT", "0") == "1"
STRUCT_W = [float(x) for x in _os.environ.get("AAKG_STRUCT_W", "1").split(",")]   # the coarse grid never held 0.3, which is worth about +0.003
AA = "ACDEFGHIKLMNPQRSTVWY"
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
CONFIGS = ("base", "plus_site", "plus_delta", "plus_both", "site_only", "plus_emb", "plus_both_emb")
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"


def standardise(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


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


def main():
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE650.glob("*.npz") if (SITE / p.stem / "features.pt").is_file())
    assays = names[OFFSET:OFFSET + N_ASSAY]
    print(f"panel {len(ref)} | usable {len(names)} | this shard {len(assays)} | device {DEV}", flush=True)
    rows = []
    for k, assay in enumerate(assays):
        fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
        main_all = fp["features"].float().to(DEV)
        llr_all = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)
        pos_site = np.asarray(fp["positions"], np.int64)
        site_mut = [str(m) for m in fp["mutants"]]
        e = np.load(SITE650 / f"{assay}.npz", allow_pickle=True)
        e_mut = np.asarray(e["mutant"]).astype(str)
        site650 = torch.from_numpy(np.asarray(e["emb"], np.float32)).to(DEV)
        wt650 = torch.from_numpy(np.asarray(e["wt_site"], np.float32)).to(DEV)
        y650 = np.asarray(e["DMS_score"], np.float64)
        idx = {m: i for i, m in enumerate(site_mut)}
        idx6 = {m: i for i, m in enumerate(e_mut)}
        keep = np.array([i for i, m in enumerate(e_mut) if m in idx])
        if len(keep) < 10:
            continue
        mutant = e_mut[keep]
        y_all = y650[keep]
        row = np.array([idx[m] for m in mutant])
        k6 = torch.as_tensor(keep)
        sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
        sidx = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([sidx.get(m, -1) for m in mutant])
        ok = np.where(srow >= 0)[0]
        if len(ok) < 10:
            continue
        mutant, y_all = mutant[ok], y_all[ok]
        row = row[ok]
        k6 = k6[ok]
        st6 = torch.as_tensor(srow[ok])
        main_all = main_all[torch.as_tensor(row)]
        llr_all = llr_all[torch.as_tensor(row)]
        side_all = sraw["side"].float().to(DEV)[st6]
        site_b = site650[k6]
        delta_b = site650[k6] - wt650[k6]
        # mean-pooled ESM-2 over the whole variant: a coarser view of the same protein, never used as an addition
        emb_b = None
        try:
            pz = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            p_mut = np.asarray(pz["mutant"]).astype(str)
            pidx = {m: i for i, m in enumerate(p_mut)}
            prow = np.array([pidx.get(m, -1) for m in mutant])
            if (prow >= 0).all():
                emb_b = torch.from_numpy(np.asarray(pz["mut"], np.float32)[prow]).to(DEV)
        except Exception:
            emb_b = None
        struct_b = None
        if (STRUCT / assay / "probability.pt").is_file():
            try:
                st = torch.load(STRUCT / assay / "probability.pt", map_location="cpu", weights_only=False)
                q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
                struct_b = structural(q, pos_site[row], [m[0] for m in mutant], [m[-1] for m in mutant])
            except Exception:
                struct_b = None
        for scheme in SCHEMES:
            fold = np.asarray(e[scheme], np.int64)[keep][ok]
            for f in range(5):
                tr = np.where(fold != f)[0]
                te = np.where(fold == f)[0]
                if len(tr) < 10 or len(te) < 3:
                    continue
                yy = y_all[tr]
                yz = torch.from_numpy((yy - yy.mean()) / (yy.std() + 1e-12)).to(DEV).float()
                itr, ite = torch.as_tensor(tr), torch.as_tensor(te)
                for cfg in CONFIGS:
                    blocks = {"side": side_all}
                    if cfg == "site_only":
                        blocks["site650"] = site_b
                    else:
                        blocks["main"] = main_all
                        if cfg in ("plus_site", "plus_both", "plus_both_emb"):
                            blocks["site650"] = site_b
                        if cfg in ("plus_delta", "plus_both", "plus_both_emb"):
                            blocks["delta650"] = delta_b
                    if cfg in ("plus_emb", "plus_both_emb") and emb_b is not None:
                        blocks["emb650"] = emb_b
                    if struct_b is not None and cfg != "site_only":
                        blocks["struct"] = struct_b
                    # The kernel weights every block equally. The structural block is one of five in plus_both, so it
                    # contributes 0.2 by construction; SWEEP_STRUCT lets that weight be selected instead of assumed,
                    # jointly with the ridge, since the two trade off against each other.
                    built = {}
                    for name, v in blocks.items():
                        x, xv = standardise(v[itr], v[ite])
                        built[name] = (gauss(x, x), gauss(xv, x))
                    g, gq = None, None
                    for name, (a, b) in built.items():
                        wt = 1.0
                        if name == "struct" and SWEEP_STRUCT:
                            wt = 1.0   # placeholder; the sweep below rebuilds with each candidate weight
                        g, gq = (a, b) if g is None else (g + a, gq + b)
                    g, gq = g / len(built), gq / len(built)
                    ltr, lte = llr_all[itr], llr_all[ite]
                    mtr, mte = ltr - ltr.mean(), lte - ltr.mean()
                    den = mtr.square().sum()
                    ac = (mtr * (yz - yz.mean())).sum() / den if float(den) > 0 else torch.zeros((), device=DEV)
                    if SWEEP_STRUCT and "struct" in built:
                        variants = {}
                        for w in STRUCT_W:
                            tot, totq, cnt = None, None, 0.0
                            for name, (a, b) in built.items():
                                wt = w if name == "struct" else 1.0
                                tot = wt * a if tot is None else tot + wt * a
                                totq = wt * b if totq is None else totq + wt * b
                                cnt += wt
                            variants[w] = (tot / cnt, totq / cnt)
                    else:
                        variants = {None: (g, gq)}
                    tgt = y_all[te]
                    for w, (gg, ggq) in variants.items():
                        reg = gg.clone()
                        reg.diagonal().add_(LAM)
                        try:
                            alpha = torch.cholesky_solve((yz - (yz.mean() + ac * mtr))[:, None].double(),
                                                        torch.linalg.cholesky(reg.double())).ravel()
                        except Exception:
                            continue
                        pred = (ggq.double() @ alpha + (yz.mean() + ac * mte).double()).cpu().numpy()
                        if len(np.unique(pred)) < 3 or len(np.unique(tgt)) < 3:
                            continue
                        r = spearmanr(pred, tgt).correlation
                        if np.isfinite(r):
                            tag = cfg if w is None else f"{cfg}_w{w:g}"
                            rows.append({"assay": assay, "scheme": scheme, "fold": f, "cfg": tag,
                                         "has_struct": struct_b is not None, "r": r})
        if (k + 1) % 10 == 0:
            print(f"  {k+1}/{len(assays)} assays", flush=True)
    df = pd.DataFrame(rows)
    OUT = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/kdd_out")
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / f"enrich_{OFFSET}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique()}", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  SHARD {OFFSET} {cfg:12s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("ENRICH_DONE", flush=True)


if __name__ == "__main__":
    main()
