"""Does an environment-conditioned substitution structure beat an ordinary projection, and does it need its own supervision?

The scalar-prior result says the 512-dimension projection is decoration: a one-dimensional kernel on its mean does as well. That leaves exactly one
question that could make this component a geometry rather than a prior, and this is its 2x2.

  representation   ordinary linear projection of the mutation       vs   environment x substitution
  supervision      query ranking loss on unseen sites               vs   query loss + a within-site contrastive term

The structured representation is

    u(i, a->b) = q(t_i) . (v_b - v_a)          q(t_i) = sigmoid(W t_i)

with t_i the frozen site context, v the amino-acid response vectors and q a per-coordinate modulation, so the effect of a substitution depends on
where it happens and the module is exactly zero when a substitution does not happen. The contrastive term compares predicted differences between
two substitutions at one site against the observed difference, which is invariant to any shift applied to all of a site's labels.

Usage: python3 env_sub_2x2.py <offset> <count> [epochs]
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn

from struct_block_loader import load_struct

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
SIDE = R / "cytolex-kernel-full217-20261003-v1" / "side"
POOLED = R / "cytolex-aakg-s-1030-v1" / "emb650_full2"
SITE2 = R / "cytolex-aakg-s-1030-v1" / "emb650_site217"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
OUT = Path(os.environ.get("AAKG_OUT", "/tmp"))
DEV = "cuda" if torch.cuda.is_available() else "cpu"
LAM = 0.3
ETA = 0.2
DIM = int(os.environ.get("AAKG_DIM", "256"))
AA = "ACDEFGHIKLMNPQRSTVWY"
AAI = {c: i for i, c in enumerate(AA)}


class Ordinary(nn.Module):
    def __init__(self, d_in, d_out):
        super().__init__()
        self.f = nn.Sequential(nn.Linear(d_in, 512), nn.GELU(), nn.Linear(512, d_out))

    def forward(self, ctx, wa, wb):
        # context is the only input: ordinary projections are the comparison, so no explicit substitution term
        return self.f(ctx)


class BigMLP(nn.Module):
    """The matching control at its own best: twice the width, so the comparison is not one against an under-resourced learner."""

    def __init__(self, d_in, d_out):
        super().__init__()
        self.emb = nn.Embedding(len(AA), d_out * 2)
        self.net = nn.Sequential(nn.Linear(d_in + 4 * d_out, d_out * 2), nn.GELU(),
                                 nn.Linear(d_out * 2, d_out * 2), nn.GELU(), nn.Linear(d_out * 2, d_out))

    def forward(self, ctx, wa, wb):
        return self.net(torch.cat([ctx, self.emb(wa), self.emb(wb)], dim=1))


class MatchingMLP(nn.Module):
    """The control that decides whether the factorisation matters.

    It reads exactly what the factored term reads -- the site context and both amino-acid identities -- and is matched on output width and training. It
    differs only in that the three inputs enter through a learned non-linearity rather than as `q(t) * (v_b - v_a)`. If it matches the factored term, the
    gain is a mutation-aware representation rather than the factorisation.
    """

    def __init__(self, d_in, d_out):
        super().__init__()
        self.emb = nn.Embedding(len(AA), d_out)
        self.net = nn.Sequential(nn.Linear(d_in + 2 * d_out, d_out), nn.GELU(), nn.Linear(d_out, d_out))

    def forward(self, ctx, wa, wb):
        return self.net(torch.cat([ctx, self.emb(wa), self.emb(wb)], dim=1))


class EnvSub(nn.Module):
    def __init__(self, d_in, d_out):
        super().__init__()
        self.qw = nn.Linear(d_in, d_out)
        self.v = nn.Parameter(torch.randn(len(AA), d_out) * 0.1)
        # the control: a fixed permutation of the amino-acid identity. Every parameter stays, the structure stays, and the
        # correspondence between an amino acid and its response vector is destroyed.
        if os.environ.get("AAKG_PERMAA") == "1":
            g = torch.Generator().manual_seed(1234)
            self.register_buffer("perm", torch.randperm(len(AA), generator=g), persistent=False)
        else:
            self.perm = None
        self.a_i = None

    def forward(self, ctx, wa, wb):
        q = torch.sigmoid(self.qw(ctx))
        if self.perm is not None:
            wa, wb = self.perm[wa], self.perm[wb]
        return q * (self.v[wb] - self.v[wa])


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
    e = np.load(POOLED / f"{a}.npz", allow_pickle=True)
    s2 = np.load(SITE2 / f"{a}.npz", allow_pickle=True)
    mut = np.asarray(e["mutant"]).astype(str)
    y = np.asarray(e["DMS_score"], float)
    i6 = {str(m): i for i, m in enumerate(fp["mutants"])}
    isd = {m: i for i, m in enumerate(np.asarray(sraw["mutants"]).astype(str))}
    s2i = {m: i for i, m in enumerate(np.asarray(s2["mutant"]).astype(str))}
    keep = np.array([i for i, m in enumerate(mut) if m in i6 and m in isd and m in s2i])
    if len(keep) < 150:
        return None
    m = mut[keep]
    seq_ctx, wa, wb = [], [], []
    for mm in m:
        p = str(mm).split(":")[0]
        wa.append(AAI.get(p[0], 0)); wb.append(AAI.get(p[-1], 0))
    main_t = torch.from_numpy(np.asarray(fp["features"], np.float32))[torch.as_tensor([i6[x] for x in m])]
    evo_t = sraw["side"].float()[torch.as_tensor([isd[x] for x in m])]
    seq_t = torch.from_numpy(np.asarray(s2["emb"], np.float32))[torch.as_tensor([s2i[x] for x in m])]
    # the three caches do not always agree on the row count for a variant list; take the common prefix rather than
    # letting one block's gram come out a row short and abort the solve
    n = min(main_t.shape[0], evo_t.shape[0], seq_t.shape[0], len(m))
    if n < 150:
        return None
    main_t, evo_t, seq_t, m = main_t[:n], evo_t[:n], seq_t[:n], m[:n]
    # fourth block: ProteinMPNN structural log-odds over the substitution's +-4 sequence neighbourhood
    pos_all = np.asarray(fp["positions"], np.int64)[[i6[x] for x in m]]
    if os.environ.get("AAKG_NOSTRUCT") == "1":
        # three-block configuration: drop the structural block and keep every assay that has the other three, which is
        # how the coverage gets from 133 to the full panel at the cost of the fourth block
        struct_t = None
    else:
        struct_t = load_struct(a, pos_all, [str(x)[0] for x in m], [str(x)[-1] for x in m])
        if struct_t is None:
            return None
    return {"assay": a, "mut": m,
            "main": main_t,
            "evo": evo_t,
            "seq": seq_t,
            **({"struct": struct_t} if struct_t is not None else {}),
            "ctx": main_t[:, :1024],
            "wa": torch.tensor(wa[:n], dtype=torch.long), "wb": torch.tensor(wb[:n], dtype=torch.long),
            "pos": np.asarray(fp["positions"], np.int64)[[i6[x] for x in m]],
            "y": torch.tensor(((y[keep][:n] - y[keep][:n].mean()) / (y[keep][:n].std() + 1e-12)).tolist(), dtype=torch.float32),
            "fold": np.asarray(e["fold_random_5"], np.int64)[keep][:n],
            "schemes": {k: np.asarray(e[k], np.int64)[keep][:n]
                        for k in ("fold_random_5", "fold_modulo_5", "fold_contiguous_5") if k in e}}


def rank_loss(pred, tgt, m=128):
    n = pred.shape[0]
    if n < 8: return pred.sum() * 0.0
    tot, seen = 0.0, 0
    for _ in range(3):
        i = torch.randint(0, n, (m,), device=pred.device); j = torch.randint(0, n, (m,), device=pred.device)
        dy = tgt[i] - tgt[j]; k = dy.abs() > 1e-9
        if bool(k.any()):
            tot = tot + torch.nn.functional.softplus(-(pred[i] - pred[j])[k] * dy[k].sign()).mean(); seen += 1
    return tot / seen if seen else pred.sum() * 0.0


def contrast_loss(pred, tgt, pos):
    """Within-site differences only: any constant added to a site's labels cancels, so this supervises the substitution and not the site."""
    tot, n = 0.0, 0
    for p in np.unique(pos):
        idx = torch.as_tensor(np.where(pos == p)[0], device=pred.device)
        if len(idx) < 3: continue
        dp = pred[idx][:, None] - pred[idx][None, :]
        dy = tgt[idx][:, None] - tgt[idx][None, :]
        iu = torch.triu_indices(len(idx), len(idx), 1, device=pred.device)
        tot = tot + ((dp - dy)[iu[0], iu[1]] ** 2).mean(); n += 1
    return tot / n if n else pred.sum() * 0.0


