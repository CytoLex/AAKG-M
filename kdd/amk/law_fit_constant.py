"""Does harm follow harm = c * (K - 1) / n_labels? If it does, the law has a constant and predicts.

The dose-response establishes that harm grows with K, and prediction 3 establishes that it grows faster where folds are small.
Both are consistent with a specific functional form: **the harm from estimating K continuous quantities is proportional to the
number estimated and inversely proportional to the labels available.** That is the form a signal-to-estimation-noise argument
gives, and it is falsifiable — if harm does not scale as (K-1)/n, the mechanism is something else.

Fit: harm_iK = c * (K - 1) / n_i, one parameter, and report R^2 on the raw scale and on a leave-assay-out basis so the constant
is not just a within-sample fit.

Usage: python3 law_fit_constant.py <law_dir>
"""
import glob
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LAW = Path(sys.argv[1] if len(sys.argv) > 1 else "/inspire/ssd/project/scientific-evidence-protocol/tangkezheng-253108540239/law")


def main():
    fs = sorted(glob.glob(str(LAW / "law_*.csv")))
    d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
    g = d.groupby(["assay", "K"]).agg(r=("r", "mean"), n=("n_labels", "mean")).reset_index()
    base = g[g.K == 1].set_index("assay")["r"]
    rows = []
    for _, x in g[g.K > 1].iterrows():
        if x.assay not in base.index:
            continue
        rows.append({"assay": x.assay, "K": x.K, "n": x.n, "harm": base[x.assay] - x.r})
    h = pd.DataFrame(rows).dropna()
    print(f"assays {h.assay.nunique()}  points {len(h)}")

    h["x"] = (h.K - 1) / h.n
    c = float((h.x * h.harm).sum() / (h.x * h.x).sum())        # least squares through the origin
    pred = c * h.x
    ss = float(((h.harm - h.harm.mean()) ** 2).sum())
    r2 = float(1 - ((h.harm - pred) ** 2).sum() / ss) if ss > 0 else float("nan")
    print(f"\n=== harm = c * (K-1)/n ===")
    print(f"  c = {c:.6f}    R^2 = {r2:.4f}    (n_points {len(h)})")

    # leave-assay-out: fit c on every assay but one, predict the held-out assay's points
    preds, acts = [], []
    for a in sorted(h.assay.unique()):
        tr, te = h[h.assay != a], h[h.assay == a]
        if len(tr) < 10 or te.empty:
            continue
        cc = float((tr.x * tr.harm).sum() / (tr.x * tr.x).sum())
        preds.extend((cc * te.x).tolist())
        acts.extend(te.harm.tolist())
    preds, acts = np.asarray(preds), np.asarray(acts)
    r2_loo = 1 - ((acts - preds) ** 2).sum() / ((acts - acts.mean()) ** 2).sum()
    rho = float(pd.Series(preds).corr(pd.Series(acts), method="spearman"))
    print(f"  leave-assay-out R^2 = {r2_loo:.4f}   spearman(predicted, actual) = {rho:+.4f}")

    print("\n=== the same fit per dose, to see whether one constant covers all of it ===")
    for K in sorted(h.K.unique()):
        s = h[h.K == K]
        cc = float((s.x * s.harm).sum() / (s.x * s.x).sum())
        print(f"  K={K:<3d} c = {cc:.6f}   mean harm {s.harm.mean():+.6f}   spread {s.harm.std():.6f}")

    print("\n=== by fold size, at the largest dose ===")
    K = int(h.K.max())
    s = h[h.K == K].copy()
    med = s.n.median()
    for lab, part in (("smaller", s[s.n <= med]), ("larger", s[s.n > med])):
        print(f"  {lab:8s} n={len(part):3d}  labels {part.n.mean():7.0f}  harm {part.harm.mean():+.6f}  predicted {c*part.x.mean():+.6f}")
    print("CONST_DONE")


if __name__ == "__main__":
    main()
