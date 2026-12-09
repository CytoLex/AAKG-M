"""Print every configuration in the shard result files, with the official aggregation."""
import sys
from pathlib import Path

import pandas as pd

R = Path("/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239")
ref = pd.read_csv(R / "cytolex-aakg-ablation-1103-v1" / "ref_slim.csv").set_index("DMS_id")
want = sys.argv[1:] or ["select_*_s0.csv"]
frames = []
for pat in want:
    for f in sorted((R / "kdd_out").glob(pat)):
        d = pd.read_csv(f)
        if "cfg" in d:
            d["src"] = f.name
            frames.append(d)
if not frames:
    print("no files", flush=True); raise SystemExit(1)
t = pd.concat(frames, ignore_index=True)
t = t[(t.cfg != "topk") & t.assay.isin(ref.index)]
print(f"rows {len(t)} | assays {t.assay.nunique()} | files {sorted(set(t.src))} | cfgs {sorted(t.cfg.unique())}",
      flush=True)
per = t.groupby(["assay", "cfg"])["r"].mean().reset_index().join(
    ref[["UniProt_ID", "coarse_selection_type"]], on="assay").dropna(subset=["UniProt_ID"])
for cfg, g in per.groupby("cfg"):
    sc = g.groupby(["UniProt_ID", "coarse_selection_type"])["r"].mean().groupby(level=1).mean().mean()
    print(f"  {cfg:14s} {sc:.6f}  ({g.assay.nunique()} assays)", flush=True)
# the paired comparison the experiment exists for
piv = per.pivot_table(index="assay", columns="cfg", values="r")
for a, b in (("kavg_joint", "top5_avg"), ("kavg_joint", "selected")):
    if a in piv and b in piv:
        d = (piv[a] - piv[b]).dropna()
        if len(d):
            print(f"  paired {a} − {b}: mean {d.mean():+.6f}, wins {int((d>0).sum())}/{len(d)}", flush=True)
print("READCFG_DONE", flush=True)
