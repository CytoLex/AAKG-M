"""Cross-assay adapted projection of the cached per-site embeddings, as a candidate kernel block.

The question behind LoRA fine-tuning of the backbone is whether a geometry shaped by many assays' labels serves the kernel
better than a frozen one. LoRA answers it at the cost of a backward pass through ESM-C and a re-extraction of 217 assays'
features -- and both are avoidable, because the per-site embeddings are already on disk. What actually has to change is the
geometry, and a projection trained on cached embeddings changes it.

This is the regime the per-fold attempts never reached: 696,311 labelled variants across assays instead of 1,340 in one.

Training is assay-disjoint: the 217 assays are split into four groups by a fixed hash, and a group's projected embeddings
come from a projection trained only on the other groups' variants. Per-assay-standardised targets make assays commensurable.

The result enters the existing per-assay selection as one more candidate block, so it can be rejected where it does not help.

Usage: python3 adapt_projection.py <shard_assays> [offset] [epochs] [dim]
"""
import hashlib
import os as _os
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
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
REUSE = R / "kdd_out" / "struct_reuse" / "donor_map.json"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
LAM = 0.3
N_GROUPS = 4
N_ASSAY = int(sys.argv[1]) if len(sys.argv) > 1 else 55
OFFSET = int(sys.argv[2]) if len(sys.argv) > 2 else 0
EPOCHS = int(sys.argv[3]) if len(sys.argv) > 3 else 6
OUT_DIM = int(sys.argv[4]) if len(sys.argv) > 4 else 128
HIDDEN = 512
LR = 1e-3
reuse = __import__("json").loads(REUSE.read_text()) if REUSE.is_file() else {}
ref = pd.read_csv(REF).set_index("DMS_id")


_PROT = {}


def _protein_of(assay):
    """The UniProt key the grouping hashes on.

    Hashing the assay name is assay-disjoint but **not** protein-disjoint: 217 assays cover 186 UniProt entries, so an assay of a
    protein can sit on one side of the split while another assay of the same protein sits on the other. That leaks. Hashing the
    UniProt identifier instead puts every assay of a protein in the same group.
    """
    if not _PROT:
        try:
            r = pd.read_csv(REF).set_index("DMS_id")
            for a, u in r["UniProt_ID"].items():
                _PROT[str(a)] = str(u)
        except Exception:
            pass
    if assay in _PROT:
        return _PROT[assay]
    parts = str(assay).split("_")
    return "_".join(parts[:2]) if len(parts) >= 2 else str(assay)


def group_of(assay):
    key = _protein_of(assay) if _os.environ.get("AAKG_PROTDISJOINT") == "1" else assay
    return int(hashlib.md5(key.encode()).hexdigest(), 16) % N_GROUPS


def load(assay):
    fp = torch.load(SITE / assay / "features.pt", map_location="cpu", weights_only=False)
    e = np.load(POOLED / f"{assay}.npz", allow_pickle=True)
    s2 = np.load(SITE2 / f"{assay}.npz", allow_pickle=True)
    mut = np.asarray(e["mutant"]).astype(str)
    y = np.asarray(e["DMS_score"], float)
    idx = {str(m): i for i, m in enumerate(fp["mutants"])}
    row = np.array([idx.get(m, -1) for m in mut])
    ok = np.where(row >= 0)[0]
    if len(ok) < 50:
        return None
    s2i = {m: i for i, m in enumerate(np.asarray(s2["mutant"]).astype(str))}
    keep = np.array([i for i, m in enumerate(mut[ok]) if m in s2i])
    if len(keep) < 50:
        return None
    ok2 = ok[keep]
    row2 = np.array([s2i[m] for m in mut[ok2]])
    main_row = np.array([idx.get(m, -1) for m in mut[ok2]])
    if (main_row < 0).any():
        return None
    return {"assay": assay,
            "main": torch.from_numpy(np.asarray(fp["features"], np.float32))[torch.as_tensor(main_row)],
            "x": torch.from_numpy(np.asarray(s2["emb"], np.float32))[torch.as_tensor(row2)],
            "y": torch.from_numpy((y[ok2] - y[ok2].mean()) / (y[ok2].std() + 1e-12)).float(),
            "mut": mut[ok2], "row": row[ok2], "pos": np.asarray(fp["positions"], np.int64)[row[ok2]],
            "llr": torch.as_tensor(np.asarray(fp["llr"], np.float32))[torch.as_tensor(row[ok2])],
            "fold": np.asarray(e["fold_random_5"], np.int64)[ok2]}


class Proj(nn.Module):
    def __init__(self, d_in, hidden, d_out):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d_in, hidden), nn.GELU(), nn.Dropout(0.1), nn.Linear(hidden, d_out))

    def forward(self, x):
        return self.net(x)


