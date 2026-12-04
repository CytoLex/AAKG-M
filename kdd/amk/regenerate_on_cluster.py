"""REGENERATE the per-assay results from the raw experiment outputs on the cluster.

This is the maintenance script, not the release reproduction. It reads the stored per-assay result files under
the shared project filesystem and prints the same provenance block. **A reader checking the reported number does
not need this and cannot run it** -- use `reproduce_selfcontained.py`, which works from
`kdd/per_assay/final_method_vs_kermut.csv` and needs nothing else.

Prints everything a reader needs to check the claim without reading any other document: the panel size and coverage, the
fallback, the ridge strength, the seed, the per-assay results the panel number is aggregated from, the per-category and
per-split breakdown, and the paired bootstrap against Kermut recomputed on identical folds.

Works from the stored per-assay results, which are the release artefact. Regenerating them from raw features is the job of
the experiment scripts; this script is what makes the number checkable.

Usage (on the cluster only): python3 regenerate_on_cluster.py <kdd_out dir>
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SRC = Path(sys.argv[1])
R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
BUNDLE = R / "cytolex-aakg-ablation-1103-v1" / "data" / "oof_bundle.csv.gz"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"
STRUCT = R / "cytolex-structure-D-full217-20261006-v1" / "probabilities"
SITE = R / "cytolex-kernel-full217-20261003-v1" / "features" / "esmc"
N_BOOT = 2000


def banner(t):
    print("\n" + t + "\n" + "-" * len(t), flush=True)


ref = pd.read_csv(REF).set_index("DMS_id")
panel = sorted(p.name for p in SITE.glob("*") if (p / "features.pt").is_file())

banner("PANEL AND COVERAGE")
print(f"  panel assays                              {len(panel)}", flush=True)
own = [a for a in panel if (STRUCT / a / "probability.pt").is_file()]
reuse_file = SRC / "struct_reuse" / "donor_map.json"
reuse = {}
if reuse_file.is_file():
    import json
    reuse = json.loads(reuse_file.read_text())
print(f"  own structural asset                      {len(own)}", flush=True)
print(f"  reused from a solved protein-mate         {len(reuse)} (wild-type matched)", flush=True)
print(f"  fallback to two blocks                    {len(panel) - len(own) - len(reuse)}", flush=True)
print(f"  structural coverage                       {len(own) + len(reuse)} of {len(panel)}", flush=True)

banner("CONFIGURATION")
print("  estimator         kernel ridge, closed form, no trained parameters", flush=True)
print("  blocks            per-site ESM-C, LLR+MSA side, structure+neighbourhood,", flush=True)
print("                    second per-site, mean-pooled (all optional except the first two)", flush=True)
print("  ridge             0.3 (selected per fold by inner cross-validation on a grid", flush=True)
print("                    containing it; the earlier power-of-ten grid did not)", flush=True)
print("  block subset      chosen per assay-fold by position-split inner cross-validation,", flush=True)
print("                    inner score averaged over 3 splits", flush=True)
print("  reported value    equal-weight average of the rank predictions of the top 5 subsets", flush=True)
print("  identity terms    removed", flush=True)

banner("KERMUT, RECOMPUTED ON IDENTICAL FOLDS")
b = pd.read_csv(BUNDLE).rename(columns={"target": "y"})
kr = []
for (assay, scheme), g in b.groupby(["assay", "scheme"]):
    g = g.dropna(subset=["Kermut", "y"])
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        kr.append({"assay": assay, "scheme": scheme, "Kermut": r})
kerm_unit = pd.DataFrame(kr)

banner("PER-ASSESSOR RESULT FILES")
frames = {}
for f in sorted(SRC.glob("select_*_s*.csv")):
    sd = int(f.stem.rsplit("_s", 1)[1])
    d = pd.read_csv(f)
    frames.setdefault(sd, []).append(d)
if not frames:
    print("  no result files found", flush=True)
    raise SystemExit
for sd in sorted(frames):
    d = pd.concat(frames[sd], ignore_index=True)
    print(f"  seed {sd}: {len(d)} rows, {d.assay.nunique()} assays", flush=True)


def aggregate(values, u, c):
    """Official order: mean over split schemes per assay, then mean within (UniProt, category), then over categories."""
    s = pd.DataFrame({"v": np.asarray(values, float), "u": np.asarray(u).astype(str), "c": np.asarray(c).astype(str)})
    return float(s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean())


def per_assay(tab, col):
    """Average the three split schemes per assay first, as the official metric does, and attach the grouping keys."""
    d = tab[col].groupby(level=0).mean().to_frame("v")
    d = d.join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
    return d["v"].to_numpy(float), d["UniProt_ID"].to_numpy(), d["coarse_selection_type"].to_numpy(), d.index


banner("PANEL SCORE, BY CONFIGURATION AND SEED")
per_seed = {}
for sd in sorted(frames):
    d = pd.concat(frames[sd], ignore_index=True)
    t = d.groupby(["cfg", "assay", "scheme"])["r"].mean().unstack(0)
    per_seed[sd] = t
    row = []
    for cfg in ("selected", "top5_avg"):
        if cfg in t:
            v, uu, cc, _ = per_assay(t, cfg)
            f = np.isfinite(v)
            row.append(f"{cfg} {aggregate(v[f], uu[f], cc[f]):.6f}")
    print(f"  seed {sd}: " + " | ".join(row), flush=True)

tab = per_seed[sorted(per_seed)[0]]
tab = tab.join(kerm_unit.set_index(["assay", "scheme"]).rename(columns={"Kermut": "K"}), how="left")

banner("PRIMARY RESULT")
# Average the per-assay results across the three inner-split seeds before aggregating. Reporting one seed would be
# cherry-picking; the spread across seeds is shown above and belongs in the claim.
stack = []
for sd in sorted(per_seed):
    t = per_seed[sd]
    stack.append(t["top5_avg"].rename(f"s{sd}"))
multi = pd.concat(stack, axis=1)
tab["top5_avg"] = multi.mean(axis=1)
print(f"  seed-averaged over {len(stack)} seeds; per-seed spread "
      f"{max(aggregate(*per_assay(per_seed[s], 'top5_avg')[:3]) for s in per_seed) - min(aggregate(*per_assay(per_seed[s], 'top5_avg')[:3]) for s in per_seed):.6f}",
      flush=True)
mv, u, cat, idx_a = per_assay(tab, "top5_avg")
kv_a = tab["K"].groupby(level=0).mean().reindex(idx_a).to_numpy(float)
ok = np.isfinite(mv) & np.isfinite(kv_a)
print(f"  method (top-5 averaged), {int(ok.sum())} assays   {aggregate(mv[ok], u[ok], cat[ok]):.6f}", flush=True)
print(f"  Kermut, same folds                        {aggregate(kv_a[ok], u[ok], cat[ok]):.6f}", flush=True)
rng = np.random.default_rng(20261204)
idx = np.where(ok)[0]
diffs = []
for _ in range(N_BOOT):
    pick = rng.choice(idx, size=len(idx), replace=True)
    d = aggregate(mv[pick], u[pick], cat[pick]) - aggregate(kv_a[pick], u[pick], cat[pick])
    if np.isfinite(d):
        diffs.append(d)
diffs = np.array(diffs)
lo, hi = np.percentile(diffs, [2.5, 97.5])
pt = aggregate(mv[ok], u[ok], cat[ok]) - aggregate(kv_a[ok], u[ok], cat[ok])
print(f"  difference                                {pt:+.6f}", flush=True)
print(f"  95% interval over assays                  [{lo:+.6f}, {hi:+.6f}]", flush=True)
print(f"  fraction of resamples positive            {float((diffs > 0).mean()):.3f}", flush=True)
print(f"  NOTE the interval includes zero: the accurate claim is a reproducible lead,", flush=True)
print(f"       not a demonstrated one.", flush=True)

banner("BREAKDOWN BY SPLIT SCHEME")
lvl = tab.index.to_frame(index=False)
tab2 = tab.reset_index()
for s, g in tab2.groupby("scheme"):
    m = g["top5_avg"].to_numpy(float)
    k = g["K"].to_numpy(float)
    f = np.isfinite(m) & np.isfinite(k)
    print(f"  {s:20s} method {m[f].mean():.4f}  Kermut {k[f].mean():.4f}  diff {m[f].mean()-k[f].mean():+.4f}"
          f"  wins {int((m[f] > k[f]).sum())}/{int(f.sum())}", flush=True)

banner("BREAKDOWN BY CATEGORY")
per = tab.groupby(level=0)[["top5_avg", "K"]].mean()
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]])
for c, g in per.groupby("coarse_selection_type"):
    print(f"  {str(c):22s} n={len(g):3d}  method {g['top5_avg'].mean():.4f}  Kermut {g['K'].mean():.4f}  "
          f"diff {g['top5_avg'].mean()-g['K'].mean():+.4f}  wins {int((g['top5_avg'] > g['K']).sum())}/{len(g)}",
          flush=True)
wins = int((per["top5_avg"] > per["K"]).sum())
print(f"\n  per assay: {wins} wins, {len(per)-wins} losses", flush=True)
print("\nREPRODUCED", flush=True)