BUDGET = int(os.environ.get("AAKG_BUDGET", "0"))       # 0 keeps every training label
SITES = int(os.environ.get("AAKG_SITES", "0"))         # 0 keeps every position
_RNG = np.random.default_rng(11)


def subsample(tr, pos, budget, sites):
    """Nested support subsample, optionally capped to a number of positions.

    budget caps the labels and sites caps the distinct positions they come from, so the two effects can be separated:
    a small budget over many positions is a different experiment from the same budget over few.
    """
    if budget <= 0 and sites <= 0:
        return tr
    idx = tr.numpy()
    if sites > 0:
        uniq = np.unique(pos[idx])
        if len(uniq) > sites:
            keep_sites = _RNG.choice(uniq, size=sites, replace=False)
            idx = idx[np.isin(pos[idx], keep_sites)]
    if budget > 0 and len(idx) > budget:
        idx = _RNG.choice(idx, size=budget, replace=False)
    return torch.as_tensor(np.sort(idx))


def _per_position_rotations(z, pos, seed=99):
    """One random orthogonal transform per position, shared by every substitution at that position.

    This keeps every distance *within* a position and every vector norm, and changes only the alignment of the response coordinates
    *between* positions. So if the factored term's gain survives it, the gain comes from ordering substitutions at a position; if it
    collapses, the gain depends on a coordinate frame shared across positions.
    """
    g = torch.Generator().manual_seed(seed)
    out = z.clone()
    d_ = z.shape[1]
    for q in np.unique(pos):
        idx = torch.as_tensor(np.where(pos == q)[0], device=z.device)
        if len(idx) < 2:
            continue
        # build the rotation on the host: a CPU generator cannot drive a device tensor
        A = torch.randn(d_, d_, generator=g)
        Q, _ = torch.linalg.qr(A)
        out[idx] = z[idx] @ Q.to(z.device, z.dtype)
    return out