def main():
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    print(f"loading {len(names)} assays", flush=True)
    data = {}
    for i, a in enumerate(names):
        d = load(a)
        if d is not None:
            data[a] = d
        if (i + 1) % 50 == 0:
            print(f"  {i+1}", flush=True)
    keys = sorted(data)
    print(f"usable {len(keys)} | groups {[sum(1 for a in keys if group_of(a)==g) for g in range(N_GROUPS)]}",
          flush=True)
    d_in = data[keys[0]]["x"].shape[1]
    proj = {}
    for g in range(N_GROUPS):
        tr = [a for a in keys if group_of(a) != g]
        model = Proj(d_in, HIDDEN, OUT_DIM).to(DEV)
        opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
        # standardise each assay's features on its own before training, so scale does not dominate
        for ep in range(EPOCHS):
            tot = n = 0
            order = torch.randperm(len(tr)).tolist()
            for ai in order:
                d = data[tr[ai]]
                x, y = d["x"].to(DEV), d["y"].to(DEV)
                if len(y) < 50:
                    continue
                for s in range(0, len(y), 2048):
                    xb, yb = x[s:s + 2048], y[s:s + 2048]
                    xb = (xb - xb.mean(0)) / (xb.std(0) + 1e-6)
                    pred = model(xb).mean(1)  # a scalar readout: the projection must predict the standardised label
                    loss = nn.functional.mse_loss(pred, yb)
                    opt.zero_grad(); loss.backward(); opt.step()
                    tot += float(loss) * len(yb); n += len(yb)
            print(f"  group {g} epoch {ep}: train mse {(tot/max(n,1)):.4f}", flush=True)
        model.eval()
        # held-out predictive power: does the projection's readout correlate with the label on a group it never saw?
        from scipy.stats import spearmanr
        rhos = []
        with torch.no_grad():
            for a in [x for x in keys if group_of(x) == g][:40]:
                d = data[a]
                x = d["x"].to(DEV)
                x = (x - x.mean(0)) / (x.std(0) + 1e-6)
                pred = model(x).mean(1).cpu().numpy()
                if len(np.unique(pred)) < 3:
                    continue
                r = spearmanr(pred, d["y"].numpy()).correlation
                if np.isfinite(r):
                    rhos.append(r)
        print(f"  group {g}: held-out readout Spearman mean {np.mean(rhos):.4f} over {len(rhos)} assays", flush=True)
        proj[g] = model
    # ---- kernel test: does the adapted geometry help as a candidate block? ----
    from scipy.stats import spearmanr as _sp

    def std(t_, e_):
        c, sd = t_.mean(0), t_.std(0, unbiased=False)
        ok = sd > 0
        sd = torch.where(ok, sd, torch.ones_like(sd))
        return (torch.where(ok, (t_ - c) / sd, torch.zeros_like(t_)),
                torch.where(ok, (e_ - c) / sd, torch.zeros_like(e_)))

    def gb(a_, b_=None):
        b_ = a_ if b_ is None else b_
        d_ = (a_.square().sum(1)[:, None] + b_.square().sum(1)[None, :] - 2 * a_ @ b_.T).clamp_min(0)
        return torch.exp(-0.5 * d_ / max(b_.shape[1], 1))


    def solve(sub, blk_, tr_, te_, y_, eta=None):
        """Blocks enter with weight 1 except the projection, which enters at `eta`.

        Equal-weight averaging cannot express a small correction: adding a third block gives it a third of the kernel, which the eta sweep
        showed is far too much. The optimum was a tenth, so the weight has to be a parameter rather than 1/len(sub).
        """
        # every added block takes eta, or the untrained control is stuck at full weight and its sweep is meaningless
        wts = [(eta if (eta is not None and n_ in ("adapt", "rnd")) else 1.0) for n_ in sub]
        tot = sum(wts)
        g_ = gq_ = None
        for n_, w_ in zip(sub, wts):
            x_, xv_ = std(blk_[n_][tr_], blk_[n_][te_])
            aa_, bb_ = gb(x_), gb(xv_, x_)
            g_ = aa_ * w_ if g_ is None else g_ + aa_ * w_
            gq_ = bb_ * w_ if gq_ is None else gq_ + bb_ * w_
        g_, gq_ = g_ / tot, gq_ / tot
        reg_ = g_.clone(); reg_.diagonal().add_(LAM)
        try:
            yv_ = y_.to(reg_.device).double()          # the fold labels arrive on the host; the gram is on the device
            al_ = torch.cholesky_solve(yv_[:, None], torch.linalg.cholesky(reg_.double())).ravel()
        except Exception as exc:
            if not solve.warned:
                solve.warned = True
                print(f"    first solve failure: {type(exc).__name__}: {str(exc)[:120]}", flush=True)
                print(f"    block shapes " + ", ".join(f"{k}={tuple(v.shape)}" for k, v in blk_.items()), flush=True)
                print(f"    finite: " + ", ".join(f"{k}={bool(torch.isfinite(v).all())}" for k, v in blk_.items()),
                      flush=True)
                print(f"    gram finite {bool(torch.isfinite(g_).all())} "
                      f"| sqrt scale {float(g_.diagonal().mean()):.6f}", flush=True)
            return None
        return (gq_.double() @ al_).cpu().numpy()

    solve.warned = False
    rows = []
    rnd_proj = None
    if proj:
        first = next(iter(proj.values()))
        # net is Linear, GELU, Dropout, Linear -- the encoding is net[0] then net[1], so the output layer is net[3]
        rnd_proj = Proj(first.net[0].in_features, first.net[0].out_features, first.net[3].out_features).to(DEV).eval()
        for p_ in rnd_proj.parameters():
            p_.requires_grad_(False)

    n_seen = n_skip = n_solved = 0
    for a in keys:
        n_seen += 1
        d = data[a]
        # "main" is the ESM-C per-residue block the reported method is built on; "seq" is the ESM-2 per-site block.
        # Testing the projection on top of both is the stacking question -- on "seq" alone it is a weaker base.
        blk = {"seq": d["x"].to(DEV), "main": d["main"].to(DEV)}
        sraw = torch.load(SIDE / f"{a}.pt", map_location="cpu", weights_only=False)
        si = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
        srow = np.array([si.get(m, -1) for m in d["mut"]])
        okk = np.where(srow >= 0)[0]
        if len(okk) < 100:
            n_skip += 1
            continue
        blk["evo"] = sraw["side"].float().to(DEV)[torch.as_tensor(srow[okk])]
        with torch.no_grad():
            xa = d["x"].to(DEV)
            xa = (xa - xa.mean(0)) / (xa.std(0) + 1e-6)
            encoded = proj[group_of(a)].net[1](proj[group_of(a)].net[0](xa))
        blk["adapt"] = encoded[torch.as_tensor(okk)]
        # **the control**: the same architecture, the same width, the same normalisation, but never trained. If this does as
        # well as the trained projection, the gain is added distance geometry rather than supervision.
        if rnd_proj is not None:
            with torch.no_grad():
                enc_r = rnd_proj.net[1](rnd_proj.net[0](xa))
            blk["rnd"] = enc_r[torch.as_tensor(okk)]
        for k2 in ("seq", "main"):
            blk[k2] = blk[k2][torch.as_tensor(okk)]
        y = d["y"][torch.as_tensor(okk)]
        fold = d["fold"][okk]
        ETAS = (0.05, 0.1, 0.2, 1.0)
        jobs = []
        for base in (["seq", "evo"], ["main", "seq", "evo"]):
            jobs.append((base, None))
            jobs += [(list(base) + ["adapt"], e) for e in ETAS]
            if rnd_proj is not None:
                jobs += [(list(base) + ["rnd"], e) for e in ETAS]
        for ver, eta in jobs:
            rh = []
            for f in range(5):
                tr_ = np.where(fold != f)[0]; te_ = np.where(fold == f)[0]
                if len(tr_) < 30 or len(te_) < 8:
                    continue
                pr = solve(ver, blk, torch.as_tensor(tr_), torch.as_tensor(te_), y[torch.as_tensor(tr_)], eta)
                if pr is None or len(np.unique(pr)) < 3:
                    continue
                n_solved += 1
                r_ = _sp(pr, y[torch.as_tensor(te_)].numpy()).correlation
                if np.isfinite(r_):
                    rh.append(r_)
            if rh:
                tag = "+".join(ver) + ("" if eta is None else f"@eta{eta}")
                rows.append({"assay": a, "cfg": tag, "r": float(np.mean(rh))})
    print(f"\nkernel loop: seen {n_seen}, skipped {n_skip}, solved {n_solved}, rows {len(rows)}", flush=True)
    if not rows:
        print("  no rows produced -- the loop never reached a successful solve", flush=True)
        print("ADAPT_DONE", flush=True)
        return
    df = pd.DataFrame(rows)
    # the results have to survive the log buffer: the platform keeps only the tail of stdout, and this script printed
    # its aggregates there and nowhere else, so a completed run left no record
    outdir = _os.environ.get("AAKG_OUT", ".")
    _os.makedirs(outdir, exist_ok=True)
    df.to_csv(_os.path.join(outdir, f"adapt_{OFFSET}.csv"), index=False)
    print(f"\nkernel test over {df.assay.nunique()} assays", flush=True)
    for cfg, g in df.groupby("cfg"):
        per = g.groupby("assay")["r"].mean().to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        sc = per.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean().groupby(level=1).mean().mean()
        print(f"  {cfg:22s} {sc:.6f} ({per.shape[0]} assays)", flush=True)
    print("ADAPT_DONE", flush=True)


if __name__ == "__main__":
    main()
