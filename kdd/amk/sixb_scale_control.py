"""Is the 6B gain real, or is it the length scale?

The kernel here uses a squared-exponential whose length scale is proportional to the block width, so a 9 x 2,560 block is
2.2 times smoother than a 9 x 1,152 block **by construction**. If the 6B gain comes from that smoothing rather than from the
representation, then matching the effective length scale should close the gap.

This runs both representations at a grid of length-scale multipliers, applied to the block width, so each is evaluated at the
same range of effective smoothing. If 6B still wins at every matched smoothing, the gain is the representation.

Usage: python3 sixb_scale_control.py <offset> <count>
"""
import json
import os
import sys
from pathlib import Path

import torch

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SEQ = R / "wt_fasta" / "target_seq.json"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
MODEL = "/inspire/hdd/project/scientific-evidence-protocol/tangkezheng-253108540239/biohub_esmc_6b"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
SCHEMES = ("fold_random_5", "fold_modulo_5", "fold_contiguous_5")
LAM = 0.3
MULTS = (0.05, 0.1, 0.2, 0.45, 1.0, 2.0, 4.5, 10.0)
LAYER, SHIFT, WINDOW = -1, -1, 8


def gauss(a, b, ls):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / ls)


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def score(main, side, y, tr, te, lam, mult):
    xm, xmv = std(main[tr], main[te])
    xs, xsv = std(side[tr], side[te])
    # the length scale is the block width times the multiplier; the side block keeps its own width so the two terms
    # are smoothed by the same rule as before
    lm = main.shape[1] * mult
    lsd = side.shape[1] * mult
    g = (gauss(xm, xm, lm) + gauss(xs, xs, lsd)) / 2
    gq = (gauss(xmv, xm, lm) + gauss(xsv, xs, lsd)) / 2
    yy = y[tr]
    yz = ((yy - yy.mean()) / (yy.std() + 1e-12)).double()
    reg = g.clone().double(); reg.diagonal().add_(lam)
    try:
        a = torch.cholesky_solve(yz[:, None], torch.linalg.cholesky(reg)).ravel()
    except Exception:
        return None
    pred = (gq.double() @ a).double()
    tgt = y[te].double()
    if int(torch.unique(tgt).numel()) < 3:
        return None
    def rank(v):
        return torch.argsort(torch.argsort(v)).double()
    a1, b1 = rank(pred), rank(tgt)
    a1 = a1 - a1.mean(); b1 = b1 - b1.mean()
    return float((a1 * b1).sum() / (a1.norm() * b1.norm()).clamp_min(1e-12))


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 26
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = json.loads(SEQ.read_text())
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())[off:off + cnt]
    print(f"scale control, {len(assays)} assays | {DEV}", flush=True)
    from esm.models.esmc import ESMC
    from esm.sdk.api import ESMProtein, LogitsConfig
    m = ESMC.from_pretrained(MODEL).eval().to(DEV)

    def emb(t):
        with torch.no_grad():
            o = m.logits(m.encode(ESMProtein(sequence=t)), LogitsConfig(sequence=True, return_hidden_states=True))
        return o.hidden_states[LAYER][0].float().cpu()

    rows = []
    for k, assay in enumerate(assays):
        try:
            seq = names[assay]
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in fp["mutants"]]
            sm = [str(x) for x in sraw["mutants"]]
            pm = np.asarray(pn["mutant"]).astype(str)
            yv = np.asarray(pn["DMS_score"], np.float64)
            i6 = {x: i for i, x in enumerate(muts)}
            isd = {x: i for i, x in enumerate(sm)}
            keep = [i for i, x in enumerate(pm) if x in i6 and x in isd]
            if len(keep) < 200:
                continue
            sub = [pm[i] for i in keep]
            wt = emb(seq)
            L, d = wt.shape
            o = L - len(seq)
            blk = torch.zeros(len(sub), 9 * d, dtype=torch.float16)
            for i, mm in enumerate(sub):
                s = list(seq)
                for p in str(mm).split(":"):
                    try:
                        s[int(p[1:-1]) - 1] = p[-1]
                    except Exception:
                        pass
                mut = emb("".join(s))
                try:
                    pos = int(str(mm).split(":")[0][1:-1]) + o + SHIFT
                except Exception:
                    continue
                if not (0 <= pos < L):
                    continue
                lo, hi = max(0, pos - WINDOW), min(L, pos + WINDOW + 1)
                a_, b_ = mut[pos], wt[pos]
                wm, ww = mut[lo:hi].mean(0), wt[lo:hi].mean(0)
                dl = wm - ww
                blk[i] = torch.cat([b_, a_, a_ - b_, ww, wm, dl, dl, dl, dl]).to(torch.float16)
            M6 = blk.float().to(DEV)
            M0 = fp["features"].float()[torch.as_tensor([i6[x] for x in sub])].to(DEV)
            side = sraw["side"].float()[torch.as_tensor([isd[x] for x in sub])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    for tag, M in (("600M", M0), ("6B", M6)):
                        for mult in MULTS:
                            r = score(M, side, y, tr, te, LAM, mult)
                            if r is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": tag, "mult": mult, "r": r})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:60]}", flush=True)
        if (k + 1) % 5 == 0:
            print(f"  {k+1}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"scale_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (cfg, mult), g in df.groupby(["cfg", "mult"]):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  SCALE {cfg:5s} mult {mult:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("SCALE_DONE", flush=True)


if __name__ == "__main__":
    main()