def solve_base(blocks, ys, lam):
    """K_0 alone: the base blocks with no learned term, same normaliser and same ridge handling as `solve`."""
    den = len(blocks)
    G = sum(bb[0] for bb in blocks) / den
    Gq = sum(bb[1] for bb in blocks) / den
    yz = (ys - ys.mean()) / (ys.std() + 1e-12)
    eye = torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
    jit = 0.0
    for _ in range(8):
        reg = G + (lam + jit) * eye
        try:
            L = torch.linalg.cholesky(reg)
            al = torch.cholesky_solve(yz[:, None].to(DEV), L).ravel()
            return Gq @ al
        except Exception:
            jit = (1e-6 if jit == 0 else jit * 10.0)
    return Gq @ torch.zeros(G.shape[0], device=DEV, dtype=G.dtype)


def solve(z_s, z_q, blocks, ys, lam):
    # `blocks` is a list of (support gram, query gram) pairs, one per base block. Passing two such pairs positionally
    # made the support gram of one block pair with the support gram of the next, which is what the size check caught.
    parts = [(bb[0], bb[1]) for bb in blocks]
    za, zq = std_t(z_s, z_q)
    parts.append((gauss(za, za, z_s.shape[1]) * ETA, gauss(zq, za, z_s.shape[1]) * ETA))
    den = len(blocks) + ETA
    sizes = [tuple(p[0].shape) for p in parts]
    if len({s_[0] for s_ in sizes}) != 1:
        raise RuntimeError(f"block sizes differ: {sizes} | support {tuple(z_s.shape)} query {tuple(z_q.shape)}")
    G = sum(p[0] for p in parts) / den; Gq = sum(p[1] for p in parts) / den
    yz = (ys - ys.mean()) / (ys.std() + 1e-12)
    # a sum of Gaussian kernels is positive semi-definite, not definite, and an early-episode representation can make it
    # numerically rank-deficient; jitter until the factorisation succeeds rather than losing the whole shard to one fold
    eye = torch.eye(G.shape[0], device=G.device, dtype=G.dtype)
    jit = 0.0
    for _ in range(8):
        reg = G + (lam + jit) * eye
        try:
            L = torch.linalg.cholesky(reg)
            al = torch.cholesky_solve(yz[:, None].to(DEV), L).ravel()
            return Gq @ al
        except Exception:
            jit = (1e-6 if jit == 0 else jit * 10.0)
    return Gq @ torch.zeros(G.shape[0], device=DEV, dtype=G.dtype)


