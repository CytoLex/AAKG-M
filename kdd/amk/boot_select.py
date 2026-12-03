"""Bootstrap the block-selection result: against the fixed all-blocks model and against Kermut."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

SRC = Path(sys.argv[1])
N_BOOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1000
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

parts = pd.concat([pd.read_csv(p) for p in sorted(SRC.glob("select_*.csv"))], ignore_index=True)
per = parts.groupby(["cfg", "assay"])["r"].mean().unstack(0).join(kerm, how="left")
per = per.join(ref[["UniProt_ID", "coarse_selection_type"]]).dropna(subset=["UniProt_ID"])
print(f"assays {len(per)} | columns {[c for c in per.columns if c not in ('UniProt_ID','coarse_selection_type')]}",
      flush=True)


def agg(v, u, c):
    s = pd.DataFrame({"v": np.asarray(v, float), "u": np.asarray(u).astype(str), "c": np.asarray(c).astype(str)})
    return float(s.groupby(["u", "c"])["v"].mean().groupby(level=1).mean().mean())


u = per["UniProt_ID"].astype(str).to_numpy()
cat = per["coarse_selection_type"].astype(str).to_numpy()
for c in ("two", "all", "selected", "top3_avg", "top5_avg", "allcand_avg", "Kermut"):
    if c in per:
        m = per[c].to_numpy(float)
        ok = np.isfinite(m)
        print(f"  {c:10s} {agg(m[ok], u[ok], cat[ok]):.6f}  ({int(ok.sum())} assays)", flush=True)

rng = np.random.default_rng(20261204)
for source in ("selected", "top3_avg", "top5_avg", "allcand_avg"):
    if source not in per:
        continue
    for target in ("Kermut",):
        if target not in per:
            continue
        a = per[source].to_numpy(float)
        t = per[target].to_numpy(float)
        ok = np.isfinite(a) & np.isfinite(t)
        idx = np.where(ok)[0]
        diffs = []
        for _ in range(N_BOOT):
            pick = rng.choice(idx, size=len(idx), replace=True)
            d = agg(a[pick], u[pick], cat[pick]) - agg(t[pick], u[pick], cat[pick])
            if np.isfinite(d):
                diffs.append(d)
        diffs = np.array(diffs)
        lo, hi = np.percentile(diffs, [2.5, 97.5])
        pt = agg(a[ok], u[ok], cat[ok]) - agg(t[ok], u[ok], cat[ok])
        print(f"  {source:9s} - {target:7s}: {pt:+.6f}  CI [{lo:+.6f}, {hi:+.6f}]  "
              f"P(>0) {float((diffs > 0).mean()):.3f}  n={int(ok.sum())}", flush=True)
print("BOOT_SELECT_DONE", flush=True)
