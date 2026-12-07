"""Prediction 3: does the harm from estimating weigh more where the fold is small?

The dose-response is monotone in every shard, which establishes the first two predictions: nothing estimated is safe, and harm
grows with the number of weights. The third is what makes it a law about supervision rather than a coincidence — **the harm
should steepen as the fold gets smaller**, because the quantity being estimated is a function of the labels available.

This joins the per-assay dose-response to the per-assay training-fold size and reports the correlation, both pooled and within
each dose, so the claim can fail in a way that is visible rather than inferred.

Usage: python3 law_prediction3.py <law_dir>
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAW = Path(sys.argv[1] if len(sys.argv) > 1 else "/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/law")


def spearman(a, b):
    a, b = pd.Series(a).rank(), pd.Series(b).rank()
    return float(np.corrcoef(a, b)[0, 1]) if len(a) > 2 else float("nan")


def main():
    fs = sorted(glob.glob(str(LAW / "law_*.csv")))
    print(f"files {len(fs)}")
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    print(f"rows {len(d)} | assays {d.assay.nunique()} | K values {sorted(d.K.unique())}")
    # per assay: mean over folds and schemes at each dose, and the training-fold size
    g = d.groupby(["assay", "K"]).agg(r=("r", "mean"), n=("n_labels", "mean")).reset_index()
    base = g[g.K == 1].set_index("assay")["r"]
    print()
    print("=== dose-response, pooled ===")
    for K in sorted(g.K.unique()):
        v = g[g.K == K].set_index("assay")["r"]
        j = pd.concat([v.rename("k"), base.rename("one")], axis=1).dropna()
        print(f"  K={K:<3d} mean {j.k.mean():.6f}   vs K=1 {j.k.mean()-j.one.mean():+.6f}   (assays {len(j)})")
    print()
    print("=== prediction 3: is harm larger where the fold is smaller? ===")
    for K in [k for k in sorted(g.K.unique()) if k > 1]:
        v = g[g.K == K].set_index("assay")[["r", "n"]]
        j = pd.concat([v["r"].rename("k"), base.rename("one"), v["n"].rename("n")], axis=1).dropna()
        j["harm"] = j.one - j.k
        rho = spearman(-j.n, j.harm)          # smaller fold should mean larger harm
        print(f"  K={K:<3d} n_assays {len(j):3d}  spearman(-labels, harm) {rho:+.4f}")
    print()
    # split by fold size at the median, at the largest dose
    K = max(g.K.max(), 2)
    v = g[g.K == K].set_index("assay")[["r", "n"]]
    j = pd.concat([v["r"].rename("k"), base.rename("one"), v["n"].rename("n")], axis=1).dropna()
    j["harm"] = j.one - j.k
    med = j.n.median()
    small, large = j[j.n <= med], j[j.n > med]
    print(f"=== K={K}, split at the median training fold ({med:.0f} labels) ===")
    print(f"  small folds (n={len(small)}): harm {small.harm.mean():+.6f}")
    print(f"  large folds (n={len(large)}): harm {large.harm.mean():+.6f}")
    print(f"  difference {small.harm.mean()-large.harm.mean():+.6f}")
    print("PRED3_DONE")


if __name__ == "__main__":
    main()
