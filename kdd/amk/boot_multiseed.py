"""How much of the interval is estimation noise, and does averaging seeds help?

The inner-split seed changes which candidates the selection sees and which five it averages. Running the configuration
under three seeds separates two things that the bootstrap interval conflates: variance from the split, and genuine
heterogeneity between assays. Their relative size decides whether more seeds can tighten the lead.

Usage: python3 boot_multiseed.py <kdd_out dir> [n_boot]
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
BUNDLE = R / "cytolex-aakg-ablation-1103-v1" / "data" / "oof_bundle.csv.gz"
REF = R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv"

b = pd.read_csv(BUNDLE).rename(columns={"target": "y"})
ref = pd.read_csv(REF).set_index("DMS_id")
kr = []
for (assay, scheme), g in b.groupby(["assay", "scheme"]):
    g = g.dropna(subset=["Kermut", "y"])
    if len(g) < 10 or len(np.unique(g["Kermut"])) < 3:
        continue
    r = spearmanr(g["Kermut"], g["y"]).correlation
    if np.isfinite(r):
        kr.append({"assay": assay, "r": r})
kerm = pd.DataFrame(kr).groupby("assay")["r"].mean().rename("Kermut")

# Each file holds one shard, so a seed's full panel is the concatenation of its four shards. Concatenating file-wise
# instead leaves every assay NaN outside its own shard, which silently produces meaningless aggregates.
seeds = []
seed_ids = sorted({int(f.stem.rsplit("_s", 1)[1]) for f in SRC.glob("select_*_s*.csv")})
for sd in seed_ids:
    files = sorted(SRC.glob(f"select_*_s{sd}.csv"))
    if not files:
        continue
    d = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
    per = d[d.cfg == "top5_avg"].groupby("assay")["r"].mean()
    seeds.append((f"seed{sd}", per))
    print(f"  seed {sd}: {len(files)} shard files, {len(per)} assays", flush=True)
if len(seeds) < 2:
    print("need at least two seeds", flush=True)
    raise SystemExit
tab = pd.concat([s.rename(n) for n, s in seeds], axis=1).join(kerm, how="inner")
tab = tab.join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
print(f"assays {len(tab)}", flush=True)


def agg(v, u, c):
    s = pd.DataFrame({"v": np.asarray(v, float), "u": np.asarray(u).astype(str), "c": np.asarray(c).astype(str)})
    return float(s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean())


u = tab["UniProt_ID"].astype(str).to_numpy()
cat = tab["coarse_selection_type"].astype(str).to_numpy()
scols = [n for n, _ in seeds]
print("per-seed aggregate:", flush=True)
vals = []
for c in scols:
    v = tab[c].to_numpy(float)
    vals.append(agg(v, u, cat))
    print(f"  {c:24s} {vals[-1]:.6f}", flush=True)
print(f"  spread across seeds: {max(vals) - min(vals):.6f}", flush=True)
print(f"  Kermut              {agg(tab['Kermut'].to_numpy(float), u, cat):.6f}", flush=True)

# per-assay seed spread against the per-assay spread against Kermut
seed_sd = tab[scols].std(axis=1)
kerm_diff = (tab[scols].mean(axis=1) - tab["Kermut"])
print(f"\nper-assay sd across seeds: mean {seed_sd.mean():.6f} | median {seed_sd.median():.6f}", flush=True)
print(f"per-assay sd against Kermut: mean {kerm_diff.std():.6f}", flush=True)
print("  -> if the seed sd is far smaller, the interval reflects between-assay heterogeneity, not the split", flush=True)

avg = tab[scols].mean(axis=1)
rng = np.random.default_rng(20261205)
idx = np.arange(len(tab))
for label, series in (("seed averaged", avg), ("seed 0", tab[scols[0]])):
    a = series.to_numpy(float)
    k = tab["Kermut"].to_numpy(float)
    diffs = []
    for _ in range(N_BOOT):
        pick = rng.choice(idx, size=len(idx), replace=True)
        d = agg(a[pick], u[pick], cat[pick]) - agg(k[pick], u[pick], cat[pick])
        if np.isfinite(d):
            diffs.append(d)
    diffs = np.array(diffs)
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    pt = agg(a, u, cat) - agg(k, u, cat)
    print(f"  {label:14s} - Kermut: {pt:+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  P(>0) {float((diffs > 0).mean()):.3f}",
          flush=True)
print("MULTISEED_DONE", flush=True)
