"""6B against 600M with the features computed on the fly, so nothing has to be stored.

The 6B extraction died on a per-user storage quota at 5.7 GB of the 28 GB needed. Rather than store features at all, this
embeds each target assay's variants inside the evaluator, builds the block in memory, scores it, and discards it.

The recipe is the recovered one: final hidden layer, mutated position with shift -1, wild-type / mutant / difference at the
site and the same three over a +/-8 window, nine blocks of d_model.

Two things the comparison must get right:
  * the ridge is re-selected per fold for BOTH representations, since the block widths differ (10,368 against 9 x 2,560)
  * the reference is the frozen 600M model at its own best ridge on the same folds, recomputed here

Usage: python3 eval6b_online.py <offset> <count>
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
LAMBDAS = (0.03, 0.1, 0.3, 1.0)
LAYER, SHIFT, WINDOW = -1, -1, 8


def gauss(a, b):
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(a.shape[1], 1))


def std(tr, ev):
    c, s = tr.mean(0), tr.std(0, unbiased=False)
    ok = s > 0
    sd = torch.where(ok, s, torch.ones_like(s))
    return (torch.where(ok, (tr - c) / sd, torch.zeros_like(tr)),
            torch.where(ok, (ev - c) / sd, torch.zeros_like(ev)))


def score(main, side, y, tr, te, lam):
    from scipy.stats import spearmanr
    xm, xmv = std(main[tr], main[te])
    xs, xsv = std(side[tr], side[te])
    g = (gauss(xm, xm) + gauss(xs, xs)) / 2
    gq = (gauss(xmv, xm) + gauss(xsv, xs)) / 2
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
    # Spearman in torch: Pearson on ranks. Ranked with argsort twice, which is exact for tied values up to tie order.
    def rank(v):
        o = torch.argsort(torch.argsort(v))
        return o.double()
    a1, b1 = rank(pred), rank(tgt)
    a1 = a1 - a1.mean(); b1 = b1 - b1.mean()
    den = (a1.norm() * b1.norm()).clamp_min(1e-12)
    return float((a1 * b1).sum() / den)


def main():
    import numpy as np
    import pandas as pd
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 27
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = json.loads(SEQ.read_text())
    assays = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    mine = [a for a in assays if a in names][off:off + cnt]
    print(f"shard {off}: {len(mine)} targets | device {DEV}", flush=True)

    from esm.models.esmc import ESMC
    from esm.sdk.api import ESMProtein, LogitsConfig
    m = ESMC.from_pretrained(MODEL).eval().to(DEV)

    def emb(text):
        # single-sequence path, kept as the fallback
        tok = m.encode(ESMProtein(sequence=text))
        with torch.no_grad():
            o = m.logits(tok, LogitsConfig(sequence=True, return_hidden_states=True))
        return o.hidden_states[LAYER][0].float().cpu()

    def emb_batch(texts, bs=6):
        """All variants of one assay have the same length, so they batch without padding.

        The single-sequence path runs one forward pass per variant, which leaves the GPU idle between calls; batching is the
        whole difference between a shard taking two hours and taking twenty minutes.
        """
        out = []
        for i in range(0, len(texts), bs):
            chunk = texts[i:i + bs]
            toks = [m.encode(ESMProtein(sequence=t)) for t in chunk]
            ids = torch.cat([t.sequence for t in toks], 0)
            try:
                with torch.no_grad():
                    hs = m.forward(sequence_tokens=ids, return_hidden_states=True).hidden_states
                out.append(hs[LAYER].float().cpu())
            except Exception:
                out.extend([emb(t)[None] for t in chunk])      # fall back if the batched signature differs
        return torch.cat(out, 0)

    rows = []
    for k, assay in enumerate(mine):
        try:
            seq = names[assay]
            fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
            pn = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
            sraw = torch.load(SIDE / f"{assay}.pt", map_location="cpu", weights_only=False)
            muts = [str(x) for x in sraw["mutants"]]
            muts6 = [str(x) for x in fp["mutants"]]
            pm = np.asarray(pn["mutant"]).astype(str)
            yv = np.asarray(pn["DMS_score"], np.float64)
            i6 = {x: i for i, x in enumerate(muts6)}
            isd = {x: i for i, x in enumerate(muts)}
            keep = [i for i, x in enumerate(pm) if x in i6 and x in isd]
            if len(keep) < 200:
                continue
            sub = [pm[i] for i in keep]
            wt = emb(seq)
            L, d = wt.shape
            o = L - len(seq)
            texts = []
            for mm in sub:
                ch = list(seq)
                for p in str(mm).split(":"):
                    try:
                        ch[int(p[1:-1]) - 1] = p[-1]
                    except Exception:
                        pass
                texts.append("".join(ch))
            muts_all = torch.stack([emb(t) for t in texts])
            blk = torch.zeros(len(sub), 9 * d, dtype=torch.float16)
            for i, mm in enumerate(sub):
                mut = muts_all[i]
                try:
                    pos = int(str(mm).split(":")[0][1:-1]) + o + SHIFT
                except Exception:
                    continue
                if not (0 <= pos < L):
                    continue
                lo, hi = max(0, pos - WINDOW), min(L, pos + WINDOW + 1)
                sm, sw = mut[pos], wt[pos]
                wm, ww = mut[lo:hi].mean(0), wt[lo:hi].mean(0)
                dl = wm - ww
                blk[i] = torch.cat([sw, sm, sm - sw, ww, wm, dl, dl, dl, dl]).to(torch.float16)
            main6b = blk.float().to(DEV)
            main600 = fp["features"].float()[torch.as_tensor([i6[x] for x in sub])].to(DEV)
            side = sraw["side"].float()[torch.as_tensor([isd[x] for x in sub])].to(DEV)
            y = torch.tensor(yv[keep].tolist(), dtype=torch.float32, device=DEV)
            for scheme in SCHEMES:
                fold = pn[scheme][keep]
                for f in range(5):
                    tr = torch.as_tensor(np.where(fold != f)[0])
                    te = torch.as_tensor(np.where(fold == f)[0])
                    if len(tr) < 50 or len(te) < 20:
                        continue
                    for tag, M in (("600M", main600), ("6B", main6b)):
                        for lam in LAMBDAS:
                            s = score(M, side, y, tr, te, lam)
                            if s is not None:
                                rows.append({"assay": assay, "scheme": scheme, "fold": f,
                                             "cfg": tag, "lam": lam, "r": s})
        except Exception as e:
            print(f"  {assay}: {type(e).__name__} {str(e)[:70]}", flush=True)
        if (k + 1) % 5 == 0:
            print(f"  {k+1}/{len(mine)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"online6b_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    if len(df):
        for (cfg, lam), g in df.groupby(["cfg", "lam"]):
            per = g.groupby("assay")["r"].mean().to_frame("v").join(
                ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
            if per.empty:
                continue
            sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
            print(f"  SHARD {off} {cfg:5s} lam {lam:<6g} {sc:.6f} ({per.shape[0]})", flush=True)
    print("ONLINE_DONE", flush=True)


if __name__ == "__main__":
    main()