def main():
    off = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    cnt = int(sys.argv[2]) if len(sys.argv) > 2 else 40
    epochs = int(sys.argv[3]) if len(sys.argv) > 3 else 10
    ref = pd.read_csv(REF).set_index("DMS_id")
    names = sorted(p.stem for p in SITE.glob("*") if (p / "features.pt").is_file())
    tr_names = names[off:off + cnt]
    ev_names = names[(off + cnt) % max(len(names) - 40, 1):][:40]
    print(f"env-sub 2x2: {len(tr_names)} source, {len(ev_names)} eval | dim {DIM} eta {ETA}", flush=True)
    data = [(a, load(a)) for a in tr_names]
    data = [(a, d) for a, d in data if d is not None]
    print(f"  usable {len(data)}", flush=True)
    d_in = data[0][1]["ctx"].shape[1]
    rows, sel_rows = [], []
    only = os.environ.get("AAKG_REPS", "").strip()
    reps = tuple(x for x in only.split(",") if x) if only else ("none", "ordinary", "mlp", "bigmlp", "envsub", "envsub_rot", "mlp_rot", "ordinary_rot")
    for rep in reps:
        for sup in ("query", "query+contrast"):
            torch.manual_seed(7)
            if rep == "none":
                # K_0 alone: no learned block at all, so the two learned arms can be compared against the real base
                pass
            else:
                if rep.startswith("ordinary"):
                    net = Ordinary(d_in, DIM).to(DEV)
                elif rep.startswith("bigmlp"):
                    # must precede the "mlp" test: "bigmlp" does not start with "mlp" and was silently falling through
                    # to EnvSub, which is why the two arms printed identical numbers
                    net = BigMLP(d_in, DIM).to(DEV)
                elif rep.startswith("mlp"):
                    net = MatchingMLP(d_in, DIM).to(DEV)
                else:
                    net = EnvSub(d_in, DIM).to(DEV)
            opt = torch.optim.Adam(net.parameters(), lr=1e-3) if rep != "none" else None
            rng = np.random.default_rng(0)
            for ep in (range(epochs) if rep != "none" else []):
                tot, n = 0.0, 0
                for _, d in data:
                    ctx, y, pos = d["ctx"].to(DEV), d["y"].to(DEV), d["pos"]
                    wa, wb = d["wa"].to(DEV), d["wb"].to(DEV)
                    us = np.unique(pos)
                    perm = rng.permutation(us); half = max(2, len(perm)//2)
                    ss, qs = set(perm[:half].tolist()), set(perm[half:].tolist())
                    si = torch.as_tensor([i for i, p in enumerate(pos) if p in ss])
                    qi = torch.as_tensor([i for i, p in enumerate(pos) if p in qs])
                    if len(si) < 60 or len(qi) < 60: continue
                    z = net(ctx, wa, wb)
                    bs = []
                    for key in (("main", "evo", "seq", "struct") if "struct" in d else ("main", "evo", "seq")):
                        b = d[key].to(DEV); aa_, bb_ = std_t(b[si], b[qi])
                        bs.append((gauss(aa_, aa_, b.shape[1]), gauss(bb_, aa_, b.shape[1])))
                    pred = solve(z[si], z[qi], bs, y[si], LAM)
                    loss = rank_loss(pred, y[qi])
                    if sup == "query+contrast":
                        cl = contrast_loss(pred, y[qi], pos[qi.numpy()])
                        if ep == 0 and n == 0:
                            ngroups = sum(1 for q in np.unique(pos[qi.numpy()]) if (pos[qi.numpy()] == q).sum() >= 3)
                            print(f"    contrast first: {float(cl):.6f} groups>=3 {ngroups} "
                                  f"of {len(np.unique(pos[qi.numpy()]))} pred {tuple(pred.shape)}", flush=True)
                        loss = loss + 0.5 * cl
                    opt.zero_grad(); loss.backward(); opt.step()
                    tot += float(loss); n += 1
            if rep == "none":
                print(f"  [{rep}/{sup}] no training, base only", flush=True)
            else:
                print(f"  [{rep}/{sup}] final loss {tot/max(n,1):.4f}", flush=True)
            # evaluate on held-out assays
            for a in ev_names:
                d = load(a)
                if d is None: continue
                ctx, y, wa, wb = d["ctx"].to(DEV), d["y"].to(DEV), d["wa"].to(DEV), d["wb"].to(DEV)
                M, E, S = d["main"].to(DEV), d["evo"].to(DEV), d["seq"].to(DEV)
                T = d["struct"].to(DEV) if "struct" in d else None
                if rep == "none":
                    z = None
                else:
                    with torch.no_grad():
                        z = net(ctx, wa, wb)
                    if rep.endswith("_rot"):
                        z = _per_position_rotations(z, d["pos"])
                for sch, fold in d["schemes"].items():
                    for f in range(5):
                        tr = torch.as_tensor(np.where(fold != f)[0]); te = torch.as_tensor(np.where(fold == f)[0])
                        tr = subsample(tr, d["pos"], BUDGET, SITES)
                        if len(tr) < 60 or len(te) < 20: continue
                        bs = []
                        for b in (M, E):
                            aa_, bb_ = std_t(b[tr], b[te])
                            bs.append((gauss(aa_, aa_, b.shape[1]), gauss(bb_, aa_, b.shape[1])))
                        pred = (solve_base(bs, y[tr], LAM) if z is None else solve(z[tr], z[te], bs, y[tr], LAM))
                        from scipy.stats import spearmanr
                        r = spearmanr(pred.detach().cpu().numpy(), y[te].detach().cpu().numpy()).correlation
                        if np.isfinite(r):
                            rows.append({"assay": a, "sch": sch, "rep": rep, "sup": sup, "r": float(r)})
                            if sch == "fold_random_5" and f == 0:
                                pv = pred.detach().cpu().numpy(); tv = y[te].detach().cpu().numpy()
                                for bb in range(0, len(pv), 512):
                                    sl = slice(bb, bb + 512)
                                    sel_rows.append({"assay": a, "rep": rep, "sup": sup,
                                                     "p": pv[sl].tolist(), "t": tv[sl].tolist(),
                                                     "pos": d["pos"][te.numpy()][sl].tolist()})
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"envsub_{off}.csv", index=False)
    if sel_rows:
        pd.DataFrame(sel_rows).to_csv(OUT / f"sel_{off}.csv", index=False)
    print(f"rows {len(df)} | assays {df.assay.nunique() if len(df) else 0}", flush=True)
    for (rep, sup), g in df.groupby(["rep", "sup"]):
        per = g.groupby("assay")["r"].mean()
        # the official metric: per-assay Spearman, mean over schemes, then within UniProt and category, then over categories
        by_sch = g.groupby(["assay", "sch"])["r"].mean().reset_index()
        agg = by_sch.groupby("assay")["r"].mean().to_frame("v").join(
            ref[["UniProt_ID", "coarse_selection_type"]]).dropna()
        off = (agg.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean()
                  .groupby(level=1).mean().mean()) if not agg.empty else float("nan")
        print(f"  ES {rep:9s} {sup:14s} mean {per.mean():.6f} | official {off:.6f} ({per.shape[0]})", flush=True)
    print("ENVSUB_DONE", flush=True)


if __name__ == "__main__":
    main()
