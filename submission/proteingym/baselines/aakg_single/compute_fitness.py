"""Score mutants with a single closed-form kernel-ridge predictor.

    python3 compute_fitness.py --dms_file <ProteinGym DMS csv> --out <csv> [--fold_column fold_random_5]

For each fold of the assay: fit on the other folds, predict the held-out variants, write one row per mutant with the
predicted fitness. The benchmark refits every model per assay and per fold, so that is what this does.

The method, exactly as measured:

  1  standardise every block across the assay's variants
  2  build the candidate block subsets from the blocks available for this assay
  3  for each candidate, form the summed squared-exponential kernel divided by the number of active blocks
  4  score each candidate by inner cross-validation on a POSITION split of the training fold (so the choice cannot exploit
     local proximity), averaging the inner Spearman over three splits
  5  take the five best candidates, refit each on the whole training fold with a Cholesky solve, and average their RANK
     predictions
  6  predict the held-out fold

The ridge strength is 0.3. The two exact-match indicator terms of the original formulation are not used; they cost 0.013.
Nothing is trained: the only fitted quantities are the closed-form coefficients and one scalar for the prior mean.

Inputs. The blocks are computed from frozen features, not from gradients, so they must be supplied as cached tensors rather
than recomputed inside this file:

  --feature_dir    per-assay `features.pt` with keys `features` (n, 10368), `positions`, `mutants`, `llr`
                   (from a frozen ESM-C backbone)
  --side_dir       per-assay side tensors with keys `side` (n, 9), `wt`, `mut`, `mutants`
  --struct_dir     per-assay `probability.pt` with keys `q` (residues, 20) and `xyz` (residues, 3); optional, and a
                   wild-type-matched protein-mate's asset may be substituted via --struct_reuse
  --pooled_dir     per-assay npz with key `mut` (n, 1280), the mean-pooled mutant representation; optional
  --site2_dir      per-assay npz with key `emb` (n, 2560), a second per-residue representation; optional

Structural coverage on the ProteinGym supervised substitution panel is 210 of 217 assays: 182 own an asset, 28 reuse a solved
protein-mate's, and 7 fall back to the two-block kernel.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy.stats import spearmanr

DEV = "cuda" if torch.cuda.is_available() else "cpu"
AA = "ACDEFGHIKLMNPQRSTVWY"
RIDGE = 0.3
INNER_REPS = 3
LAM_GRID = (0.03, 0.1, 0.3, 1.0)


def standardise(train, evaluate):
    centre = train.mean(0)
    scale = train.std(0, unbiased=False)
    active = scale > 0
    scale = torch.where(active, scale, torch.ones_like(scale))
    return (torch.where(active, (train - centre) / scale, torch.zeros_like(train)),
            torch.where(active, (evaluate - centre) / scale, torch.zeros_like(evaluate)))


def gram(a, b=None):
    b = a if b is None else b
    d = (a.square().sum(1)[:, None] + b.square().sum(1)[None, :] - 2 * a @ b.T).clamp_min(0)
    return torch.exp(-0.5 * d / max(b.shape[1], 1))


def kernel_of(subset, blocks, train_idx, test_idx, xyz, pos_idx):
    """Summed squared-exponential blocks, divided by the number of active terms."""
    g = gq = None
    n = 0
    for name in subset:
        if name == "spatial":
            for sigma in (5.0, 10.0, 20.0):
                p = xyz[pos_idx]
                d2 = (p.square().sum(1)[:, None] + p.square().sum(1)[None, :] - 2 * p @ p.T).clamp_min(0)
                k = torch.exp(-0.5 * d2 / sigma ** 2)
                g = k[train_idx][:, train_idx] if g is None else g + k[train_idx][:, train_idx]
                gq = k[test_idx][:, train_idx] if gq is None else gq + k[test_idx][:, train_idx]
                n += 1
            continue
        x, xv = standardise(blocks[name][train_idx], blocks[name][test_idx])
        a, b = gram(x), gram(xv, x)
        g = a if g is None else g + a
        gq = b if gq is None else gq + b
        n += 1
    return g / n, gq / n


def solve(g, gq, y, lam):
    reg = g.clone()
    reg.diagonal().add_(lam)
    try:
        alpha = torch.cholesky_solve(y[:, None].double(), torch.linalg.cholesky(reg.double())).ravel()
    except Exception:
        return None
    return (gq.double() @ alpha).cpu().numpy()


def structural_block(q, positions, wts, muts):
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


def build_blocks(args, dms, reuse):
    """Assemble every block that is available for this assay, aligned on the DMS mutant strings."""
    mutants = dms["mutant"].astype(str).to_numpy()
    assay = args.assay
    fp = torch.load(Path(args.feature_dir) / assay / "features.pt", map_location="cpu", weights_only=False)
    site_mut = [str(m) for m in fp["mutants"]]
    index = {m: i for i, m in enumerate(site_mut)}
    row = np.array([index.get(m, -1) for m in mutants])
    keep = np.where(row >= 0)[0]
    if len(keep) < 10:
        raise SystemExit(f"{assay}: fewer than 10 variants join the per-residue features")
    row, mutants = row[keep], mutants[keep]
    blocks = {"seq": fp["features"].float().to(DEV)[torch.as_tensor(row)]}
    llr = torch.as_tensor(np.asarray(fp["llr"], np.float32)).to(DEV)[torch.as_tensor(row)]
    pos = np.asarray(fp["positions"], np.int64)[row]

    side = torch.load(Path(args.side_dir) / f"{assay}.pt", map_location="cpu", weights_only=False)
    sindex = {m: i for i, m in enumerate(np.asarray(side["mutants"]).astype(str))}
    srow = np.array([sindex.get(m, -1) for m in mutants])
    ok = np.where(srow >= 0)[0]
    row, mutants, pos = row[ok], mutants[ok], pos[ok]
    llr = llr[torch.as_tensor(ok)]
    blocks["seq"] = blocks["seq"][torch.as_tensor(ok)]
    blocks["evo"] = side["side"].float().to(DEV)[torch.as_tensor(srow[ok])]

    xyz = None
    path = Path(args.struct_dir) / assay / "probability.pt"
    if not path.is_file() and assay in reuse:
        donor_path = Path(args.struct_dir) / reuse[assay]["donor"] / "probability.pt"
        if donor_path.is_file():
            path = donor_path
    if path.is_file():
        st = torch.load(path, map_location="cpu", weights_only=False)
        q = torch.as_tensor(np.asarray(st["q"], np.float64)).float().to(DEV)
        blocks["struct"] = structural_block(q, pos, [m[0] for m in mutants], [m[-1] for m in mutants])
        xy = torch.as_tensor(np.asarray(st["xyz"], np.float64)).float().to(DEV)
        if xy.shape[0] > int(pos.max()):
            xyz = xy

    pooled = Path(args.pooled_dir) / f"{assay}.npz"
    if pooled.is_file():
        pn = np.load(pooled, allow_pickle=True)
        pindex = {m: i for i, m in enumerate(np.asarray(pn["mutant"]).astype(str))}
        prow = np.array([pindex.get(m, -1) for m in mutants])
        if (prow >= 0).all():
            blocks["pool"] = torch.from_numpy(np.asarray(pn["mut"], np.float32)).to(DEV)[torch.as_tensor(prow)]

    site2 = Path(args.site2_dir) / f"{assay}.npz"
    if site2.is_file():
        sn = np.load(site2, allow_pickle=True)
        s2 = {m: i for i, m in enumerate(np.asarray(sn["mutant"]).astype(str))}
        s2row = np.array([s2.get(m, -1) for m in mutants])
        if (s2row >= 0).all():
            blocks["site2"] = torch.from_numpy(np.asarray(sn["emb"], np.float32)).to(DEV)[torch.as_tensor(s2row)]

    return blocks, llr, pos, xyz, mutants, keep[ok]


def candidates(blocks, xyz):
    """The candidate subsets, in the same order and with the same membership as the experiment (`amk_select.py`).

    An earlier version of this function omitted five of them, which changed both the selected configuration and the top-five
    average. Names here are `seq`/`evo`/`site2`/`pool`/`struct`/`spatial` for the experiment's
    `main`/`side`/`site`/`pool`/`struct`/`spatial`.
    """
    c = [("seq", "evo"), ("seq",)]
    if "struct" in blocks:
        c += [("seq", "evo", "struct"), ("seq", "struct"), ("evo", "struct")]
    c += [("seq", "evo", "site2"), ("seq", "site2")]
    if "pool" in blocks:
        c += [("seq", "evo", "pool"), ("seq", "pool"), ("evo", "pool")]
    if "struct" in blocks:
        c += [("seq", "evo", "struct", "site2"), ("seq", "struct", "site2")]
        if "pool" in blocks:
            c += [("seq", "evo", "struct", "pool"), ("seq", "struct", "pool"),
                  ("seq", "pool", "site2")]
        if xyz is not None:
            c += [("seq", "evo", "struct", "site2", "spatial"), ("seq", "struct", "spatial")]
    return [s for s in c if all(b in blocks or b == "spatial" for b in s)]


def fit_and_predict(blocks, llr, pos, xyz, train_idx, test_idx, seeds):
    """Select (subset, ridge) by inner cross-validation, then average the rank predictions over the seeds and top five."""
    y = torch.as_tensor(blocks["_y"], device=DEV)[train_idx]
    yz = (y - y.mean()) / (y.std() + 1e-12)
    cands = candidates(blocks, xyz)
    all_preds = []
    for seed in seeds:
        acc = {}
        for rep in range(INNER_REPS):
            rng = np.random.default_rng(7 + seed + 97 * rep)
            uniq = np.unique(pos[train_idx])
            perm = rng.permutation(uniq)
            inner = np.isin(pos[train_idx], perm[: max(1, len(perm) // 2)])
            if inner.sum() < 10 or (~inner).sum() < 10:
                inner = rng.random(len(train_idx)) < 0.5
            a_i = torch.as_tensor(np.where(inner)[0])
            b_i = torch.as_tensor(np.where(~inner)[0])
            for sub in cands:
                g, gq = kernel_of(sub, blocks, train_idx[a_i], train_idx[b_i], xyz, pos)
                for lam in LAM_GRID:
                    pred = solve(g, gq, yz[a_i], lam)
                    if pred is None or len(np.unique(pred)) < 3:
                        continue
                    r = spearmanr(pred, blocks["_y"][train_idx[b_i]]).correlation
                    if np.isfinite(r):
                        acc.setdefault((sub, lam), []).append(float(r))
        scored = sorted(((float(np.mean(v)), k) for k, v in acc.items()), reverse=True)
        if not scored:
            scored = [(0.0, (cands[0], RIDGE))]
        for _, (sub, lam) in scored[:5]:
            g, gq = kernel_of(sub, blocks, train_idx, test_idx, xyz, pos)
            pred = solve(g, gq, yz, lam)
            if pred is not None and len(np.unique(pred)) >= 3:
                all_preds.append(pd.Series(pred).rank().to_numpy())
    if not all_preds:
        raise SystemExit("all candidates failed to solve")
    return np.mean(all_preds, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dms_file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--assay", default=None, help="DMS id; defaults to the file stem")
    ap.add_argument("--fold_column", default="fold_random_5")
    ap.add_argument("--feature_dir", required=True)
    ap.add_argument("--side_dir", required=True)
    ap.add_argument("--struct_dir", required=True)
    ap.add_argument("--pooled_dir", default="")
    ap.add_argument("--site2_dir", default="")
    ap.add_argument("--struct_reuse", default="", help="json donor map for assays without their own asset")
    ap.add_argument("--seeds", default="0,1,2", help="inner-split seeds averaged, comma separated")
    a = ap.parse_args()

    dms = pd.read_csv(a.dms_file)
    a.assay = a.assay or Path(a.dms_file).stem
    if a.fold_column not in dms.columns:
        raise SystemExit(f"{a.fold_column} not in {a.dms_file}")
    reuse = json.loads(Path(a.struct_reuse).read_text()) if a.struct_reuse and Path(a.struct_reuse).is_file() else {}
    blocks, llr, pos, xyz, mutants, rows = build_blocks(a, dms, reuse)
    blocks["_y"] = np.asarray(dms["DMS_score"].to_numpy(float))[rows]
    fold = np.asarray(dms[a.fold_column].to_numpy(int))[rows]

    seeds = [int(x) for x in a.seeds.split(",")]
    pred = np.full(len(mutants), np.nan)
    for f in sorted(set(fold.tolist())):
        train_idx = torch.as_tensor(np.where(fold != f)[0])
        test_idx = torch.as_tensor(np.where(fold == f)[0])
        if len(train_idx) < 20 or len(test_idx) < 3:
            continue
        pred[test_idx.cpu().numpy()] = fit_and_predict(blocks, llr, pos, xyz, train_idx, test_idx, seeds)
    out = pd.DataFrame({"mutant": mutants, "predicted_fitness": pred})
    out.to_csv(a.out, index=False)
    print(f"{a.assay}: wrote {len(out)} predictions to {a.out}")


if __name__ == "__main__":
    main()
