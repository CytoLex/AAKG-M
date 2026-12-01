"""MSA x identity grid on AMK, plus the shrinkage and fixed-condition controls.

The nine-dimension side block is one LLR plus eight MSA statistics. This runs the four-way design -- MSA present or
zeroed, identity terms present or not -- holding everything else fixed, so "what does MSA contribute, what do the
identity terms contribute, and do they substitute for each other" is answered on the panel rather than assumed.

Two implementation choices, both as specified:
  * dropping the MSA dimensions keeps the nine-dimension slot and the original length scale; only columns 1..8 are
    zeroed after standardisation, so nothing else about the metric changes;
  * lambda comes from the stored inner-CV selection, so the comparison is not confounded by a different regularisation
    budget. A re-selection check follows separately.

Usage: python3 msa_identity_grid.py <kernel_readout_dir> [n_assays]
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reimplement_fit as _rf  # noqa: E402

# the feature and side caches live in the full-panel kernel project, which is not the parent of the fit directory
BASE = Path(os.environ.get(
    "AAKG_KERNEL_BASE",
    "/inspire/ssd/project/scientific-evidence-protocol/"
    "tangkezheng-253108540239/cytolex-kernel-full217-20261003-v1"))
_rf.BASE = BASE
_rf.FEAT = BASE / "features" / "esmc"
_rf.SIDE = BASE / "side"
load_main, load_side, transform = _rf.load_main, _rf.load_side, _rf.transform

BUNDLE = Path(os.environ.get(
    "AAKG_BUNDLE", "/inspire/ssd/project/scientific-evidence-protocol/"
                    "tangkezheng-253108540239/cytolex-aakg-ablation-1103-v1/data/oof_bundle.csv.gz"))

REF_CSV = Path(os.environ.get(
    "AAKG_REF", "/inspire/ssd/project/scientific-evidence-protocol/"
                 "tangkezheng-253108540239/cytolex-aakg-ablation-1103-v1/ref_slim.csv"))
TARGETS = {}
OUT_JSON = Path("/tmp/msa_identity_grid.json")
OUT_UNITS = Path("/tmp/msa_identity_units.csv")
GRID = {"A00": (False, False, False), "A01": (False, True, True),
        "A10": (True, False, False), "A11": (True, True, True)}
SHRINK = {"shrink_a0.00": 0.0, "shrink_a0.25": 0.25, "shrink_a0.50": 0.5,
          "shrink_a0.75": 0.75, "shrink_a1.00": 1.0}


def blocks(left, right):
    """The two RBF blocks and the two identity indicators, computed once and reused by every configuration."""
    out = {}
    for key in ("main", "side"):
        x, y = left[key], right[key]
        d = (x.square().sum(1)[:, None] + y.square().sum(1)[None, :] - 2 * x @ y.T).clamp_min(0)
        out[key] = torch.exp(-0.5 * d / x.shape[1])
    out["side_no_msa"] = None
    x, y = left["side"], right["side"]
    # mask on the feature axis only, so it broadcasts whether or not left and right have the same row count
    m = torch.zeros(1, x.shape[1], dtype=x.dtype)
    m[0, 0] = 1.0
    x2, y2 = x * m, y * m
    d = (x2.square().sum(1)[:, None] + y2.square().sum(1)[None, :] - 2 * x2 @ y2.T).clamp_min(0)
    out["side_no_msa"] = torch.exp(-0.5 * d / x.shape[1])
    out["wt"] = (left["wt"][:, None] == right["wt"][None, :]).to(out["main"].dtype)
    out["mut"] = (left["mut"][:, None] == right["mut"][None, :]).to(out["main"].dtype)
    return out


def assemble(b, use_msa, use_wt, use_mut, shrink_a=None):
    side = b["side"] if use_msa else b["side_no_msa"]
    k = b["main"] + side
    if use_wt:
        k = k + b["wt"]
    if shrink_a is None:
        if use_mut:
            k = k + b["mut"]
    else:
        # the variant-identity term is a diagonal on the train block; on a test-by-train block the two variant
        # sets are disjoint, so it contributes nothing and must not be broadcast
        k = k + (1.0 - shrink_a) * b["mut"]
        if b["mut"].shape[0] == b["mut"].shape[1]:
            k = k + shrink_a * torch.eye(b["mut"].shape[0], dtype=k.dtype)
    return k / 4.0


def solve(K, y, lam):
    A = K + lam * torch.eye(K.shape[0], dtype=K.dtype)
    try:
        return torch.cholesky_solve(y.reshape(-1, 1), torch.linalg.cholesky(A)).ravel()
    except Exception:
        return torch.linalg.lstsq(A, y.reshape(-1, 1)).solution.ravel()


def spearman(pred, target):
    if len(target) < 20 or len(np.unique(target.numpy())) < 3:
        return np.nan
    return float(pd.Series(pred.numpy()).corr(pd.Series(target.numpy()), method="spearman"))


def run_assay(args):
    """All folds and all configurations for one assay. Each worker owns one assay, so there is no shared state."""
    readout_str, assay = args
    readout = Path(readout_str)
    torch.set_num_threads(1)
    rows = []
    try:
        side_raw = load_side(assay)
        data = {"main": load_main(assay), "side": side_raw["side"].double(),
                "wt": side_raw["wt"], "mut": side_raw["mut"]}
        keys = [str(x) for x in side_raw["mutants"]]
    except Exception as e:
        return [], f"{assay}: load {type(e).__name__}"
    ymap = TARGETS.get(assay, {})
    if not ymap:
        return [], f"{assay}: no targets in bundle"
    for fold_dir in sorted(readout.joinpath(assay).glob("*/fold*")):
        if not fold_dir.is_dir():
            continue
        try:
            model = torch.load(fold_dir / "model.pt", map_location="cpu", weights_only=False)
            summary = json.loads((fold_dir / "summary.json").read_text())
            lam = float(torch.load(fold_dir / "inner_selection.pt", map_location="cpu",
                                   weights_only=False).get("selected_lambda", 1e-4))
            tr = torch.as_tensor(model["train_indices"], dtype=torch.long)
            te = torch.as_tensor(model["test_indices"], dtype=torch.long)
            scheme_name = summary.get("scheme") or fold_dir.parent.name
            yv = torch.tensor([ymap.get((scheme_name, keys[i]), float("nan")) for i in range(len(keys))],
                              dtype=torch.float64)
            if not torch.isfinite(yv[tr]).all() or not torch.isfinite(yv[te]).all():
                _have = sum(1 for i in range(len(keys)) if (scheme_name, keys[i]) in ymap)
                raise RuntimeError(f"targets missing ({_have}/{len(keys)} matched); "
                                   f"keys {keys[:2]} vs ymap {list(ymap)[:2]}")
            st = model["transforms"]
            full = {k: (transform(data[k], st[k]) if k in ("main", "side") else data[k])
                    for k in ("main", "side", "wt", "mut")}
            tgt = yv[tr]
            mu, sd = float(tgt.mean()), float(tgt.std())
            yn = (tgt - mu) / (sd if sd > 1e-9 else 1.0)
            llr_tr, llr_te = full["side"][tr, 0], full["side"][te, 0]
            c = llr_tr - llr_tr.mean()
            den = float(c.square().sum())
            acoef = float((c * (yn - yn.mean())).sum() / den) if den > 0 else 0.0
            bcoef = float(yn.mean())
            y_res = yn - (bcoef + acoef * c)
            m_res = bcoef + acoef * (llr_te - llr_tr.mean())
            B_tt = blocks({k: full[k][tr] for k in full}, {k: full[k][tr] for k in full})
            B_te = blocks({k: full[k][te] for k in full}, {k: full[k][tr] for k in full})
            tgt_te = yv[te]
            for name, (use_msa, use_wt, use_mut) in GRID.items():
                alpha = solve(assemble(B_tt, use_msa, use_wt, use_mut), y_res, lam)
                pred = ((assemble(B_te, use_msa, use_wt, use_mut) @ alpha) + m_res) * sd + mu
                r = spearman(pred, tgt_te)
                if np.isfinite(r):
                    rows.append({"assay": assay, "scheme": summary.get("scheme"), "config": name, "r": r})
            for name, av in SHRINK.items():
                alpha = solve(assemble(B_tt, True, True, False, shrink_a=av), y_res, lam)
                pred = ((assemble(B_te, True, True, False, shrink_a=av) @ alpha) + m_res) * sd + mu
                r = spearman(pred, tgt_te)
                if np.isfinite(r):
                    rows.append({"assay": assay, "scheme": summary.get("scheme"), "config": name, "r": r})
        except Exception as e:
            return rows, f"{assay}/{fold_dir.name}: {type(e).__name__} {str(e)[:70]}"
    return rows, None


def main():
    readout = Path(sys.argv[1])
    n_assay = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    ref = pd.read_csv(REF_CSV).set_index("DMS_id")
    assays = sorted(d.name for d in readout.iterdir()
                    if d.is_dir() and (any(d.glob("*/fold0")) or (d / "fold0").is_dir()))
    if n_assay:
        assays = assays[:n_assay]
    global TARGETS
    TARGETS = {}
    bd = pd.read_csv(BUNDLE, usecols=["assay", "scheme", "variant_id", "target"])
    for (a_, sc_), g in bd.groupby(["assay", "scheme"]):
        TARGETS.setdefault(a_, {}).update(zip(zip([sc_] * len(g), g["variant_id"].astype(str)), g["target"]))
    print(f"targets loaded for {len(TARGETS)} assays", flush=True)
    print(f"kernel base {BASE} features={(_rf.FEAT).is_dir()} side={(_rf.SIDE).is_dir()}", flush=True)
    _probe = assays[0] if assays else None
    if _probe:
        print(f"probe {_probe}: feat files {len(list(_rf.FEAT.glob(_probe + '/block_*.pt'))) if _rf.FEAT.is_dir() else 0}"
              f" side {(_rf.SIDE / (str(_probe) + '.pt')).exists()}", flush=True)
    print(f"assays {len(assays)} | configs {list(GRID)} + shrink", flush=True)
    workers = int(os.environ.get("AAKG_WORKERS", os.cpu_count() or 4))
    print(f"workers {workers}", flush=True)
    from multiprocessing import Pool
    rows, done = [], 0
    with Pool(workers) as pool:
        for r, err in pool.imap_unordered(run_assay, [(str(readout), a) for a in assays]):
            rows.extend(r)
            done += 1
            if err:
                print("  " + err, flush=True)
            if done % 25 == 0:
                print(f"  {done}/{len(assays)}", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT_UNITS, index=False)
    out = {}
    for cfg, g in df.groupby("config"):
        per = g.groupby("assay")["r"].mean()
        d = per.to_frame("v").join(ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna()
        out[cfg] = float(d.groupby(["UniProt_ID", "coarse_selection_type"])["v"].mean()
                         .groupby(level=1).mean().mean())
    for k in sorted(out, key=lambda x: -out[x]):
        print(f"  {k:14s} {out[k]:.6f}", flush=True)
    OUT_JSON.write_text(json.dumps(out, indent=2))
    print("GRID DONE", flush=True)


if __name__ == "__main__":
    main()
